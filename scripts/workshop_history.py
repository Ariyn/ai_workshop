"""Read selected workshop sessions through the Codex and Claude session APIs."""

import argparse
import asyncio
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CLAUDE_SDK = "claude-agent-sdk==0.2.190"


class HistoryError(Exception):
    pass


def in_workshop(cwd):
    return bool(cwd and Path(cwd).is_absolute() and Path(cwd).resolve() == ROOT)


def title(text):
    return " ".join((text or "").split())[:120]


def text_event(role, text):
    if text and text.strip():
        yield {"role": role, "text": text}


class CodexServer:
    def __init__(self, process):
        self.process = process
        self.request_id = 0

    async def send(self, message):
        self.process.stdin.write(json.dumps(message).encode() + b"\n")
        await self.process.stdin.drain()

    async def request(self, method, **params):
        self.request_id += 1
        request_id = self.request_id
        await self.send({"id": request_id, "method": method, "params": params})
        try:
            return await asyncio.wait_for(self.receive(request_id), timeout=20)
        except asyncio.TimeoutError as exc:
            raise HistoryError(f"Codex 조회 시간이 초과되었습니다 ({method}).") from exc

    async def receive(self, request_id):
        while line := await self.process.stdout.readline():
            message = json.loads(line)
            if message.get("id") != request_id or "method" in message:
                continue  # App Server notifications can arrive between responses.
            if "error" in message:
                raise HistoryError(message["error"]["message"])
            return message["result"]
        raise HistoryError("Codex App Server가 응답 전에 종료되었습니다.")


@asynccontextmanager
async def codex_server():
    try:
        process = await asyncio.create_subprocess_exec(
            "codex", "app-server", "--listen", "stdio://",
            cwd=ROOT,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            limit=8 * 1024 * 1024,
        )
    except FileNotFoundError as exc:
        raise HistoryError("PATH에서 codex CLI를 찾을 수 없습니다.") from exc

    try:
        server = CodexServer(process)
        await server.request(
            "initialize",
            clientInfo={"name": "ai_workshop", "version": "1.0.0"},
            capabilities={"experimentalApi": True},
        )
        await server.send({"method": "initialized"})
        yield server
    finally:
        if process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
        # Drain stdout after stopping the child so a pending pipe cannot delay cleanup.
        await process.communicate()


async def list_codex(server, limit):
    result = await server.request(
        "thread/list", cwd=str(ROOT), sourceKinds=["cli", "vscode", "appServer"],
        modelProviders=[], sortKey="updated_at", limit=limit,
    )
    return [
        {"id": thread["id"], "title": title(thread.get("name") or thread.get("preview"))}
        for thread in result["data"] if in_workshop(thread.get("cwd"))
    ]


def codex_events(items):
    for item in items:
        kind = item["type"]
        if kind == "userMessage":
            content = "\n".join(block["text"] for block in item["content"] if block["type"] == "text")
            yield from text_event("user", content)
        elif kind in {"agentMessage", "plan"}:
            yield from text_event("assistant", item["text"])
        elif kind == "commandExecution":
            yield {"role": "tool", "tool": "shell", "status": item["status"], "exit_code": item.get("exitCode")}
        elif kind in {"fileChange", "mcpToolCall", "collabAgentToolCall", "webSearch", "dynamicToolCall"}:
            yield {"role": "tool", "tool": item.get("tool") or kind, "status": item.get("status")}


async def read_codex(server, session_id):
    result = await server.request("thread/read", threadId=session_id, includeTurns=False)
    if not in_workshop(result["thread"].get("cwd")):
        raise HistoryError("이 Codex 대화는 워크샵 프로젝트 루트의 대화가 아닙니다.")

    cursor = None
    while True:
        page = await server.request(
            "thread/turns/list", threadId=session_id, cursor=cursor,
            sortDirection="asc", itemsView="full", limit=3,
        )
        for turn in page["data"]:
            for event in codex_events(turn["items"]):
                yield event
        cursor = page.get("nextCursor")
        if not cursor:
            return


def claude_sdk():
    try:
        import claude_agent_sdk
    except ImportError as exc:
        raise HistoryError(f"Claude Agent SDK가 필요합니다. uv run --with '{CLAUDE_SDK}' python으로 실행하세요.") from exc
    return claude_agent_sdk


def list_claude(sdk, limit):
    sessions = sdk.list_sessions(directory=str(ROOT), include_worktrees=False)
    return [
        {"id": session.session_id, "title": title(session.summary)}
        for session in sessions if in_workshop(session.cwd)
    ][:limit]


def claude_events(messages):
    for message in messages:
        if message.parent_tool_use_id or getattr(message, "parent_agent_id", None):
            continue
        content = message.message.get("content", [])
        if isinstance(content, str):
            yield from text_event(message.type, content)
            continue
        for block in content:
            kind = block["type"]
            if kind == "text":
                yield from text_event(message.type, block["text"])
            elif kind == "tool_use":
                yield {"role": "tool", "tool": block["name"], "tool_id": block["id"], "status": "called"}
            elif kind == "tool_result":
                yield {
                    "role": "tool", "tool_id": block["tool_use_id"],
                    "status": "error" if block.get("is_error") else "returned",
                }


async def read_claude(sdk, session_id):
    session = sdk.get_session_info(session_id, directory=str(ROOT))
    if session is None or not in_workshop(session.cwd):
        raise HistoryError("워크샵 프로젝트 루트에서 이 Claude Code 대화를 찾지 못했습니다.")

    offset = 0
    while True:
        messages = sdk.get_session_messages(session_id, directory=str(ROOT), limit=50, offset=offset)
        for event in claude_events(messages):
            yield event
        if len(messages) < 50:
            return
        offset += len(messages)


async def read_page(events, offset, limit, max_chars):
    page = []
    position = 0
    async for event in events:
        position += 1
        if position <= offset:
            continue
        if len(page) == limit:
            return {"events": page, "next_offset": position - 1}
        text = event.get("text", "")
        if len(text) > max_chars:
            event.update(text=text[:max_chars], truncated=True)
        page.append({"id": position, **event})
    return {"events": page, "next_offset": None}


def parse_args():
    parser = argparse.ArgumentParser(description="워크샵 프로젝트 루트의 AI 대화만 조회합니다.")
    parser.add_argument("provider", choices=("codex", "claude"))
    actions = parser.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list", help="최근 대화의 ID와 제목 조회")
    listing.add_argument("--limit", type=int, default=10)
    reading = actions.add_parser("read", help="지정한 대화를 시간순으로 조회")
    reading.add_argument("session_id")
    reading.add_argument("--limit", type=int, default=12)
    reading.add_argument("--offset", type=int, default=0)
    reading.add_argument("--max-chars", type=int, default=1800)
    args = parser.parse_args()
    if not 1 <= args.limit <= 50:
        parser.error("--limit은 1~50이어야 합니다.")
    if args.action == "read" and (args.offset < 0 or not 1 <= args.max_chars <= 12000):
        parser.error("--offset은 0 이상이고 --max-chars는 1~12000이어야 합니다.")
    return args


async def collect(args):
    if args.provider == "codex":
        async with codex_server() as server:
            if args.action == "list":
                return {"sessions": await list_codex(server, args.limit)}
            return await read_page(read_codex(server, args.session_id), args.offset, args.limit, args.max_chars)

    sdk = claude_sdk()
    if args.action == "list":
        return {"sessions": list_claude(sdk, args.limit)}
    return await read_page(read_claude(sdk, args.session_id), args.offset, args.limit, args.max_chars)


if __name__ == "__main__":
    arguments = parse_args()
    try:
        result = asyncio.run(collect(arguments))
    except (HistoryError, OSError, ValueError, KeyError) as error:
        sys.exit(f"대화 조회 실패: {error}")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

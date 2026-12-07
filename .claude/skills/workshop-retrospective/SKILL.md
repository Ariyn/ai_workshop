---
name: workshop-retrospective
description: 실습을 마친 참가자가 요청하면 선택한 Claude Code 워크샵 대화에서 문제 분해, AI 위임, 사람의 판단, 결과 검증을 돌아봅니다.
disable-model-invocation: true
---

# 워크샵 회고

세션 ID가 주어지면 해당 대화만 읽습니다. ID가 없으면 프로젝트 루트에서 목록을 조회하고, 제목과 ID를 보여 준 뒤 참가자가 실습 대화를 고르도록 합니다.

```bash
uv run --with 'claude-agent-sdk==0.2.190' python scripts/workshop_history.py claude list
uv run --with 'claude-agent-sdk==0.2.190' python scripts/workshop_history.py claude read SESSION_ID
```

`SESSION_ID`를 참가자가 선택한 ID로 바꿉니다. `next_offset`이 있으면 읽기 명령에 `--offset`으로 넘겨 이어서 읽습니다. 잘린 메시지가 판단에 필요하면 `--offset`에 해당 메시지 ID에서 1을 뺀 값을, `--limit 1 --max-chars 12000`을 함께 지정해 다시 읽습니다.

[공통 회고 지침](../../../retrospective/guide.md)을 읽고 결과를 작성합니다. 조회 도구를 사용할 수 없으면 참가자가 제공한 대화나 발췌문으로 회고하고, 읽을 수 있었던 범위를 밝힙니다.

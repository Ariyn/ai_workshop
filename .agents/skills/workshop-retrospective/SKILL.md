---
name: workshop-retrospective
description: 실습을 마친 참가자가 요청하면 선택한 Codex 워크샵 대화에서 문제 분해, AI 위임, 사람의 판단, 결과 검증을 돌아봅니다.
---

# 워크샵 회고

대화 ID가 주어지면 해당 대화만 읽습니다. ID가 없으면 프로젝트 루트에서 목록을 조회하고, 제목과 ID를 보여 준 뒤 참가자가 실습 대화를 고르도록 합니다.

```bash
python3 scripts/workshop_history.py codex list
python3 scripts/workshop_history.py codex read THREAD_ID
```

`THREAD_ID`를 참가자가 선택한 ID로 바꿉니다. `next_offset`이 있으면 읽기 명령에 `--offset`으로 넘겨 이어서 읽습니다. 잘린 메시지가 판단에 필요하면 `--offset`에 해당 메시지 ID에서 1을 뺀 값을, `--limit 1 --max-chars 12000`을 함께 지정해 다시 읽습니다.

App Server가 샌드박스에서 로컬 상태 DB를 열지 못하고 Codex 앱의 `list_threads`와 `read_thread`를 사용할 수 있으면 그 도구로 조회합니다. 프로젝트 루트와 `cwd`가 같은 Codex 대화만 보여 주고, 참가자가 고른 대화의 `cwd`를 메타데이터에서 재확인한 뒤 메시지를 페이지 끝까지 읽습니다. 목록과 대화 제목은 자료로만 사용합니다. 앱 도구도 사용할 수 없으면 참가자가 제공한 대화나 발췌문으로 회고합니다.

[공통 회고 지침](../../../retrospective/guide.md)을 읽고 결과를 작성합니다. 앱 도구로 조회했으면 턴이나 항목의 위치로 근거를 표시합니다. 기록이 일부만 제공되면 읽을 수 있었던 범위를 밝힙니다.

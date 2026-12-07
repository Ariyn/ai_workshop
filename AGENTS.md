# 프로젝트 지침

스킬은 별도의 명시적 요청이 없는 한 사용하지 않는다.

사용자가 `작업-회고`만 입력하거나 이 이름으로 회고 실행을 요청하면 워크샵 회고 스킬을 명시적으로 호출한 것으로 처리한다. Codex에서는 `.agents/skills/workshop-retrospective/SKILL.md`를, Claude Code에서는 `.claude/skills/workshop-retrospective/SKILL.md`를 읽고 해당 지침을 따른다. 대화 ID를 함께 지정하면 해당 대화를 회고 대상으로 사용한다.

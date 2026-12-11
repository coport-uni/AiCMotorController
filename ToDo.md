# ToDo

## 2026-12-11 | AiCMotorController 퍼블릭 레포 생성 + CommonClaude 서브모듈 적용

- [x] `git init` (브랜치 `main`), `.gitignore` 작성 (`.claude/settings.local.json`, `.ruff_cache/`, `__pycache__/` 등)
- [x] `docs/`, `utils/`의 벤더 자료(설치파일 .exe/.msi, 매뉴얼 PDF) 공개 포함 여부 결정 — 사용자 답변에 따름 → 전부 커밋으로 결정
- [x] `git submodule add https://github.com/coport-uni/CommonClaude.git external/CommonClaude`
- [x] `.claude/settings.json`에 CommonClaude 하네스 적용 — env, PreToolUse/PostToolUse/Stop 훅을 `external/CommonClaude/.claude/hooks/*.sh` 경로로 연결, 기존 `WebFetch(domain:www.sysbas.com)` 권한 유지
- [x] 레포 루트 `CLAUDE.md` 작성 — `@external/CommonClaude/CLAUDE.md` import + 프로젝트 개요(sLAN_all ↔ Autonics AiC-D 모터 컨트롤러)
- [x] `README.md` 작성 — 프로젝트 소개, 폴더 구조, 서브모듈 clone 방법(`--recurse-submodules`)
- [x] 훅 동작 검증 — 각 훅 스크립트를 샘플 입력으로 실행해 정상 종료 확인
- [x] `gh repo create coport-uni/AiCMotorController --public` 후 initial commit push
- [x] `gh issue create`로 작업 이슈 등록 및 진행 상황 반영 → #1

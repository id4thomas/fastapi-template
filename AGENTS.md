# 템플릿 초기화 가이드

이 레포는 FastAPI 템플릿이다. fork / 복사해서 새 프로젝트를 만들 때 아래 순서대로 진행한다.
(템플릿 레포 `fastapi-template` 자체를 수정하는 중이면 실행하지 않는다.)

1. 유저에게 물어본다 (추측해서 채우지 않는다).
   - 프로젝트 이름 (의존성 이름과 겹치면 안 됨. 예: `fastapi` 불가)
   - 한 줄 설명
   - Docker 이미지 이름 (기본: 프로젝트 이름)
2. 임시 값 `app` 을 답변으로 교체한다.
   - `pyproject.toml`: `name`, `description`
   - `src/config.py`: `app_name` 기본값
   - `.env.sample`: `APP_NAME`
   - `build.sh`: 기본 이미지 이름 (주석 포함)
3. 이름이 아닌 `app` 은 바꾸지 않는다: `src/main.py` 의 `app` 변수, `main:app`, Dockerfile 의 `/app` 경로와 `app` 사용자.
4. `uv lock && uv sync` 로 lock 파일을 갱신한다.
5. `uv run ruff check src` 와 서버 실행 후 `/health` 응답을 확인한다.
6. `README.md` 를 리셋한다: 템플릿 내용을 지우고 새 프로젝트 이름, 설명, 실행 방법(로컬 / Docker)만 새로 적는다.
7. 마지막으로 이 `AGENTS.md` 를 리셋한다: 내용을 모두 지우고 새 프로젝트 이름과 설명만 남긴다. `CLAUDE.md` (`@AGENTS.md`) 는 그대로 둔다.

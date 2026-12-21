# FastAPI App Template

uv + FastAPI 로 새 API 서버를 시작할 때 쓰는 최소 템플릿.

## 새 프로젝트로 쓸 때 바꿀 것

1. `pyproject.toml` 의 `name`, `description` (의존성 이름과 겹치면 안 됨. 예: `fastapi` 불가)
2. `build.sh` 의 기본 이미지 이름
3. 이 README

## 구조

```
src/                  앱 루트 (Docker 에서 /app 으로 복사, import 는 src 기준: `from config import ...`)
  main.py             FastAPI 앱, 요청 로깅 미들웨어, /health, 예외 핸들러
  config.py           pydantic-settings 설정 (env 중첩 구분자 `__`)
  core/logger.py      console / json 로거
  core/schemas/       공통 요청·응답 모델 (InferenceRequest[T], ApiResponse[T])
  __version__.py
.claude/              Claude Code 설정: 파일 수정 후 ruff 자동 실행 hook
VERSION               이미지 태그용 버전 (`src/__version__.py`, `pyproject.toml` 과 함께 변경)
```

## 환경 변수

| 이름 | 설명 | 기본값 |
|---|---|---|
| `APP_NAME` | 앱 이름 (OpenAPI title) | `app` |
| `LOGGING__LOG_LEVEL` | `debug` / `info` / `warning` / `error` / `critical` | `info` |
| `LOGGING__FORMAT` | `console` / `json` | `console` |

## 로컬 개발

```bash
uv sync                       # 의존성 설치 (dev 포함)
uv run pre-commit install     # git commit 시 ruff 실행 (git 저장소에서)
cp .env.sample .env
uv run uvicorn main:app --app-dir src --reload
```

- 린트: `uv run ruff format && uv run ruff check --fix`
- 의존성 추가: `uv add <pkg>` / `uv add --dev <pkg>`

## Docker

```bash
./build.sh [이미지 이름]                       # <이미지 이름>:$(cat VERSION) 으로 빌드 (기본: app)
docker run --rm -p 8000:8000 --env-file .env app:$(cat VERSION)
```

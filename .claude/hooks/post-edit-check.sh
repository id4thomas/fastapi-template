#!/usr/bin/env bash
# Claude Code PostToolUse hook (Edit|Write|MultiEdit): check the edited file.
#
#   src/**/*.py               ruff format + ruff check --fix; remaining violations -> stderr, exit 2
#   anything else             no-op, exit 0
#
# Hook problems (python3/uv missing, tool errors) only warn and exit 0 so they never block Claude.
set -uo pipefail

warn() {
    echo "post-edit-check: $*" >&2
}

repo_dir="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

if ! command -v python3 >/dev/null 2>&1; then
    warn "python3 not found; skipping checks"
    exit 0
fi

file_path="$(python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
print((data.get("tool_input") or {}).get("file_path") or "")
' 2>/dev/null)" || exit 0
[ -n "${file_path}" ] || exit 0
case "${file_path}" in
    /*) ;;
    *) file_path="${PWD}/${file_path}" ;;
esac

if ! command -v uv >/dev/null 2>&1; then
    warn "uv not found; skipping checks for ${file_path}"
    exit 0
fi

check_python() {
    cd "${repo_dir}" || exit 0
    uv run --frozen ruff format --quiet "${file_path}" >/dev/null 2>&1
    output="$(uv run --frozen ruff check --fix "${file_path}" 2>&1)"
    case $? in
        0) exit 0 ;;
        1)
            echo "ruff found violations remaining after --fix in ${file_path}:" >&2
            echo "${output}" >&2
            exit 2
            ;;
        *)
            warn "ruff failed to run on ${file_path}"
            echo "${output}" >&2
            exit 0
            ;;
    esac
}

case "${file_path}" in
    "${repo_dir}"/src/*.py) check_python ;;
esac
exit 0

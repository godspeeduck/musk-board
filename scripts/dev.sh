#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ ! -x backend/.venv/bin/uvicorn ]; then
  echo "先运行: make install"
  exit 1
fi
if [ ! -d frontend/node_modules ]; then
  echo "先运行: make install"
  exit 1
fi

cleanup() {
  kill 0 2>/dev/null || true
}
trap cleanup EXIT INT TERM

(cd backend && .venv/bin/uvicorn app:app --reload --host 127.0.0.1 --port 8765) &
(cd frontend && npm run dev -- --host 127.0.0.1 --port 5173) &
echo "后端 http://127.0.0.1:8765"
echo "看板 http://127.0.0.1:5173"
wait

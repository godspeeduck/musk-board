PYTHON ?= /Users/godspeed/.local/bin/python3.11
UV ?= /Users/godspeed/.local/bin/uv

.PHONY: install dev backend frontend

install:
	cd backend && $(UV) venv --python $(PYTHON) .venv
	cd backend && $(UV) pip install --python .venv/bin/python fastapi "uvicorn[standard]" yfinance pandas feedparser httpx python-dateutil
	cd frontend && npm install

backend:
	cd backend && .venv/bin/uvicorn app:app --reload --host 127.0.0.1 --port 8765

frontend:
	cd frontend && npm run dev -- --host 127.0.0.1 --port 5173

dev:
	bash scripts/dev.sh

.PHONY: dev test build

dev:
	@echo "Starting FastAPI + Vite dev servers..."
	@concurrently -k -n "API,WEB" -c "blue,green" \
		"cd api && uvicorn main:app --reload --port 8000" \
		"cd frontend && npm run dev"

test:
	cd /Users/atefahabab/Desktop/ADiLE && venv/bin/pytest -v

build:
	cd frontend && npm run build
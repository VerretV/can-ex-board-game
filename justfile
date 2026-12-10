# Run `just` to see every available command.

# List the available commands
default:
    @just --list

# Install backend and frontend dependencies
install:
    cd backend && uv sync
    cd frontend && npm install

# Start the backend and the frontend together (Ctrl+C stops both)
[parallel]
dev: backend frontend

# Start the API on http://localhost:8000 (docs on /docs)
backend:
    cd backend && uv run uvicorn app.main:app --reload

# Start the UI on http://localhost:5173
frontend:
    cd frontend && npm run dev

# Run the backend tests
test:
    cd backend && uv run pytest

# Lint the backend (ruff) and the frontend (oxlint)
lint:
    cd backend && uv run ruff check .
    cd frontend && npm run lint

# Build the frontend for production
build:
    cd frontend && npm run build

# Run every check: tests, lint and build
check: test lint build

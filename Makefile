.PHONY: dev backend frontend test migrate install

# Start both servers concurrently
dev:
	@echo "Starting Orbit..."
	@make -j2 backend frontend

backend:
	cd backend && uvicorn main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

# Run all backend tests
test:
	cd backend && python -m pytest tests/ -v

# Apply all pending Alembic migrations
migrate:
	cd backend && alembic upgrade head

# Roll back the last migration
migrate-down:
	cd backend && alembic downgrade -1

# Install backend dependencies
install-backend:
	cd backend && pip install -e ".[dev]"

# Install frontend dependencies
install-frontend:
	cd frontend && npm install

install: install-backend install-frontend

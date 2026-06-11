.PHONY: dev-backend dev-front dev install-backend install-frontend install docker-dev docker-build

export DOCKER_BUILDKIT=1

# Install dependencies
install: install-backend install-frontend

install-backend:
	cd backend && uv sync

install-frontend:
	cd frontend && npm install

# Development servers
dev: dev-backend dev-front

dev-backend:
	cd backend && uv run uvicorn app.main:app --reload --port 8000

dev-front:
	cd frontend && npm run dev

# Git init (first time)
init:
	git init
	cp .env.example .env
	@echo "Edit .env to add your ELEVENLABS_API_KEY"

# Docker
docker-build:
	docker compose build echome-dev

docker-dev:
	docker compose up echome-dev

docker-prod:
	docker compose up echome

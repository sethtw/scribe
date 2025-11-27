# Session Scribe - Docker Orchestration Makefile
# Simplifies container management with short commands

.PHONY: help up down restart logs build clean shell-backend shell-frontend test-backend test-frontend prod-up prod-down status

# Default target - show help
help:
	@echo "Session Scribe - Docker Commands"
	@echo "================================="
	@echo ""
	@echo "Development:"
	@echo "  make up              - Start development environment (with logs)"
	@echo "  make dev             - Same as 'make up'"
	@echo "  make down            - Stop all containers"
	@echo "  make restart         - Restart all containers"
	@echo "  make restart-backend - Restart backend container only"
	@echo "  make restart-frontend- Restart frontend container only"
	@echo "  make build           - Rebuild all images"
	@echo "  make rebuild         - Rebuild and restart (clean build)"
	@echo ""
	@echo "Logs & Monitoring:"
	@echo "  make logs            - Tail logs from all services"
	@echo "  make logs-backend    - Tail backend logs only"
	@echo "  make logs-frontend   - Tail frontend logs only"
	@echo "  make status          - Show container status"
	@echo ""
	@echo "Shell Access:"
	@echo "  make shell-backend   - Open shell in backend container"
	@echo "  make shell-frontend  - Open shell in frontend container"
	@echo ""
	@echo "Testing:"
	@echo "  make test-backend    - Run backend tests in container"
	@echo "  make test-frontend   - Run frontend tests in container"
	@echo "  make test            - Run all tests"
	@echo ""
	@echo "Production:"
	@echo "  make prod-up         - Start production environment"
	@echo "  make prod-down       - Stop production environment"
	@echo "  make prod-build      - Build production images"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean           - Remove containers and networks"
	@echo "  make clean-volumes   - Remove all volumes (⚠️  destroys data)"
	@echo "  make clean-all       - Remove everything (⚠️  nuclear option)"
	@echo ""

# ==============================================================================
# Development Commands
# ==============================================================================

up:
	@echo "🚀 Starting development environment..."
	docker-compose up --build
	@echo ""
	@echo "✅ Development environment started!"
	@echo "Frontend: http://localhost:5173"
	@echo "Backend:  http://localhost:8000"
	@echo "Backend Health: http://localhost:8000/health"

dev: up

down:
	@echo "🛑 Stopping containers..."
	docker-compose down
	@echo "✅ Containers stopped"

restart:
	@echo "🔄 Restarting all containers..."
	docker-compose restart
	@echo "✅ Containers restarted"

restart-backend:
	@echo "🔄 Restarting backend..."
	docker-compose restart backend
	@echo "✅ Backend restarted"

restart-frontend:
	@echo "🔄 Restarting frontend..."
	docker-compose restart frontend
	@echo "✅ Frontend restarted"

build:
	@echo "🔨 Building images..."
	docker-compose build
	@echo "✅ Build complete"

rebuild:
	@echo "🔨 Rebuilding from scratch..."
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d
	@echo "✅ Rebuild complete"

# ==============================================================================
# Logs & Monitoring
# ==============================================================================

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

status:
	@echo "📊 Container Status:"
	@docker-compose ps
	@echo ""
	@echo "📈 Resource Usage:"
	@docker stats --no-stream scribe-backend-dev scribe-frontend-dev

# ==============================================================================
# Shell Access
# ==============================================================================

shell-backend:
	@echo "🐚 Opening shell in backend container..."
	docker-compose exec backend /bin/bash

shell-frontend:
	@echo "🐚 Opening shell in frontend container..."
	docker-compose exec frontend /bin/sh

# ==============================================================================
# Testing
# ==============================================================================

test-backend:
	@echo "🧪 Running backend tests..."
	docker-compose exec backend pytest -v --cov=src --cov-report=term-missing
	@echo "✅ Backend tests complete"

test-frontend:
	@echo "🧪 Running frontend tests..."
	docker-compose exec frontend npm test -- --run
	@echo "✅ Frontend tests complete"

test: test-backend test-frontend

# ==============================================================================
# Production Commands
# ==============================================================================

prod-up:
	@echo "🚀 Starting production environment..."
	docker-compose -f docker-compose.prod.yml up -d
	@echo ""
	@echo "✅ Production environment started!"
	@echo "Frontend: http://localhost:80"
	@echo "Backend:  http://localhost:8000"

prod-down:
	@echo "🛑 Stopping production environment..."
	docker-compose -f docker-compose.prod.yml down
	@echo "✅ Production stopped"

prod-build:
	@echo "🔨 Building production images..."
	docker-compose -f docker-compose.prod.yml build
	@echo "✅ Production build complete"

# ==============================================================================
# Cleanup Commands
# ==============================================================================

clean:
	@echo "🧹 Cleaning containers and networks..."
	docker-compose down
	@echo "✅ Cleanup complete"

clean-volumes:
	@echo "⚠️  WARNING: This will delete all volumes and cached data!"
	@echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
	@sleep 5
	@echo "🧹 Removing volumes..."
	docker-compose down -v
	@echo "✅ Volumes removed"

clean-all:
	@echo "⚠️  WARNING: This will delete EVERYTHING (containers, images, volumes)!"
	@echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
	@sleep 5
	@echo "🧹 Nuclear cleanup..."
	docker-compose down -v --rmi all
	@echo "✅ Everything removed"

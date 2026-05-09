SHELL := /bin/bash

.PHONY: bootstrap migrate seed dev test lint types api web docker-up docker-down

bootstrap:
	cd apps/api && python -m pip install --upgrade pip && pip install -e .[dev]
	cd apps/web && pnpm install || npm install
	@echo "Bootstrap complete. Copy .env.example -> .env if you have not."

migrate:
	cd apps/api && python manage.py migrate

seed:
	cd apps/api && python manage.py loaddata fixtures/languages.json fixtures/workspaces.json fixtures/education_levels.json fixtures/interests.json fixtures/categories.json fixtures/levels.json
	cd apps/api && python manage.py seed_admin
	cd apps/api && python manage.py seed_demo

api:
	cd apps/api && python manage.py runserver 0.0.0.0:8000

web:
	cd apps/web && (pnpm dev || npm run dev)

dev:
	@$(MAKE) -j2 api web

test:
	cd apps/api && pytest -q
	cd apps/web && (pnpm test || npm test) || true

lint:
	cd apps/api && ruff check .
	cd apps/web && (pnpm lint || npm run lint) || true

types:
	cd apps/api && python manage.py spectacular --file ../../packages/api-types/schema.yaml
	cd packages/api-types && (npx openapi-typescript schema.yaml -o index.ts)

docker-up:
	docker compose up -d

docker-down:
	docker compose down

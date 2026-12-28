SHELL := /bin/bash
COMPOSE := docker compose -f infrastructure/docker-compose.yml
VENV := source venv/bin/activate

.PHONY: start dashboard down run

## Start everything: spin up Docker + run the full pipeline
start: dashboard run

## Start Postgres + Metabase and open the dashboard
dashboard:
	$(COMPOSE) up -d
	@echo "Metabase starting at http://localhost:3000 (may take ~30s on first launch)"
	open http://localhost:3000

## Stop Postgres + Metabase (keeps containers so data is preserved)
down:
	$(COMPOSE) stop

## Run the full SRP pipeline via Prefect
run:
	$(VENV) && set -a && source .env && set +a && caffeinate -i python scripts/prefect_flow.py

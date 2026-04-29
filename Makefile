# Variables
PYTHON = python3
PIP = pip
UVICORN = uvicorn
APP_MODULE = server:app

# Variable pour le message de migration (usage: make migrate msg="ajout colonne age")
msg ?= "migration sans description"
password ?=


.PHONY: help install dev start clean test db-up migrate upgrade downgrade history status tree-project docker-re-build connect-postgres

help: ## Affiche l'aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Installe les dépendances
	$(PIP) install .

dev: ## Lance le serveur en mode développement (Reload)
	$(UVICORN) $(APP_MODULE) --reload --host 0.0.0.0 --port 8585

start: ## Lance le serveur en mode production
	$(UVICORN) $(APP_MODULE) --host 0.0.0.0 --port 8000 --workers 4

db-up: ## Lance une instance PostgreSQL rapide via Docker
	docker run --name pg_plaintes -e POSTGRES_PASSWORD=password -e POSTGRES_DB=complaints_db -p 5432:5432 -d postgres

clean: ## Nettoie les fichiers temporaires Python
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

test: ## Lance les tests unitaires
	pytest


tox: ## Lance les tests dans des environnements isolés avec tox
	tox

lint: ## Vérifie le formatage du code
	black --check src core
	isort --check-only src core
	flake8 src core

format: ## Formate automatiquement le code
	black src core
	isort src core

# 1. Générer la migration automatiquement
migrate:
	alembic revision --autogenerate -m "$(msg)"

# 2. Appliquer les migrations vers la version la plus récente
upgrade:
	alembic upgrade head

# 3. Annuler la toute dernière migration
downgrade:
	alembic downgrade -1

# 4. Voir l'état actuel et l'historique
status:
	alembic current
	alembic history --verbose

tree-project:
	tree -I "migrations|alembic.ini|temp_code|__pycache__|ezreports.egg-info"

docker-re-build:
	docker compose up -d --build

connect-postgres:
	sudo -u postgres psql

disconnect-postgres:
	# Terminer toutes les connexions à e_plainte sauf la vôtre
	PGPASSWORD="$(password)" psql -h localhost -U own -d postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'e_plainte' AND pid <> pg_backend_pid();"

	# Vérifier qu'il n'y a plus de connexions
	PGPASSWORD="$(password)" psql -h localhost -U own -d postgres -c "SELECT pid, usename, application_name FROM pg_stat_activity WHERE datname = 'e_plainte';"

connecte-own:
	PGPASSWORD="$(password)" psql -h localhost -U own -d postgres

save-git-credential:
	git config credential.helper store

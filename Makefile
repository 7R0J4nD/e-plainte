# Variables
PYTHON = python3
PIP = pip
UVICORN = uvicorn
APP_MODULE = server:app

.PHONY: help install dev start clean test db-up

help: ## Affiche l'aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Installe les dépendances
	$(PIP) install .

dev: ## Lance le serveur en mode développement (Reload)
	$(UVICORN) $(APP_MODULE) --reload --host 0.0.0.0 --port 8000

start: ## Lance le serveur en mode production
	$(UVICORN) $(APP_MODULE) --host 0.0.0.0 --port 8000 --workers 4

db-up: ## Lance une instance PostgreSQL rapide via Docker
	docker run --name pg_plaintes -e POSTGRES_PASSWORD=password -e POSTGRES_DB=complaints_db -p 5432:5432 -d postgres

clean: ## Nettoie les fichiers temporaires Python
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

test: ## Lance les tests unitaires
	pytest

# ... (tes cibles précédentes)

test: ## Lance les tests avec pytest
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
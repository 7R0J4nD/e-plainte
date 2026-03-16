FROM python:3.11-slim

# Eviter les fichiers .pyc et buffer logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Dépendances système pour psycopg2
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copier le fichier de dépendances
COPY pyproject.toml .

# Installer le projet et les dépendances
RUN pip install --upgrade pip
RUN pip install --no-cache-dir .

# Copier le reste du code
COPY . .

EXPOSE 8000

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]
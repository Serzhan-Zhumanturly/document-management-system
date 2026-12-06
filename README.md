# Document Management System

Electronic Document Management System developed for DevOps coursework.

## Technologies

- Python 3.12
- FastAPI
- PostgreSQL
- Docker
- Docker Compose
- GitHub Actions
- Pytest
- Ruff

## Features

- Register incoming documents
- List and search documents
- Update document approval status
- Add resolutions
- Database health monitoring

## Run

docker compose up -d --build

## API Documentation

http://localhost:8000/docs

## Run Tests

python -m pytest -v

## Lint

python -m ruff check app tests

## Stop

docker compose down

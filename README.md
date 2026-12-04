# BugDex 🐛

An insect and specimen knowledge microservice built with FastAPI.

Store, browse, and search insect/bug specimen records through a simple REST API.

## Architecture

```
app/
├── api/          # API layer — FastAPI routers (endpoints)
├── models/       # Pydantic schemas & SQLAlchemy ORM models
├── services/     # Business logic layer
├── storage/      # Storage layer (DB session, repositories)
└── main.py       # Application entry point
tests/            # pytest test suite
```

## Quick Start

```bash
# Install dependencies
poetry install

# Run the service
uvicorn app.main:app --reload

# Run tests
pytest

# Install pre-commit hooks
pre-commit install
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/specimens` | Add a new specimen |
| GET | `/api/v1/specimens` | List all specimens |
| GET | `/api/v1/specimens/{id}` | Get a specimen by ID |
| POST | `/api/v1/query` | Search across stored specimens |

## Example — Add a Specimen

```bash
curl -X POST http://localhost:8000/api/v1/specimens \
  -H "Content-Type: application/json" \
  -d '{
    "common_name": "Honeybee",
    "scientific_name": "Apis mellifera",
    "category": "insect",
    "description": "A flying insect known for producing honey.",
    "habitat": "Meadows, gardens, forests",
    "diet": "Nectar, pollen",
    "region": "Worldwide",
    "danger_level": "mild"
  }'
```

## Swagger Docs

Start the server and visit: [http://localhost:8000/docs](http://localhost:8000/docs)

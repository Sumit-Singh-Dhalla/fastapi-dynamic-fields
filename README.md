# Nested Fields Manager

A **monolithic FastAPI application** for creating and managing fields with **unlimited nesting depth**. Follows the same project structure used across all 50Fin FastAPI services.

---

## Folder Structure

```
nested-fields-app/
├── main.py                          # FastAPI app, middleware, routers
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
│
├── api/
│   ├── constants.py                 # FieldType enum
│   ├── messages.py                  # SUCCESS_MESSAGE / ERROR_MESSAGE dicts
│   └── v1/
│       ├── urls.py                  # Aggregates all view routers
│       └── views/
│           ├── __init__.py          # Re-exports all routers
│           ├── create_field.py      # POST /fields/
│           ├── list_fields.py       # GET  /fields/  and  GET /fields/tree
│           ├── get_field.py         # GET  /fields/{id}
│           ├── update_field.py      # PUT  /fields/{id}
│           ├── delete_field.py      # DELETE /fields/{id}
│           └── pages.py             # GET /  (HTML) and GET /health
│
├── core/
│   ├── models/
│   │   └── models.py                # Field SQLAlchemy model + Base
│   ├── schemas/
│   │   └── field.py                 # Pydantic schemas (Create / Update / Response / Tree)
│   ├── services/
│   │   └── field_service.py         # Business logic + recursive build_tree()
│   └── utils/
│       ├── clients.py               # DATABASE_URL, engine, SessionLocal, get_param()
│       └── constants.py             # SUCCESSFUL_RESPONSE, DOES_NOT_EXIST, etc.
│
├── static/
│   ├── css/styles.css
│   └── js/app.js
├── templates/
│   ├── base.html
│   └── index.html
├── tests/
├── seed/
│   └── seed_data.py
├── k8s/
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── postgres-deployment.yaml
│   └── postgres-service.yaml
└── nginx/
    └── nginx.conf
```

---

## Tech Stack

| Layer         | Technology                        |
|---------------|-----------------------------------|
| Backend       | FastAPI 0.115                     |
| DB Session    | FastAPI-SQLAlchemy (middleware)   |
| ORM           | SQLAlchemy 2                      |
| Database      | PostgreSQL 15                     |
| Schemas       | Pydantic v2                       |
| Frontend      | HTML + CSS + Vanilla JS (Jinja2) |
| Server        | Uvicorn                           |
| Proxy         | Nginx                             |

---

## Nested Field Logic

The `Field` model uses a **self-referential foreign key** (`parent_id → id`) to build a tree of unlimited depth:

```
fields table
┌─────┬──────────────────┬──────────┬───────────┐
│ id  │ name             │ type     │ parent_id │
├─────┼──────────────────┼──────────┼───────────┤
│  1  │ personal_details │ text     │ NULL      │  ← root
│  2  │ address          │ text     │ 1         │  ← child of 1
│  3  │ city             │ text     │ 2         │  ← child of 2
│  4  │ pincode          │ number   │ 2         │  ← child of 2
└─────┴──────────────────┴──────────┴───────────┘
```

`build_tree()` in `core/services/field_service.py` traverses the `children` relationship recursively:

```python
def build_tree(field: Field) -> FieldTree:
    return FieldTree(
        ...field attributes...,
        children=[build_tree(child) for child in field.children]
    )
```

---

## API Reference

Base URL: `http://localhost:8000/api/v1`

All responses follow the standard 50Fin format:
```json
{ "code": 200, "detail": "...", "data": { ... } }
```

| Method   | Path               | Description                          |
|----------|--------------------|--------------------------------------|
| `GET`    | `/fields/tree`     | All fields as a recursive JSON tree  |
| `GET`    | `/fields/`         | All fields as a flat list            |
| `POST`   | `/fields/`         | Create a field                       |
| `GET`    | `/fields/{id}`     | Single field with its children tree  |
| `PUT`    | `/fields/{id}`     | Update a field                       |
| `DELETE` | `/fields/{id}`     | Delete field and all its children    |

### Examples

```bash
# Create a root field
curl -X POST http://localhost:8000/api/v1/fields/ \
  -H "Content-Type: application/json" \
  -d '{"name": "personal_details", "label": "Personal Details", "type": "text"}'

# Create a child field
curl -X POST http://localhost:8000/api/v1/fields/ \
  -H "Content-Type: application/json" \
  -d '{"name": "city", "label": "City", "type": "text", "parent_id": 2}'

# Get the full tree
curl http://localhost:8000/api/v1/fields/tree

# Update a field
curl -X PUT http://localhost:8000/api/v1/fields/3 \
  -H "Content-Type: application/json" \
  -d '{"label": "City / Town", "value": "Mumbai"}'

# Delete a field (cascades to all children)
curl -X DELETE http://localhost:8000/api/v1/fields/2
```

---

## Local Setup

```bash
# 1. Create and activate virtualenv
python -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set environment variables
cp .env.example .env
# Edit .env with your Postgres connection

# 4. Create the database
psql -U postgres -c "CREATE DATABASE nested_fields;"

# 5. Run the app (tables auto-created on startup)
uvicorn main:app --reload

# 6. Load sample data (optional)
python -m seed.seed_data
```

Open http://localhost:8000 — tree UI.
API docs: http://localhost:8000/docs

---

## Docker Setup

```bash
# Start all services
docker compose up --build

# Load seed data
docker compose exec app python -m seed.seed_data

# Stop
docker compose down
```

| Service | URL                        |
|---------|----------------------------|
| App     | http://localhost:8000      |
| Nginx   | http://localhost:80        |
| Docs    | http://localhost:8000/docs |

---

## Kubernetes Deployment

```bash
# Build and push image
docker build -t your-registry/nested-fields-app:latest .
docker push your-registry/nested-fields-app:latest

# Update image in k8s/deployment.yaml, then:
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/postgres-deployment.yaml
kubectl apply -f k8s/postgres-service.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Port-forward to access locally
kubectl port-forward svc/nested-fields-service 8080:80

# Seed inside cluster
kubectl exec -it deployment/nested-fields-app -- python -m seed.seed_data
```

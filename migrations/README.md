# DB Migrations

This project uses **Alembic** for database migrations. Migrations live in `migrations/versions/` and are applied against a PostgreSQL database.

---

## Setup

`alembic.ini` at the project root configures Alembic. The `sqlalchemy.url` in that file is a fallback — at runtime `migrations/env.py` overrides it with the `DATABASE_URL` environment variable, so the same config works across local, Docker, CI, and production.

```
DATABASE_URL=postgresql://fifty_fin:fifty_fin@localhost:5432/nested_fields
```

---

## Common Commands

Run all commands from the **project root** (where `alembic.ini` lives).

### Apply all pending migrations

```bash
alembic upgrade head
```

### Roll back the last migration

```bash
alembic downgrade -1
```

### Roll back to a specific revision

```bash
alembic downgrade fb0ff4cb23c9
```

### Roll back everything (empty DB)

```bash
alembic downgrade base
```

### Check current revision

```bash
alembic current
```

### Show migration history

```bash
alembic history --verbose
```

---

## Creating a New Migration

### Auto-generate from model changes (recommended)

After editing `core/models/models.py`, run:

```bash
alembic revision --autogenerate -m "describe what changed"
```

Alembic diffs your ORM models against the live DB schema and generates the migration file in `migrations/versions/`. Always review the generated file before applying.

### Empty migration (manual)

```bash
alembic revision -m "describe what changed"
```

Fills in `upgrade()` and `downgrade()` manually.

---

## Existing Migrations

| Revision       | Description        | Date       |
|----------------|--------------------|------------|
| `fb0ff4cb23c9` | Add `fields` table | 2026-06-05 |

### `fb0ff4cb23c9` — Add fields table

Creates the `fields` table with a self-referential `parent_id` FK for unlimited nesting:

```
fields
┌─────────────┬──────────────┬──────────┐
│ Column      │ Type         │ Notes    │
├─────────────┼──────────────┼──────────┤
│ id          │ Integer PK   │ indexed  │
│ name        │ String(100)  │ not null │
│ label       │ String(200)  │ not null │
│ type        │ String(50)   │ not null │
│ value       │ String       │ nullable │
│ parent_id   │ Integer FK   │ → id, CASCADE DELETE, indexed │
│ created_at  │ DateTime     │ not null │
│ updated_at  │ DateTime     │ not null │
└─────────────┴──────────────┴──────────┘
```

---

## Docker

Migrations do **not** run automatically on container start. Run them explicitly after the DB is up:

```bash
docker compose up -d db
docker compose run --rm app alembic upgrade head
```

Or add a startup script / init container that calls `alembic upgrade head` before the app starts.

---

## Kubernetes

Run migrations as a Job before deploying the new app version:

```bash
kubectl exec -it deployment/nested-fields-app -- alembic upgrade head
```

Or use an init container in `k8s/deployment.yaml`:

```yaml
initContainers:
  - name: migrate
    image: your-registry/nested-fields-app:latest
    command: ["alembic", "upgrade", "head"]
    envFrom:
      - secretRef:
          name: nested-fields-secret
      - configMapRef:
          name: nested-fields-config
```

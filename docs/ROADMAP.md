
# Paravel Roadmap (High Level)

## M1 — Core & Routing
- ASGI app, Container, Router, Request/Response wrappers
- CLI: new, serve, route:list

## M2 — Views & Config
- BladePy (Jinja2 under the hood), template caching
- .env loading, config module, error pages

## M3 — ORM + Migrations + Factories
- ActiveRecordish Model, Query Builder wrappers on SQLAlchemy
- Schema DSL → Alembic generation
- Factories & seeders (Faker)

## M4 — Auth + Validation + Middleware
- Sessions, CSRF, login/register, guards/providers, policies/gates
- Validation rules + FormRequest

## M5 — Facades, Mail, Cache, Queue
- Cache drivers, Mail (SMTP/console), Queue interface (sync/redis)

## M6 — CLI completeness + Docs
- Full make:* set, tinker, testing scaffolds, examples repo

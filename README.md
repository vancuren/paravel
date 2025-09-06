
# Paravel — A batteries included Python Web Framework

This repository contains a **scaffold** for building **Paravel**, a batteries‑included Python MVC framework inspired by Laravel.

It ships with:
- **ASGI core** (Starlette under the hood)
- **Routing & Controllers**
- **BladePy** (Jinja2-backed templating with Blade‑like names)
- **ORM integration stub** (SQLAlchemy) + **Migrations** (Alembic templates)
- **Auth scaffolding** (sessions & guards stubs, password hashing via passlib)
- **Facades/Container (stubs)**, **Middleware**, **Validation**, **Mail/Queue (stubs)**
- An **artisan-like CLI**: `paravel`

> ✅ This is a functional starting point. Many subsystems are skeletal but wired so you can run a hello‑world app, generate a new app, and extend from here.

## Quick Start (Scaffold Dev)
```bash
# 1) Install in editable mode
pip install -e .

# 2) See CLI help
paravel --help

# 3) Generate a new app (in ./myapp)
paravel new myapp

# 4) Move into your app and run the dev server
cd myapp
paravel serve
# open http://127.0.0.1:8000
```

## What Works Today
- `paravel new <name>` copies a ready‑to‑run template (routes, views, controller).
- `paravel serve` launches Uvicorn against your app’s `bootstrap/app.py`.
- `route:list`, `make:model`, `make:controller`, `make:middleware` stubs exist (create files with boilerplate).
- Jinja2 renders `.blade.py` templates (Blade‑ish names; directives are TODO).

## Roadmap (fill in next)
- Schema DSL → Alembic bridge
- Auth guards/policies; CSRF middleware
- Eloquent‑style Query Builder over SQLAlchemy
- Validation rule engine
- Blade directives compiler

See `docs/ROADMAP.md` for the phased plan.

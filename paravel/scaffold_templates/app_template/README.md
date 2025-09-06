
# New Paravel App

## Dev
```bash
pip install -e ..   # install paravel (from the framework repo) or `pip install paravel` when published
paravel serve
```

Open http://127.0.0.1:8000

## Structure
- `bootstrap/app.py` wires the Paravel app
- `routes/web.py` defines HTTP routes
- `resources/views/*.blade.py` are templates (Jinja-compatible for now)
- `app/Http/Controllers/*` contain controllers
- `config/*` holds environment/config maps
- `database/migrations` for Alembic migrations later

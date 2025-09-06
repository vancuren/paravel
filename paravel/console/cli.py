
import os
import sys
import shutil
import typer
from pathlib import Path
from rich import print
from rich.table import Table
from subprocess import run

app = typer.Typer(help="Paravel — artisan-like CLI")

def _project_root() -> Path:
    # discover nearest project root by presence of 'routes/web.py' or 'bootstrap/app.py'
    p = Path.cwd()
    for _ in range(6):
        if (p / "bootstrap" / "app.py").exists():
            return p
        p = p.parent
    return Path.cwd()

def _framework_root() -> Path:
    # locate installed package data
    return Path(__file__).resolve().parents[1]

@app.command()
def new(name: str):
    """Scaffold a new Paravel app in the given directory."""
    dest = Path(name).resolve()
    if dest.exists() and any(dest.iterdir()):
        typer.echo(f"[!] Destination '{dest}' is not empty.")
        raise typer.Exit(code=1)
    template = _framework_root() / "scaffold_templates" / "app_template"
    shutil.copytree(template, dest)
    typer.echo(f"[✓] New Paravel app created at {dest}")
    typer.echo("Next: \n\n")
    typer.echo(f"  cd {name}")
    typer.echo("  paravel serve")
    typer.echo("Open http://127.0.0.1:8000")
    typer.echo("\n")

@app.command()
def serve(host: str = "127.0.0.1", port: int = 8000, reload: bool = True):
    """Run dev server via uvicorn against bootstrap/app.py"""
    root = _project_root()
    app_py = root / "bootstrap" / "app.py"
    if not app_py.exists():
        typer.echo("[!] Could not locate bootstrap/app.py. Are you in a Paravel app?")
        raise typer.Exit(code=1)
    run(["uvicorn", "bootstrap.app:asgi", "--host", host, "--port", str(port)] + (["--reload"] if reload else []))

@app.command("route:list")
def route_list():
    """List registered routes by importing routes/web.py and inspecting Router."""
    root = _project_root()
    sys.path.insert(0, str(root))  # import local project modules
    try:
        from bootstrap.app import app as paravel_app  # type: ignore
    except Exception as e:
        print(f"[red][!] Failed to import app: {e}[/red]")
        raise typer.Exit(code=1)
    paravel_app.mount_routes()
    table = Table(title="Routes")
    table.add_column("Method(s)")
    table.add_column("Path")
    table.add_column("Name")
    for r in paravel_app.router.routes:
        table.add_row(",".join(r.methods), r.path, r.name or "")
    print(table)

@app.command("make:model")
def make_model(name: str):
    """Create a new model"""
    root = _project_root()
    models_dir = root / "app" / "Models"
    models_dir.mkdir(parents=True, exist_ok=True)
    path = models_dir / f"{name}.py"
    if path.exists():
        typer.echo(f"[!] Model already exists: {path}")
        raise typer.Exit(code=1)
    content = f"""from paravel.orm.model import Model

class {name}(Model):
    __tablename__ = "{name.lower()}s"
    # TODO: define columns & relationships
"""
    path.write_text(content, encoding="utf-8")
    typer.echo(f"[✓] Created {path}")

@app.command("make:controller")
def make_controller(name: str):
    """Create a new controller"""
    root = _project_root()
    ctrl_dir = root / "app" / "Http" / "Controllers"
    ctrl_dir.mkdir(parents=True, exist_ok=True)
    path = ctrl_dir / f"{name}.py"
    if path.exists():
        typer.echo(f"[!] Controller already exists: {path}")
        raise typer.Exit(code=1)
    content = f"""from paravel.http.controller import Controller
from paravel.core.app import view

class {name}(Controller):
    def index(self, request):
        return view("welcome.blade.py", {{"title": "{name} index"}})
"""
    path.write_text(content, encoding="utf-8")
    typer.echo(f"[✓] Created {path}")

@app.command("make:middleware")
def make_middleware(name: str):
    """Create a new middleware"""
    root = _project_root()
    mw_dir = root / "app" / "Http" / "Middleware"
    mw_dir.mkdir(parents=True, exist_ok=True)
    path = mw_dir / f"{name}.py"
    if path.exists():
        typer.echo(f"[!] Middleware already exists: {path}")
        raise typer.Exit(code=1)
    content = f"""class {name}:
    def __init__(self, app):
        self.app = app
    async def __call__(self, scope, receive, send):
        # TODO: implement
        await self.app(scope, receive, send)
"""
    path.write_text(content, encoding="utf-8")
    typer.echo(f"[✓] Created {path}")


@app.command("make:migration")
def make_migration(name: str):
    """Create a new migration"""
    root = _project_root()
    try:
        from paravel.schema.migrations import create_migration
        path = create_migration(name, root)
        typer.echo(f"[✓] Created migration: {path}")
    except Exception as e:
        typer.echo(f"[!] Failed to create migration: {e}")
        raise typer.Exit(code=1)

@app.command("migrate")
def migrate():
    """Run all pending migrations"""
    root = _project_root()
    try:
        from paravel.schema.migrations import run_migrations
        applied = run_migrations(root)
        if applied:
            typer.echo(f"[✓] Applied {len(applied)} migrations")
        else:
            typer.echo("[✓] No pending migrations")
    except Exception as e:
        typer.echo(f"[!] Migration failed: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:rollback")
def migrate_rollback():
    """Rollback the last migration"""
    root = _project_root()
    try:
        from paravel.schema.migrations import rollback_migrations
        rolled_back = rollback_migrations(root)
        if rolled_back:
            typer.echo(f"[✓] Rolled back {len(rolled_back)} migrations")
        else:
            typer.echo("[✓] No migrations to rollback")
    except Exception as e:
        typer.echo(f"[!] Rollback failed: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:status")
def migrate_status():
    """Show migration status"""
    root = _project_root()
    try:
        from paravel.schema.migrations import get_migration_status
        status = get_migration_status(root)
        
        table = Table(title="Migration Status")
        table.add_column("Revision")
        table.add_column("Description")
        table.add_column("Status")
        
        for migration in status:
            status_text = "✓ Applied" if migration['is_current'] else "Pending"
            if migration['is_head']:
                status_text += " (HEAD)"
            table.add_row(
                migration['revision'][:8],
                migration['description'],
                status_text
            )
        
        print(table)
    except Exception as e:
        typer.echo(f"[!] Failed to get migration status: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:generate")
def migrate_generate():
    """Generate migration from model changes"""
    root = _project_root()
    try:
        from paravel.schema.migrations import MigrationRunner
        runner = MigrationRunner(root)
        path = runner.generate_from_models()
        typer.echo(f"[✓] Generated migration: {path}")
    except Exception as e:
        typer.echo(f"[!] Failed to generate migration: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:reset")
def migrate_reset():
    """Reset all migrations and re-run them"""
    root = _project_root()
    try:
        from paravel.schema.migrations import MigrationRunner
        runner = MigrationRunner(root)
        
        # Rollback all migrations
        runner.rollback_migrations("base")
        typer.echo("[✓] Rolled back all migrations")
        
        # Run all migrations
        runner.run_migrations()
        typer.echo("[✓] Re-ran all migrations")
    except Exception as e:
        typer.echo(f"[!] Reset failed: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:sync")
def migrate_sync():
    """Sync models with database (create missing tables)"""
    root = _project_root()
    try:
        from paravel.schema.model_sync import ModelSynchronizer
        synchronizer = ModelSynchronizer(root)
        
        if synchronizer.sync_models():
            typer.echo("[✓] Models synced with database")
        else:
            typer.echo("[!] Failed to sync models")
            raise typer.Exit(code=1)
    except Exception as e:
        typer.echo(f"[!] Sync failed: {e}")
        raise typer.Exit(code=1)

@app.command("migrate:diff")
def migrate_diff():
    """Show differences between models and database"""
    root = _project_root()
    try:
        from paravel.schema.model_sync import ModelSynchronizer
        synchronizer = ModelSynchronizer(root)
        
        differences = synchronizer.compare_models_with_database()
        
        if differences['missing_tables']:
            typer.echo(f"Missing tables: {', '.join(differences['missing_tables'])}")
        
        if differences['extra_tables']:
            typer.echo(f"Extra tables: {', '.join(differences['extra_tables'])}")
        
        if differences['table_differences']:
            for table, diff in differences['table_differences'].items():
                if diff['missing_columns']:
                    typer.echo(f"Missing columns in {table}: {', '.join(diff['missing_columns'])}")
                if diff['extra_columns']:
                    typer.echo(f"Extra columns in {table}: {', '.join(diff['extra_columns'])}")
        
        if not any([differences['missing_tables'], differences['extra_tables'], differences['table_differences']]):
            typer.echo("[✓] Models and database are in sync")
    except Exception as e:
        typer.echo(f"[!] Failed to compare models: {e}")
        raise typer.Exit(code=1)

def main():
    app()

if __name__ == "__main__":
    main()

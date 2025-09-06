"""
Migration system for Paravel framework.
Provides Laravel-like migration functionality with Alembic integration.
"""

import os
import sys
import importlib.util
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy import create_engine, text, MetaData
from sqlalchemy.orm import sessionmaker
import alembic
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic.runtime.environment import EnvironmentContext
from alembic.operations import Operations
from .schema_builder import SchemaBuilder, Schema


class Migration:
    """Base class for migrations"""
    
    def __init__(self):
        self.connection = None
        self.operations = None
    
    def up(self):
        """Run the migration"""
        raise NotImplementedError("Migration must implement up() method")
    
    def down(self):
        """Rollback the migration"""
        raise NotImplementedError("Migration must implement down() method")
    
    def set_connection(self, connection):
        """Set the database connection"""
        self.connection = connection
    
    def set_operations(self, operations):
        """Set the Alembic operations object"""
        self.operations = operations


class MigrationRunner:
    """Handles running migrations with Alembic integration"""
    
    def __init__(self, project_root: Path, database_url: str = None):
        self.project_root = project_root
        self.migrations_dir = project_root / "database" / "migrations"
        self.versions_dir = self.migrations_dir / "versions"
        self.database_url = database_url or self._get_database_url()
        self.alembic_cfg = self._setup_alembic()
        
    def _get_database_url(self) -> str:
        """Get database URL from config"""
        try:
            # Try to import app config
            sys.path.insert(0, str(self.project_root))
            from config.database import config
            
            connection = config["connections"][config["default"]]
            if connection["driver"] == "sqlite":
                db_path = self.project_root / connection["database"]
                return f"sqlite:///{db_path}"
            elif connection["driver"] == "postgresql":
                return connection["dsn"]
            elif connection["driver"] == "mysql":
                return connection["dsn"]
        except Exception:
            pass
        
        # Fallback to default SQLite
        db_path = self.project_root / "storage" / "app.sqlite3"
        return f"sqlite:///{db_path}"
    
    def _setup_alembic(self) -> Config:
        """Setup Alembic configuration"""
        # Ensure versions directory exists
        self.versions_dir.mkdir(parents=True, exist_ok=True)
        
        # Create alembic.ini if it doesn't exist
        alembic_ini = self.project_root / "alembic.ini"
        if not alembic_ini.exists():
            self._create_alembic_ini()
        
        # Setup Alembic config
        config = Config(str(alembic_ini))
        config.set_main_option("sqlalchemy.url", self.database_url)
        config.set_main_option("script_location", str(self.migrations_dir))
        
        return config
    
    def _create_alembic_ini(self):
        """Create alembic.ini configuration file"""
        alembic_ini_content = f"""[alembic]
script_location = database/migrations
sqlalchemy.url = {self.database_url}

[post_write_hooks]
# post_write_hooks defines scripts or Python functions that are run
# on newly generated revision scripts.  See the documentation for further
# detail and examples

# format using "black" - use the console_scripts runner, against the "black" entrypoint
# hooks = black
# black.type = console_scripts
# black.entrypoint = black
# black.options = -l 79 REVISION_SCRIPT_FILENAME

# Logging configuration
[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic
"""
        
        alembic_ini = self.project_root / "alembic.ini"
        alembic_ini.write_text(alembic_ini_content)
    
    def create_migration(self, name: str) -> Path:
        """Create a new migration file"""
        try:
            # Use Alembic to create the migration
            command.revision(self.alembic_cfg, message=name, autogenerate=False)
            
            # Get the latest migration file
            versions = list(self.versions_dir.glob("*.py"))
            if versions:
                return max(versions, key=lambda p: p.stat().st_mtime)
            else:
                raise Exception("No migration files found")
        except Exception as e:
            raise Exception(f"Failed to create migration: {e}")
    
    def run_migrations(self, target: str = "head") -> List[str]:
        """Run migrations up to target"""
        try:
            command.upgrade(self.alembic_cfg, target)
            return self._get_migration_status()
        except Exception as e:
            raise Exception(f"Failed to run migrations: {e}")
    
    def rollback_migrations(self, target: str = "-1") -> List[str]:
        """Rollback migrations"""
        try:
            command.downgrade(self.alembic_cfg, target)
            return self._get_migration_status()
        except Exception as e:
            raise Exception(f"Failed to rollback migrations: {e}")
    
    def get_migration_status(self) -> List[Dict[str, Any]]:
        """Get current migration status"""
        try:
            script = ScriptDirectory.from_config(self.alembic_cfg)
            with EnvironmentContext(
                self.alembic_cfg,
                script,
                as_sql=False,
                starting_rev=None,
                destination_rev="head"
            ):
                def get_current_revision():
                    from alembic.runtime.migration import MigrationContext
                    from sqlalchemy import create_engine
                    
                    engine = create_engine(self.database_url)
                    with engine.connect() as conn:
                        context = MigrationContext.configure(conn)
                        return context.get_current_revision()
                
                current_rev = get_current_revision()
                head_rev = script.get_current_head()
                
                status = []
                for revision in script.walk_revisions():
                    status.append({
                        'revision': revision.revision,
                        'down_revision': revision.down_revision,
                        'description': revision.doc or 'No description',
                        'is_current': revision.revision == current_rev,
                        'is_head': revision.revision == head_rev
                    })
                
                return status
        except Exception as e:
            raise Exception(f"Failed to get migration status: {e}")
    
    def _get_migration_status(self) -> List[str]:
        """Get list of applied migrations"""
        status = self.get_migration_status()
        return [m['revision'] for m in status if m['is_current']]
    
    def generate_from_models(self) -> Path:
        """Generate migration from model changes"""
        try:
            # Import all models
            sys.path.insert(0, str(self.project_root))
            from app.Models import Blog, User  # Add other models as needed
            
            # Generate migration using Alembic autogenerate
            command.revision(self.alembic_cfg, autogenerate=True, message="Auto-generated from models")
            
            # Get the latest migration file
            versions = list(self.versions_dir.glob("*.py"))
            if versions:
                return max(versions, key=lambda p: p.stat().st_mtime)
            else:
                raise Exception("No migration files found")
                
        except Exception as e:
            raise Exception(f"Failed to generate migration from models: {e}")


# Convenience functions for backward compatibility
def create_migration(name: str, project_root: Path = None) -> Path:
    """Create a new migration file"""
    if project_root is None:
        project_root = Path.cwd()
    runner = MigrationRunner(project_root)
    return runner.create_migration(name)


def run_migrations(project_root: Path = None) -> List[str]:
    """Run all pending migrations"""
    if project_root is None:
        project_root = Path.cwd()
    runner = MigrationRunner(project_root)
    return runner.run_migrations()


def rollback_migrations(project_root: Path = None) -> List[str]:
    """Rollback the last migration"""
    if project_root is None:
        project_root = Path.cwd()
    runner = MigrationRunner(project_root)
    return runner.rollback_migrations()


def get_migration_status(project_root: Path = None) -> List[Dict[str, Any]]:
    """Get migration status"""
    if project_root is None:
        project_root = Path.cwd()
    runner = MigrationRunner(project_root)
    return runner.get_migration_status()
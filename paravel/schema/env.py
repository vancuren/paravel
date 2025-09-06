"""
Alembic environment configuration for Paravel migrations.
This file bridges the Paravel migration DSL with Alembic's migration system.
"""

import os
import sys
from pathlib import Path
from sqlalchemy import engine_from_config, pool
from alembic import context
from sqlalchemy.orm import sessionmaker

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# Import Paravel models
try:
    from app.Models import Blog, User
    from paravel.orm.model import Base
except ImportError:
    # Fallback if models can't be imported
    Base = None

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
if Base:
    target_metadata = Base.metadata
else:
    target_metadata = None

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def get_database_url():
    """Get database URL from Paravel config"""
    try:
        from config.database import config as db_config
        
        connection = db_config["connections"][db_config["default"]]
        if connection["driver"] == "sqlite":
            db_path = project_root / connection["database"]
            return f"sqlite:///{db_path}"
        elif connection["driver"] == "postgresql":
            return connection["dsn"]
        elif connection["driver"] == "mysql":
            return connection["dsn"]
    except Exception:
        pass
    
    # Fallback to default SQLite
    db_path = project_root / "storage" / "app.sqlite3"
    return f"sqlite:///{db_path}"


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # Override the sqlalchemy.url in the config
    config.set_main_option("sqlalchemy.url", get_database_url())
    
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

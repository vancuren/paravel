"""
Model synchronization utilities for Paravel.
Provides functionality to sync models with database schema.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Type
from sqlalchemy import create_engine, MetaData, inspect
from sqlalchemy.orm import sessionmaker
from paravel.orm.model import Model


class ModelSynchronizer:
    """Handles synchronization between models and database schema"""
    
    def __init__(self, project_root: Path, database_url: str = None):
        self.project_root = project_root
        self.database_url = database_url or self._get_database_url()
        self.engine = create_engine(self.database_url)
        self.metadata = MetaData()
        
    def _get_database_url(self) -> str:
        """Get database URL from config"""
        try:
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
    
    def get_model_classes(self) -> List[Type[Model]]:
        """Get all model classes from the app"""
        models = []
        
        try:
            # Import all models from app.Models
            sys.path.insert(0, str(self.project_root))
            from app.Models import Blog, User
            
            models = [Blog, User]
        except ImportError as e:
            print(f"Warning: Could not import models: {e}")
        
        return models
    
    def get_database_tables(self) -> Dict[str, Any]:
        """Get current database tables"""
        inspector = inspect(self.engine)
        tables = {}
        
        for table_name in inspector.get_table_names():
            columns = {}
            for column in inspector.get_columns(table_name):
                columns[column['name']] = {
                    'type': column['type'],
                    'nullable': column['nullable'],
                    'default': column['default'],
                    'primary_key': column.get('primary_key', False)
                }
            
            tables[table_name] = {
                'columns': columns,
                'indexes': inspector.get_indexes(table_name),
                'foreign_keys': inspector.get_foreign_keys(table_name)
            }
        
        return tables
    
    def compare_models_with_database(self) -> Dict[str, Any]:
        """Compare models with current database schema"""
        models = self.get_model_classes()
        db_tables = self.get_database_tables()
        
        differences = {
            'missing_tables': [],
            'extra_tables': [],
            'table_differences': {}
        }
        
        # Get model table names
        model_tables = set()
        for model in models:
            if hasattr(model, '__tablename__'):
                model_tables.add(model.__tablename__)
        
        # Find missing tables (in models but not in DB)
        for table_name in model_tables:
            if table_name not in db_tables:
                differences['missing_tables'].append(table_name)
        
        # Find extra tables (in DB but not in models)
        for table_name in db_tables:
            if table_name not in model_tables:
                differences['extra_tables'].append(table_name)
        
        # Compare existing tables
        for model in models:
            if hasattr(model, '__tablename__'):
                table_name = model.__tablename__
                if table_name in db_tables:
                    table_diff = self._compare_table_with_model(model, db_tables[table_name])
                    if table_diff:
                        differences['table_differences'][table_name] = table_diff
        
        return differences
    
    def _compare_table_with_model(self, model: Type[Model], db_table: Dict[str, Any]) -> Dict[str, Any]:
        """Compare a specific table with its model"""
        differences = {
            'missing_columns': [],
            'extra_columns': [],
            'column_differences': {}
        }
        
        # Get model columns
        model_columns = {}
        if hasattr(model, '__table__'):
            for column in model.__table__.columns:
                model_columns[column.name] = {
                    'type': column.type,
                    'nullable': column.nullable,
                    'default': column.default,
                    'primary_key': column.primary_key
                }
        
        # Compare columns
        db_columns = db_table['columns']
        
        # Missing columns (in model but not in DB)
        for col_name in model_columns:
            if col_name not in db_columns:
                differences['missing_columns'].append(col_name)
        
        # Extra columns (in DB but not in model)
        for col_name in db_columns:
            if col_name not in model_columns:
                differences['extra_columns'].append(col_name)
        
        # Column differences
        for col_name in model_columns:
            if col_name in db_columns:
                model_col = model_columns[col_name]
                db_col = db_columns[col_name]
                
                col_diff = {}
                if str(model_col['type']) != str(db_col['type']):
                    col_diff['type'] = {
                        'model': str(model_col['type']),
                        'database': str(db_col['type'])
                    }
                
                if model_col['nullable'] != db_col['nullable']:
                    col_diff['nullable'] = {
                        'model': model_col['nullable'],
                        'database': db_col['nullable']
                    }
                
                if col_diff:
                    differences['column_differences'][col_name] = col_diff
        
        return differences
    
    def generate_migration_from_differences(self, differences: Dict[str, Any]) -> str:
        """Generate migration code from differences"""
        migration_code = []
        
        # Handle missing tables
        for table_name in differences['missing_tables']:
            migration_code.append(f"    # Create table {table_name}")
            migration_code.append(f"    op.create_table('{table_name}',")
            migration_code.append(f"        # TODO: Add columns based on model")
            migration_code.append(f"    )")
            migration_code.append("")
        
        # Handle extra tables
        for table_name in differences['extra_tables']:
            migration_code.append(f"    # Drop table {table_name}")
            migration_code.append(f"    op.drop_table('{table_name}')")
            migration_code.append("")
        
        # Handle table differences
        for table_name, table_diff in differences['table_differences'].items():
            if table_diff['missing_columns']:
                migration_code.append(f"    # Add missing columns to {table_name}")
                for col_name in table_diff['missing_columns']:
                    migration_code.append(f"    # op.add_column('{table_name}', sa.Column('{col_name}', ...))")
                migration_code.append("")
            
            if table_diff['extra_columns']:
                migration_code.append(f"    # Remove extra columns from {table_name}")
                for col_name in table_diff['extra_columns']:
                    migration_code.append(f"    # op.drop_column('{table_name}', '{col_name}')")
                migration_code.append("")
        
        return "\n".join(migration_code)
    
    def sync_models(self) -> bool:
        """Sync models with database (create missing tables)"""
        try:
            models = self.get_model_classes()
            
            # Create all tables
            for model in models:
                if hasattr(model, '__table__'):
                    model.__table__.create(self.engine, checkfirst=True)
            
            return True
        except Exception as e:
            print(f"Error syncing models: {e}")
            return False

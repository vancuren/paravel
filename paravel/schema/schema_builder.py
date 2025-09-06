"""
Schema builder for creating database tables and columns.
Provides a Laravel-like DSL for defining database schemas.
"""

from sqlalchemy import MetaData, Table, Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey
from sqlalchemy.sql import text
from typing import Any, Optional, Callable, List, Union
from datetime import datetime


class SchemaBuilder:
    """Builder class for creating database table schemas"""
    
    def __init__(self, table_name: str, connection=None):
        self.table_name = table_name
        self.connection = connection
        self.columns = []
        self.indexes = []
        self.foreign_keys = []
        self.primary_key = None
        self.unique_constraints = []
        
    def increments(self, name: str = 'id') -> 'SchemaBuilder':
        """Add an auto-incrementing primary key column"""
        self.primary_key = name
        self.columns.append(Column(name, Integer, primary_key=True, autoincrement=True))
        return self
    
    def big_increments(self, name: str = 'id') -> 'SchemaBuilder':
        """Add a big auto-incrementing primary key column"""
        from sqlalchemy import BigInteger
        self.primary_key = name
        self.columns.append(Column(name, BigInteger, primary_key=True, autoincrement=True))
        return self
    
    def string(self, name: str, length: int = 255) -> 'SchemaBuilder':
        """Add a string column"""
        self.columns.append(Column(name, String(length)))
        return self
    
    def text(self, name: str) -> 'SchemaBuilder':
        """Add a text column"""
        self.columns.append(Column(name, Text))
        return self
    
    def integer(self, name: str) -> 'SchemaBuilder':
        """Add an integer column"""
        self.columns.append(Column(name, Integer))
        return self
    
    def big_integer(self, name: str) -> 'SchemaBuilder':
        """Add a big integer column"""
        from sqlalchemy import BigInteger
        self.columns.append(Column(name, BigInteger))
        return self
    
    def boolean(self, name: str) -> 'SchemaBuilder':
        """Add a boolean column"""
        self.columns.append(Column(name, Boolean))
        return self
    
    def float(self, name: str, precision: int = 8, scale: int = 2) -> 'SchemaBuilder':
        """Add a float column"""
        from sqlalchemy import Numeric
        self.columns.append(Column(name, Numeric(precision, scale)))
        return self
    
    def decimal(self, name: str, precision: int = 8, scale: int = 2) -> 'SchemaBuilder':
        """Add a decimal column"""
        from sqlalchemy import Numeric
        self.columns.append(Column(name, Numeric(precision, scale)))
        return self
    
    def date(self, name: str) -> 'SchemaBuilder':
        """Add a date column"""
        from sqlalchemy import Date
        self.columns.append(Column(name, Date))
        return self
    
    def datetime(self, name: str) -> 'SchemaBuilder':
        """Add a datetime column"""
        self.columns.append(Column(name, DateTime))
        return self
    
    def timestamp(self, name: str) -> 'SchemaBuilder':
        """Add a timestamp column"""
        self.columns.append(Column(name, DateTime))
        return self
    
    def timestamps(self) -> 'SchemaBuilder':
        """Add created_at and updated_at timestamp columns"""
        self.columns.append(Column('created_at', DateTime, nullable=False, default=datetime.utcnow))
        self.columns.append(Column('updated_at', DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow))
        return self
    
    def nullable(self) -> 'SchemaBuilder':
        """Make the last added column nullable"""
        if self.columns:
            self.columns[-1].nullable = True
        return self
    
    def default(self, value: Any) -> 'SchemaBuilder':
        """Set default value for the last added column"""
        if self.columns:
            self.columns[-1].default = value
        return self
    
    def unique(self) -> 'SchemaBuilder':
        """Make the last added column unique"""
        if self.columns:
            self.columns[-1].unique = True
        return self
    
    def index(self, name: Optional[str] = None) -> 'SchemaBuilder':
        """Add an index on the last added column"""
        if self.columns:
            column_name = self.columns[-1].name
            self.indexes.append({'name': name or f'idx_{self.table_name}_{column_name}', 'column': column_name})
        return self
    
    def foreign(self, column: str, table: str, referenced_column: str = 'id') -> 'SchemaBuilder':
        """Add a foreign key constraint"""
        self.foreign_keys.append({
            'column': column,
            'table': table,
            'referenced_column': referenced_column
        })
        return self
    
    def drop_column(self, name: str) -> 'SchemaBuilder':
        """Mark a column for dropping"""
        # This will be handled in the migration runner
        self.columns.append(Column(name, String, nullable=True))  # Placeholder
        return self
    
    def rename_column(self, old_name: str, new_name: str) -> 'SchemaBuilder':
        """Mark a column for renaming"""
        # This will be handled in the migration runner
        return self
    
    def change(self) -> 'SchemaBuilder':
        """Mark the last column for modification"""
        # This will be handled in the migration runner
        return self


class Schema:
    """Static class for schema operations"""
    
    @staticmethod
    def create(table_name: str, callback: Callable[[SchemaBuilder], None]) -> SchemaBuilder:
        """Create a new table"""
        builder = SchemaBuilder(table_name)
        callback(builder)
        return builder
    
    @staticmethod
    def table(table_name: str, callback: Callable[[SchemaBuilder], None]) -> SchemaBuilder:
        """Modify an existing table"""
        builder = SchemaBuilder(table_name)
        callback(builder)
        return builder
    
    @staticmethod
    def drop(table_name: str) -> str:
        """Drop a table"""
        return f"DROP TABLE IF EXISTS {table_name}"
    
    @staticmethod
    def drop_if_exists(table_name: str) -> str:
        """Drop a table if it exists"""
        return f"DROP TABLE IF EXISTS {table_name}"
    
    @staticmethod
    def rename_table(old_name: str, new_name: str) -> str:
        """Rename a table"""
        return f"ALTER TABLE {old_name} RENAME TO {new_name}"

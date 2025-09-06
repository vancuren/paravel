
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine, and_, or_, desc, asc
from typing import Any, List, Optional, Union, Dict, Type
from .db import DB
import os

Base = declarative_base()

class QueryBuilder:
    """Query builder for chaining Eloquent-like methods"""
    
    def __init__(self, model_class: Type['Model']):
        self.model_class = model_class
        self._query = None
        self._wheres = []
        self._order_by = []
        self._limit_value = None
        self._offset_value = None
        
    def _get_session(self):
        """Get database session"""
        # Try to get from app container if available, otherwise create new DB instance
        try:
            from paravel.core.container import Container
            container = Container()
            if hasattr(container, 'db') and container.db:
                return container.db.session()
        except:
            pass
        
        # Fallback to creating new DB instance
        db = DB()
        return db.session()
    
    def where(self, column: str, operator: str = '=', value: Any = None) -> 'QueryBuilder':
        """Add where condition to query"""
        if value is None:
            value = operator
            operator = '='
        
        self._wheres.append((column, operator, value))
        return self
    
    def or_where(self, column: str, operator: str = '=', value: Any = None) -> 'QueryBuilder':
        """Add OR where condition to query"""
        if value is None:
            value = operator
            operator = '='
        
        self._wheres.append(('OR', column, operator, value))
        return self
    
    def where_in(self, column: str, values: List[Any]) -> 'QueryBuilder':
        """Add where in condition"""
        self._wheres.append((column, 'IN', values))
        return self
    
    def where_not_in(self, column: str, values: List[Any]) -> 'QueryBuilder':
        """Add where not in condition"""
        self._wheres.append((column, 'NOT IN', values))
        return self
    
    def where_null(self, column: str) -> 'QueryBuilder':
        """Add where null condition"""
        self._wheres.append((column, 'IS', None))
        return self
    
    def where_not_null(self, column: str) -> 'QueryBuilder':
        """Add where not null condition"""
        self._wheres.append((column, 'IS NOT', None))
        return self
    
    def order_by(self, column: str, direction: str = 'asc') -> 'QueryBuilder':
        """Add order by clause"""
        self._order_by.append((column, direction))
        return self
    
    def limit(self, count: int) -> 'QueryBuilder':
        """Add limit to query"""
        self._limit_value = count
        return self
    
    def offset(self, count: int) -> 'QueryBuilder':
        """Add offset to query"""
        self._offset_value = count
        return self
    
    def _build_query(self):
        """Build the SQLAlchemy query"""
        session = self._get_session()
        query = session.query(self.model_class)
        
        # Apply where conditions
        conditions = []
        for where in self._wheres:
            if len(where) == 4 and where[0] == 'OR':
                # OR condition
                _, column, operator, value = where
                if operator == '=':
                    conditions.append(or_(getattr(self.model_class, column) == value))
                elif operator == '!=':
                    conditions.append(or_(getattr(self.model_class, column) != value))
                elif operator == '>':
                    conditions.append(or_(getattr(self.model_class, column) > value))
                elif operator == '<':
                    conditions.append(or_(getattr(self.model_class, column) < value))
                elif operator == '>=':
                    conditions.append(or_(getattr(self.model_class, column) >= value))
                elif operator == '<=':
                    conditions.append(or_(getattr(self.model_class, column) <= value))
                elif operator == 'IN':
                    conditions.append(or_(getattr(self.model_class, column).in_(value)))
                elif operator == 'NOT IN':
                    conditions.append(or_(~getattr(self.model_class, column).in_(value)))
                elif operator == 'IS':
                    conditions.append(or_(getattr(self.model_class, column).is_(None)))
                elif operator == 'IS NOT':
                    conditions.append(or_(getattr(self.model_class, column).isnot(None)))
            else:
                # Regular condition
                column, operator, value = where
                if operator == '=':
                    conditions.append(getattr(self.model_class, column) == value)
                elif operator == '!=':
                    conditions.append(getattr(self.model_class, column) != value)
                elif operator == '>':
                    conditions.append(getattr(self.model_class, column) > value)
                elif operator == '<':
                    conditions.append(getattr(self.model_class, column) < value)
                elif operator == '>=':
                    conditions.append(getattr(self.model_class, column) >= value)
                elif operator == '<=':
                    conditions.append(getattr(self.model_class, column) <= value)
                elif operator == 'IN':
                    conditions.append(getattr(self.model_class, column).in_(value))
                elif operator == 'NOT IN':
                    conditions.append(~getattr(self.model_class, column).in_(value))
                elif operator == 'IS':
                    conditions.append(getattr(self.model_class, column).is_(None))
                elif operator == 'IS NOT':
                    conditions.append(getattr(self.model_class, column).isnot(None))
        
        if conditions:
            query = query.filter(and_(*conditions))
        
        # Apply order by
        for column, direction in self._order_by:
            if direction.lower() == 'desc':
                query = query.order_by(desc(getattr(self.model_class, column)))
            else:
                query = query.order_by(asc(getattr(self.model_class, column)))
        
        # Apply limit and offset
        if self._limit_value:
            query = query.limit(self._limit_value)
        if self._offset_value:
            query = query.offset(self._offset_value)
        
        return query, session
    
    def get(self) -> List['Model']:
        """Execute query and return results"""
        query, session = self._build_query()
        try:
            results = query.all()
            return results
        finally:
            session.close()
    
    def first(self) -> Optional['Model']:
        """Execute query and return first result"""
        query, session = self._build_query()
        try:
            result = query.first()
            return result
        finally:
            session.close()
    
    def count(self) -> int:
        """Count results"""
        query, session = self._build_query()
        try:
            return query.count()
        finally:
            session.close()
    
    def exists(self) -> bool:
        """Check if any results exist"""
        return self.count() > 0
    
    def paginate(self, page: int = 1, per_page: int = 15) -> Dict[str, Any]:
        """Paginate results"""
        total = self.count()
        offset = (page - 1) * per_page
        
        self.offset(offset).limit(per_page)
        items = self.get()
        
        return {
            'data': items,
            'current_page': page,
            'per_page': per_page,
            'total': total,
            'last_page': (total + per_page - 1) // per_page,
            'from': offset + 1 if items else 0,
            'to': offset + len(items)
        }

class Model(Base):  # ActiveRecord-like shim with Eloquent methods
    __abstract__ = True
    
    # Default fillable attributes (can be overridden in subclasses)
    fillable = []
    
    def __init__(self, **kwargs):
        super().__init__()
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    @classmethod
    def _get_session(cls):
        """Get database session"""
        # Try to get from app container if available, otherwise create new DB instance
        try:
            from paravel.core.container import Container
            container = Container()
            if hasattr(container, 'db') and container.db:
                return container.db.session()
        except:
            pass
        
        # Fallback to creating new DB instance
        db = DB()
        return db.session()
    
    @classmethod
    def query(cls) -> QueryBuilder:
        """Start a new query builder"""
        return QueryBuilder(cls)
    
    @classmethod
    def all(cls) -> List['Model']:
        """Get all records"""
        return cls.query().get()
    
    @classmethod
    def find(cls, id: Any) -> Optional['Model']:
        """Find record by primary key"""
        session = cls._get_session()
        try:
            return session.query(cls).filter(cls.id == id).first()
        finally:
            session.close()
    
    @classmethod
    def find_or_fail(cls, id: Any) -> 'Model':
        """Find record by primary key or raise exception"""
        result = cls.find(id)
        if result is None:
            raise ValueError(f"Model with id {id} not found")
        return result
    
    @classmethod
    def where(cls, column: str, operator: str = '=', value: Any = None) -> QueryBuilder:
        """Start query with where condition"""
        return cls.query().where(column, operator, value)
    
    @classmethod
    def where_in(cls, column: str, values: List[Any]) -> QueryBuilder:
        """Start query with where in condition"""
        return cls.query().where_in(column, values)
    
    @classmethod
    def where_not_in(cls, column: str, values: List[Any]) -> QueryBuilder:
        """Start query with where not in condition"""
        return cls.query().where_not_in(column, values)
    
    @classmethod
    def where_null(cls, column: str) -> QueryBuilder:
        """Start query with where null condition"""
        return cls.query().where_null(column)
    
    @classmethod
    def where_not_null(cls, column: str) -> QueryBuilder:
        """Start query with where not null condition"""
        return cls.query().where_not_null(column)
    
    @classmethod
    def order_by(cls, column: str, direction: str = 'asc') -> QueryBuilder:
        """Start query with order by"""
        return cls.query().order_by(column, direction)
    
    @classmethod
    def limit(cls, count: int) -> QueryBuilder:
        """Start query with limit"""
        return cls.query().limit(count)
    
    @classmethod
    def first(cls) -> Optional['Model']:
        """Get first record"""
        return cls.query().first()
    
    @classmethod
    def count(cls) -> int:
        """Count all records"""
        return cls.query().count()
    
    def save(self) -> 'Model':
        """Save the model instance"""
        session = self._get_session()
        try:
            session.add(self)
            session.commit()
            session.refresh(self)
            return self
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete(self) -> bool:
        """Delete the model instance"""
        session = self._get_session()
        try:
            session.delete(self)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def update(self, **kwargs) -> 'Model':
        """Update the model instance with given attributes"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self.save()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        result = {}
        for column in self.__table__.columns:
            result[column.name] = getattr(self, column.name)
        return result
    
    @classmethod
    def create(cls, **kwargs) -> 'Model':
        """Create and save a new model instance"""
        instance = cls(**kwargs)
        return instance.save()
    
    @classmethod
    def update_or_create(cls, where: Dict[str, Any], defaults: Dict[str, Any] = None) -> 'Model':
        """Update existing record or create new one"""
        defaults = defaults or {}
        
        # Try to find existing record
        query = cls.query()
        for key, value in where.items():
            query = query.where(key, '=', value)
        
        existing = query.first()
        
        if existing:
            # Update existing record
            for key, value in defaults.items():
                setattr(existing, key, value)
            return existing.save()
        else:
            # Create new record
            create_data = {**where, **defaults}
            return cls.create(**create_data)
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(id={getattr(self, 'id', 'None')})>"

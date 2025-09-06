
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

class DB:
    def __init__(self, dsn: str = "sqlite:///storage/app.sqlite3"):
        self.engine = create_engine(dsn, future=True)
        self.SessionLocal = sessionmaker(bind=self.engine, expire_on_commit=False, autoflush=False, autocommit=False)

    def session(self):
        return self.SessionLocal()

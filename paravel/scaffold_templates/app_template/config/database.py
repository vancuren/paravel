
config = {
    "default": "sqlite",
    "connections": {
        "sqlite": {"driver": "sqlite", "database": "storage/app.sqlite3"},
        "postgres": {"driver": "postgresql", "dsn": "postgresql+psycopg://postgres:postgres@localhost:5432/app"},
        "mysql": {"driver": "mysql", "dsn": "mysql+pymysql://root:root@localhost:3306/app"},
    }
}

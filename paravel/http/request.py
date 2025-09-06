
from starlette.requests import Request as StarletteRequest

class Request(StarletteRequest):
    """Wrapper for future helpers (validation, user(), input(), etc.)."""
    pass

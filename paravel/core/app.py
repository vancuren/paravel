
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.requests import Request as StarletteRequest
from starlette.responses import Response as StarletteResponse, PlainTextResponse, RedirectResponse
from starlette.routing import URL
from starlette.staticfiles import StaticFiles
from typing import Callable, Any, List, Optional
from .container import Container
from ..view.engine import ViewEngine
from ..routing.router import Router
from ..orm.db import DB

class Paravel:
    """Main application wrapper inspired by Laravel's Application container."""
    def __init__(self, settings: Optional[dict] = None):
        self.settings = settings or {}
        self.container = Container()
        self.view_engine = ViewEngine(self.settings.get("views_path", "resources/views"))
        self.router = Router()
        self._star = Starlette(debug=self.settings.get("debug", True))
        self._static_mounted = False
        
        # Initialize database
        self.container.db = DB()

    @property
    def star(self) -> Starlette:
        return self._star

    def route(self, path: str, methods: List[str] = ["GET"]):
        def decorator(func: Callable):
            self.router.add(path, func, methods=methods)
            return func
        return decorator

    def mount_routes(self):
        routes = []
        for r in self.router.routes:
            routes.append(Route(r.path, r.handler, methods=r.methods, name=r.name))
        # Starlette's Starlette.routes is a read-only property; mutate the
        # underlying router's routes list to prepend our routes.
        self.star.router.routes[:0] = routes

    def mount_static(self, url_path: str = "/static", directory: str = "public"):
        if not self._static_mounted:
            self._static_mounted = True
            self.star.mount(url_path, StaticFiles(directory=directory), name="static")

    # mini helpers
    def view(self, template_name: str, context: dict = None) -> StarletteResponse:
        html = self.view_engine.render(template_name, context or {})
        from starlette.responses import HTMLResponse
        return HTMLResponse(html)

    # def redirect(self, url: str):
    #     return RedirectResponse(url)

    # def url_for(self, name: str):
    #     return URL(name)

# Simple global helper for 'view(...)' inside controllers
def view(template: str, context: dict = None):
    # This will be patched by bootstrap/app.py in generated apps;
    # here we keep a minimal no-op fallback.
    return PlainTextResponse(f"[View render fallback] {template} -> {context or {}}")

def url_for(name: str):
    return URL(name)

def redirect(url: str):
    return RedirectResponse(url)
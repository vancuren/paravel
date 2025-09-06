
from dataclasses import dataclass
from typing import Callable, List, Optional
import inspect

try:
    # Base controller to detect class-based handlers
    from ..http.controller import Controller as BaseController
except Exception:  # pragma: no cover - fallback if import path changes
    class BaseController:  # type: ignore
        pass

@dataclass
class RouteDef:
    path: str
    handler: Callable
    methods: List[str]
    name: Optional[str] = None

class Router:
    def __init__(self):
        self.routes: List[RouteDef] = []

    def add(self, path: str, handler: Callable, methods: List[str] = ["GET"], name: Optional[str] = None):
        wrapped = self._coerce_handler(handler)
        self.routes.append(RouteDef(path=path, handler=wrapped, methods=methods, name=name))

    # Laravel-like convenience
    def get(self, path: str, handler: Callable, name: Optional[str] = None):
        self.add(path, handler, ["GET"], name)

    def post(self, path: str, handler: Callable, name: Optional[str] = None):
        self.add(path, handler, ["POST"], name)

    def put(self, path: str, handler: Callable, name: Optional[str] = None):
        self.add(path, handler, ["PUT"], name)

    def delete(self, path: str, handler: Callable, name: Optional[str] = None):
        self.add(path, handler, ["DELETE"], name)

    def patch(self, path: str, handler: Callable, name: Optional[str] = None):
        self.add(path, handler, ["PATCH"], name)

    # Helpers
    def _coerce_handler(self, handler: Callable) -> Callable:
        """Allow passing unbound controller methods like BlogController.index.

        If the handler is a function defined on a subclass of BaseController
        and accessed via the class (unbound), instantiate the controller and
        return the bound method so Starlette can call it with just (request).
        """
        # Already a bound method or callable instance
        if inspect.ismethod(handler):
            return handler

        # Function possibly defined on a class (unbound method)
        if inspect.isfunction(handler):
            qual = handler.__qualname__
            if "." in qual:
                cls_name, meth_name = qual.split(".", 1)
                module = inspect.getmodule(handler)
                if module and hasattr(module, cls_name):
                    cls = getattr(module, cls_name)
                    if inspect.isclass(cls) and issubclass(cls, BaseController):
                        instance = cls()  # assume no-arg constructor
                        bound = getattr(instance, meth_name)
                        if callable(bound):
                            return bound

        # Fallback: return as-is
        return handler

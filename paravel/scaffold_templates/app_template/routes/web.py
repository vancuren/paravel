
from paravel.routing.router import Router
from starlette.requests import Request
from paravel.core.app import Paravel, view

router = Router()

def hello(request: Request):
    return view("welcome.blade.py", {"title": "Hello from routes/web.py"})

router.get("/hello", hello, name="hello")

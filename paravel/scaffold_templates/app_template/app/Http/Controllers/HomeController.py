
from paravel.http.controller import Controller
from paravel.core.app import view
from starlette.requests import Request

class HomeController(Controller):
    def index(self, request: Request):
        return view("welcome.blade.py", {"title": "HomeController@index"})

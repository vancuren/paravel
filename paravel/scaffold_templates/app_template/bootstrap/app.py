
from paravel.core.app import Paravel, view as core_view
from starlette.requests import Request
from paravel.http.response import PlainTextResponse

# Initialize Paravel with simple settings
app = Paravel(settings={
    "debug": True,
    "views_path": "resources/views",
})

# Expose ASGI app for uvicorn
asgi = app.star

# Monkey-patch global view() helper to use this app's view engine
def view(template: str, context: dict = None):
    return app.view(template, context or {})

# Example route via decorator
@app.route("/", methods=["GET"])
def welcome(request: Request):
    return view("welcome.blade.py", {"title": "Paravel — It works!"})

# Mount static files from ./public at /static
app.mount_static("/static", "public")

# Import routes file to add additional routes
from routes.web import router as web_router  # noqa: E402
for r in web_router.routes:
    app.router.add(r.path, r.handler, methods=r.methods, name=r.name)

# Apply routes to Starlette
app.mount_routes()

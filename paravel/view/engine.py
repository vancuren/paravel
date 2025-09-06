
import os
from jinja2 import Environment, FileSystemLoader, select_autoescape

class ViewEngine:
    def __init__(self, templates_dir: str = "resources/views", cache_dir: str = ".paravel/cache/views"):
        self.templates_dir = templates_dir
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.env = Environment(
            loader=FileSystemLoader(templates_dir),
            autoescape=select_autoescape(["html", "xml", "blade.py", "jinja", "jinja2", "j2"]),
            enable_async=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, template_name: str, context: dict) -> str:
        # Treat .blade.py as Jinja templates for now; Blade directives are a TODO
        tpl = self.env.get_template(template_name)
        return tpl.render(**context)

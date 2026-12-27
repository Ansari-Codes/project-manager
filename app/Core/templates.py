from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape


BASE_DIR = Path(__file__).resolve().parent.parent / "templates"


@dataclass
class Template:
    path: Path
    context: dict[str, Any]

    def render(self) -> str:
        environment = Environment(
            loader=FileSystemLoader(str(self.path.parent)),
            autoescape=select_autoescape(["html", "xml"]),
        )

        return environment.get_template(
            self.path.name
        ).render(**self.context)


@dataclass(frozen=True)
class TemplateBuilder:
    path: Path

    def build(self, **kwargs: Any) -> Template:
        return Template(
            path=self.path,
            context=kwargs,
        )


class Templates:
    class Email:
        _base = "email"
        verification = TemplateBuilder(
            BASE_DIR / _base / "verification.html"
        )

        verified = TemplateBuilder(
            BASE_DIR / _base / "verified.html"
        )
    
    class SMS:
        _base = "sms"
        verification = TemplateBuilder(
            BASE_DIR / _base / "verification.txt"
        )
        
        verified = TemplateBuilder(
            BASE_DIR / _base / "verified.txt"
        )

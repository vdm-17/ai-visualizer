"""Output theme models."""

from __future__ import annotations

from typing import ClassVar

import tinycss2
from pydantic import BaseModel

from .errors import ModelsError


class OutputThemeModelsError(ModelsError):
    """Output theme models error."""


class CSSValidationError(OutputThemeModelsError):
    """Error: invalid css theme."""


def _parse_css_rules(css: str, target_selector: str) -> str:
    """Parses css rules."""

    rules = tinycss2.parse_stylesheet(
        css, skip_comments=True, skip_whitespace=True
    )

    styles: list[str] = []

    for rule in rules:
        if rule.type == "error":
            raise CSSValidationError
        if rule.type != "qualified-rule":
            continue

        selector = tinycss2.serialize(rule.prelude).strip()
        if selector != target_selector:
            continue

        declarations = tinycss2.parse_declaration_list(
            rule.content, skip_comments=True, skip_whitespace=True
        )
        for decl in declarations:
            if decl.type == "error":
                raise CSSValidationError
            if decl.type == "declaration":
                styles.append(decl.serialize())

    return "\n".join(styles)


def _parse_css_vars(
    css: str,
    target_selector: str,
    target_prefix: str,
) -> dict[str, str]:
    """Parses css vars."""

    full_prefix = f"--{target_prefix}-"

    css_rules = tinycss2.parse_stylesheet(
        css,
        skip_comments=True,
        skip_whitespace=True,
    )

    css_vars: dict[str, str] = {}

    for rule in css_rules:
        if rule.type != "qualified-rule":
            continue

        selector = tinycss2.serialize(rule.prelude).strip()

        if selector != target_selector:
            continue

        for decl in tinycss2.parse_declaration_list(rule.content):
            if decl.type != "declaration":
                continue

            name = decl.lower_name

            if name.startswith(full_prefix):
                value = tinycss2.serialize(decl.value).strip()
                css_vars[name[len(full_prefix) :]] = value

    return css_vars


def _to_camel(name: str) -> str:
    parts = name.split("-")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


class OutputTheme(BaseModel):
    """Output theme."""

    tag: ClassVar[str] = "visualization"
    name: str = ""
    css_style: str = ""

    @classmethod
    def get_css_class(cls, parent_tags: list[str] | None = None) -> str:
        """Returns css selector."""

        tags: list[str] = [*(parent_tags or []), cls.tag]
        return " ".join(f".{tag}" for tag in tags)

    def get_css(self, parent_tags: list[str] | None = None) -> str:
        """Returns css."""

        css_class = self.get_css_class(parent_tags)
        css_style = ";\n".join(
            ["\t" + item.strip() for item in self.css_style.split(";")]
        )

        return f"{css_class} {'{'}\n{css_style}\n{'}'}"

    def get_mermaid_theme(self) -> str:
        """Returns mermaid theme."""

        css = self.get_css()
        css_class = self.get_css_class()
        prefix = "v"

        css_vars = _parse_css_vars(css, css_class, prefix)

        return css_vars.pop("theme", "base")

    def get_mermaid_theme_vars(self) -> dict[str, str]:
        """Returns mermaid theme variables."""

        css = self.get_css()
        css_class = self.get_css_class()
        prefix = "v"

        css_vars = _parse_css_vars(css, css_class, prefix)

        return {_to_camel(k): v for k, v in css_vars.items()}

    @classmethod
    def validate_css(
        cls,
        css: str,
        name: str,
        parent_tags: list[str] | None = None,
    ) -> OutputTheme:
        """Validates css."""

        css_class = cls.get_css_class(parent_tags)
        css_style = _parse_css_rules(css, css_class)

        return OutputTheme(name=name, css_style=css_style)

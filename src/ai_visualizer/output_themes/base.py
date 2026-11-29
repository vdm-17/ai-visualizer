"""Models."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import ClassVar, cast

from cssutils import CSSParser  # pyright: ignore[reportMissingTypeStubs]
from cssutils.css import (  # pyright: ignore[reportMissingTypeStubs]
    CSSRule,
    CSSRuleList,
    CSSStyleDeclaration,
    CSSStyleRule,
)
from pydantic import BaseModel

from .errors import OutputThemesError


class CSSValidationError(OutputThemesError):
    """Error: invalid css."""


def _parse_css_rules(css: str, css_class: str) -> str:
    """Parses css rules."""

    parser = CSSParser()

    parsed_css = parser.parseString(css, encoding="utf-8")  # pyright: ignore[reportUnknownMemberType]
    css_rules = cast(object, parsed_css.cssRules)  # pyright: ignore[reportUnknownMemberType]

    if not isinstance(css_rules, CSSRuleList):
        raise CSSValidationError

    styles: list[str] = []

    for rule in css_rules:  # pyright: ignore[reportUnknownVariableType]
        if not isinstance(rule, CSSRule):
            raise CSSValidationError
        if not isinstance(rule, CSSStyleRule):
            continue

        rule_selector = cast(object, rule.selectorText)  # pyright: ignore[reportUnknownMemberType]
        if not isinstance(rule_selector, str):
            raise CSSValidationError

        if rule_selector != css_class:
            continue

        rule_style = cast(object, rule.style)  # pyright: ignore[reportUnknownMemberType]
        if not isinstance(rule_style, CSSStyleDeclaration):
            raise CSSValidationError

        rule_style_text = rule_style.getCssText()  # pyright: ignore[reportUnknownMemberType]
        styles.append(rule_style_text)

    return "\n".join(styles)


class OutputThemeBase(BaseModel, ABC):
    """Output theme base."""

    tag: ClassVar[str]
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


class ThemeGroupBase(OutputThemeBase, ABC):
    """Theme base."""

    @abstractmethod
    def get_subthemes(self) -> Sequence[OutputThemeBase]:
        """Returns subthemes."""

        raise NotImplementedError

    def get_css(self, parent_tags: list[str] | None = None) -> str:
        """Returns css."""

        base_css = super().get_css(parent_tags)
        tags: list[str] = [self.tag, *(parent_tags or [])]

        subthemes_css: list[str] = [
            subtheme.get_css(tags) for subtheme in self.get_subthemes()
        ]

        return "\n\n".join(base_css, *subthemes_css)


class VisualizationTheme(OutputThemeBase):
    """Text theme."""

    tag: ClassVar[str] = "visualization"

    @classmethod
    def validate_css(
        cls,
        css: str,
        name: str,
        parent_tags: list[str] | None = None,
    ) -> VisualizationTheme:
        """Validates css."""

        css_class = cls.get_css_class(parent_tags)
        css_style = _parse_css_rules(css, css_class)

        return VisualizationTheme(name=name, css_style=css_style)

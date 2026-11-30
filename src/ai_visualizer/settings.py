"""Settings."""

from enum import StrEnum
from typing import Annotated

from langcodes import tag_is_valid
from pydantic import AfterValidator
from pydantic.dataclasses import dataclass


def _validate_lang(lang: str) -> str:
    """Validates lang."""

    if not tag_is_valid(lang):
        raise ValueError("Invalid lang")

    return lang


type ValidLanguage = Annotated[str, AfterValidator(_validate_lang)]


class VisualizationQuality(StrEnum):
    """Visualization quality."""

    MINIMAL = "minimal"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    XHIGH = "xhigh"
    MAX = "max"


@dataclass(slots=True, frozen=True, kw_only=True)
class VisualizationSettings:
    """Visualization settings."""

    quality: VisualizationQuality = VisualizationQuality.MEDIUM
    lang: ValidLanguage = "eng"
    user_instructions: str | None = None


class OutputFormat(StrEnum):
    """Output format."""

    SVG = "svg"
    JPG = "jpg"
    PNG = "png"
    BMP = "bmp"
    TGA = "tga"
    PDF = "pdf"


class BuiltinOutputThemeName(StrEnum):
    """Output theme name."""

    CLASSIC = "classic"
    MODERN = "modern"


@dataclass(slots=True, frozen=True, kw_only=True)
class RenderingSettings:
    """Rendering settings."""

    output_format: OutputFormat = OutputFormat.PDF
    output_theme_name: str = BuiltinOutputThemeName.CLASSIC
    width: int | None = None
    height: int | None = None
    scale: int | None = None
    background_color: str | None = None


@dataclass(slots=True, frozen=True, kw_only=True)
class CachingSettings:
    """Caching settings."""

    use_cached_visualization: bool = False

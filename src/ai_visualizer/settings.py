"""Settings."""

from dataclasses import field
from enum import StrEnum
from gettext import gettext as _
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


@dataclass(slots=True, kw_only=True)
class VisualizationSettings:
    """Visualization settings."""

    quality: VisualizationQuality = field(
        default=VisualizationQuality.MEDIUM,
        metadata={"help": _("Visualization quality")},
    )
    lang: ValidLanguage = field(
        default="eng",
        metadata={"help": _("Visualization lang")},
    )
    user_instructions: str | None = field(
        default=None,
        metadata={"help": _("User instructions to LLM")},
    )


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


@dataclass(slots=True, kw_only=True)
class RenderingSettings:
    """Rendering settings."""

    output_format: OutputFormat = field(
        default=OutputFormat.PDF,
        metadata={"help": _("Output format")},
    )
    output_theme_name: str = field(
        default=BuiltinOutputThemeName.CLASSIC,
        metadata={"help": _("Output theme name")},
    )
    width: int | None = field(
        default=None,
        metadata={"help": _("Output width")},
    )
    height: int | None = field(
        default=None,
        metadata={"help": _("Output height")},
    )
    scale: int | None = field(
        default=None,
        metadata={"help": _("Output scale")},
    )
    background_color: str | None = field(
        default=None,
        metadata={"help": _("Background color")},
    )


@dataclass(slots=True, kw_only=True)
class CachingSettings:
    """Caching settings."""

    use_cached_visualization: bool = field(
        default=False,
        metadata={"help": _("Use cached visualization")},
    )

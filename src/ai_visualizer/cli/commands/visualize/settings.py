"""Settings."""

from gettext import gettext as _
from pathlib import Path

from interaction_models import MessageType

from ai_visualizer.internal.interaction import CLIManager
from ai_visualizer.output_themes.base import VisualizationTheme
from ai_visualizer.settings import (
    CachingSettings,
    OutputFormat,
    RenderingSettings,
    VisualizationQuality,
    VisualizationSettings,
)


async def input_title(
    default: str | None,
) -> str:
    """Inputs visualization title."""

    return await CLIManager.input(
        _("Enter visualization title"),
        default=default,
    )


async def input_description(
    default: str | None,
) -> str:
    """Inputs visualization description."""

    return await CLIManager.input(
        _("Enter visualization description"),
        default=default,
    )


async def input_output_dir(
    default: Path | None,
) -> Path:
    """Inputs output directory path."""

    return await CLIManager.input(
        _("Enter output directory path"),
        default=default,
        validator=Path,
    )


async def input_visualization_settings(
    defaults: VisualizationSettings,
) -> VisualizationSettings:
    """Inputs visualization settings."""

    await CLIManager.print(_("Visualization settings"), MessageType.TITLE)

    quality_options: list[tuple[VisualizationQuality, str]] = [
        (VisualizationQuality.MINIMAL, _("minimal")),
        (VisualizationQuality.LOW, _("low")),
        (VisualizationQuality.MEDIUM, _("medium")),
        (VisualizationQuality.HIGH, _("high")),
        (VisualizationQuality.XHIGH, _("xhigh")),
        (VisualizationQuality.MAX, _("max")),
    ]

    quality = await CLIManager.select(
        quality_options,
        default=defaults.quality,
        title=_("Quality levels"),
        message=_("Select quality"),
    )
    lang = await CLIManager.input(
        _("Enter visualization lang"),
        default=defaults.lang,
    )
    user_instructions = (
        await CLIManager.input(
            _("Enter additional instructions"),
            default="",
        )
    ).strip() or None

    return VisualizationSettings(
        quality=quality,
        lang=lang,
        user_instructions=user_instructions,
    )


async def input_rendering_settings(
    defaults: RenderingSettings,
    output_themes: list[VisualizationTheme],
) -> RenderingSettings:
    """Inputs serialization settings."""

    await CLIManager.print(_("Rendering settings"), MessageType.TITLE)

    output_format = await CLIManager.select(
        [
            (output_format, str(output_format))
            for output_format in OutputFormat
        ],
        default=defaults.output_format,
        title=_("Output formats"),
        message=_("Select output format"),
    )
    output_theme_name = await CLIManager.select(
        [(theme.name, theme.name) for theme in output_themes],
        default=defaults.output_theme_name,
        title=_("Output themes"),
        message=_("Select output theme"),
    )

    return RenderingSettings(
        output_format=output_format,
        output_theme_name=output_theme_name,
    )


async def input_caching_settings(defaults: CachingSettings) -> CachingSettings:
    """Inputs caching settings."""

    await CLIManager.print(_("Caching settings"), MessageType.TITLE)

    use_cached_visualization = await CLIManager.confirm(
        _("Use cached visualization?"),
        default=defaults.use_cached_visualization,
    )

    return CachingSettings(use_cached_visualization=use_cached_visualization)

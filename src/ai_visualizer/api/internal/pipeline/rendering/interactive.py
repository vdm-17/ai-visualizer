"""Interactive."""

from gettext import gettext as _
from pathlib import Path

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from interaction_models.settings import MessageType

from ai_visualizer.output_themes.base import VisualizationTheme
from ai_visualizer.settings import (
    OutputFormat,
    RenderingSettings,
)


async def input_output_dir(
    default: Path | None,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> Path:
    """Inputs output directory path."""

    return await interaction_manager.input(
        _("Enter output directory path"),
        default=default,
        validator=Path,
    )


async def input_settings(
    defaults: RenderingSettings,
    output_themes_map: dict[str, VisualizationTheme],
    interaction_manager: type[AsyncInteractionManagerBase],
) -> RenderingSettings:
    """Inputs settings."""

    await interaction_manager.print(_("Rendering settings"), MessageType.TITLE)

    output_format = await interaction_manager.select(
        [
            (output_format, str(output_format))
            for output_format in OutputFormat
        ],
        default=defaults.output_format,
        title=_("Output formats"),
        message=_("Select output format"),
    )
    output_theme_name = await interaction_manager.select(
        [(theme_name, theme_name) for theme_name in output_themes_map],
        default=defaults.output_theme_name,
        title=_("Output themes"),
        message=_("Select output theme"),
    )

    return RenderingSettings(
        output_format=output_format,
        output_theme_name=output_theme_name,
    )

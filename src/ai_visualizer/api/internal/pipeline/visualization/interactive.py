"""Interactive."""

from gettext import gettext as _

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from interaction_models.settings import MessageType

from ai_visualizer.settings import VisualizationQuality, VisualizationSettings


async def input_title(
    default: str | None,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> str:
    """Inputs visualization title."""

    return await interaction_manager.input(
        _("Enter visualization title"),
        default=default,
    )


async def input_description(
    default: str | None,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> str:
    """Inputs visualization description."""

    return await interaction_manager.input(
        _("Enter visualization description"),
        default=default,
    )


async def input_settings(
    defaults: VisualizationSettings,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> VisualizationSettings:
    """Inputs settings."""

    await interaction_manager.print(
        _("Visualization settings"), MessageType.TITLE
    )

    quality_options: list[tuple[VisualizationQuality, str]] = [
        (VisualizationQuality.MINIMAL, _("minimal")),
        (VisualizationQuality.LOW, _("low")),
        (VisualizationQuality.MEDIUM, _("medium")),
        (VisualizationQuality.HIGH, _("high")),
        (VisualizationQuality.XHIGH, _("xhigh")),
        (VisualizationQuality.MAX, _("max")),
    ]

    quality = await interaction_manager.select(
        quality_options,
        default=defaults.quality,
        title=_("Quality levels"),
        message=_("Select quality"),
    )
    lang = await interaction_manager.input(
        _("Enter visualization lang"),
        default=defaults.lang,
    )
    user_instructions = (
        await interaction_manager.input(
            _("Enter additional instructions"),
            default="",
        )
    ).strip() or None

    return VisualizationSettings(
        quality=quality,
        lang=lang,
        user_instructions=user_instructions,
    )


async def input_use_cached_visualization(
    default: bool,
    interaction_manager: type[AsyncInteractionManagerBase],
) -> bool:
    """Inputs use cached visualization."""

    return await interaction_manager.confirm(
        _("Use cached visualization"),
        default=default,
    )

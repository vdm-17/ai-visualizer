"""Settings input."""

from gettext import gettext as _

from bidict import bidict
from langcodes import tag_is_valid

from ai_visualizer.interaction import InteractionManagerBase, MessageType
from ai_visualizer.output_themes.base import VisualizationTheme
from ai_visualizer.settings import (
    CachingSettings,
    OutputFormat,
    RenderingSettings,
    VisualizationQuality,
    VisualizationSettings,
)


def _input_visualization_settings(
    *,
    quality: VisualizationQuality | None,
    lang: str | None,
    user_instructions: str | None,
    default_lang: str,
    interaction_manager: type[InteractionManagerBase],
) -> VisualizationSettings:
    """Inputs visualization settings."""

    defaults = VisualizationSettings()

    interaction_manager.print()
    interaction_manager.print(
        _("Visualization settings"), MessageType.TITLE_LEVEL_1
    )

    if quality is None:
        quality_choices_map: bidict[str, VisualizationQuality] = bidict(
            {
                _("minimal"): VisualizationQuality.MINIMAL,
                _("low"): VisualizationQuality.LOW,
                _("medium"): VisualizationQuality.MEDIUM,
                _("high"): VisualizationQuality.HIGH,
                _("xhigh"): VisualizationQuality.XHIGH,
                _("max"): VisualizationQuality.MAX,
            }
        )
        interaction_manager.print()
        quality_choice = interaction_manager.choice(
            [*quality_choices_map],
            default=quality_choices_map.inv[defaults.quality],
            title=_("Quality levels"),
            prompt=_("Select quality"),
        )
        quality = quality_choices_map[quality_choice]

    if lang is None:
        interaction_manager.print()

        while True:
            lang = interaction_manager.input(
                _("Enter visualization lang"),
                default=default_lang,
            ).strip()

            if tag_is_valid(lang):
                break

            interaction_manager.print(
                "Please, enter valid lang", MessageType.ERROR
            )

    if user_instructions is None:
        interaction_manager.print()
        user_instructions = (
            interaction_manager.input(
                _("Enter additional instructions"),
                default="",
            ).strip()
            or None
        )

    return VisualizationSettings(
        quality=quality,
        lang=lang,
        user_instructions=user_instructions,
    )


def get_visualization_settings(
    *,
    quality: VisualizationQuality | None,
    lang: str | None,
    user_instructions: str | None,
    default_lang: str,
    interaction_manager: type[InteractionManagerBase],
    interactive: bool,
) -> VisualizationSettings:
    """Returns visualization settings."""

    if interactive:
        return _input_visualization_settings(
            quality=quality,
            lang=lang,
            user_instructions=user_instructions,
            default_lang=default_lang,
            interaction_manager=interaction_manager,
        )

    defaults = VisualizationSettings()

    return VisualizationSettings(
        quality=(quality or defaults.quality),
        lang=(lang or defaults.lang),
        user_instructions=(user_instructions or defaults.user_instructions),
    )


def _input_rendering_settings(
    *,
    output_format: OutputFormat | None,
    output_theme_name: str | None,
    output_themes: list[VisualizationTheme],
    interaction_manager: type[InteractionManagerBase],
) -> RenderingSettings:
    """Inputs serialization settings."""

    defaults = RenderingSettings()

    interaction_manager.print()
    interaction_manager.print(
        _("Rendering settings"), MessageType.TITLE_LEVEL_1
    )

    if output_format is None:
        interaction_manager.print()
        output_format = interaction_manager.choice(
            [*OutputFormat],
            default=defaults.output_format,
            title=_("Output formats"),
            prompt=_("Select output format"),
        )

    if output_theme_name is None:
        interaction_manager.print()
        output_theme_name = interaction_manager.choice(
            [theme.name for theme in output_themes],
            default=defaults.output_theme_name,
            title=_("Output themes"),
            prompt=_("Select output theme"),
        )

    return RenderingSettings(
        output_format=output_format,
        output_theme_name=output_theme_name,
    )


def get_rendering_settings(
    *,
    output_format: OutputFormat | None,
    output_theme_name: str | None,
    output_themes: list[VisualizationTheme],
    interaction_manager: type[InteractionManagerBase],
    interactive: bool,
) -> RenderingSettings:
    """Returns rendering settings."""

    if interactive:
        return _input_rendering_settings(
            output_format=output_format,
            output_theme_name=output_theme_name,
            output_themes=output_themes,
            interaction_manager=interaction_manager,
        )

    defaults = RenderingSettings()

    return RenderingSettings(
        output_format=(output_format or defaults.output_format),
        output_theme_name=(output_theme_name or defaults.output_theme_name),
    )


def _input_caching_settings(
    *,
    use_cached_visualization: bool | None,
    interaction_manager: type[InteractionManagerBase],
) -> CachingSettings:
    """Inputs caching settings."""

    defaults = CachingSettings()

    interaction_manager.print()
    interaction_manager.print(_("Caching settings"), MessageType.TITLE_LEVEL_1)

    if use_cached_visualization is None:
        interaction_manager.print()
        use_cached_visualization = interaction_manager.confirm(
            _("Use cached visualization?"),
            default=defaults.use_cached_visualization,
        )

    return CachingSettings(use_cached_visualization=use_cached_visualization)


def get_caching_settings(
    *,
    use_cached_visualization: bool | None,
    interaction_manager: type[InteractionManagerBase],
    interactive: bool,
) -> CachingSettings:
    """Returns caching settings."""

    if interactive:
        return _input_caching_settings(
            use_cached_visualization=use_cached_visualization,
            interaction_manager=interaction_manager,
        )

    defaults = CachingSettings()

    return CachingSettings(
        use_cached_visualization=(
            use_cached_visualization or defaults.use_cached_visualization
        ),
    )

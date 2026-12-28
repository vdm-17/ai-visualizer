"""Core."""

import mermaidx
from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)

from ai_visualizer.api.models.output_theme import OutputTheme
from ai_visualizer.api.models.visualization import Visualization
from ai_visualizer.settings import RenderingSettings

from .dispatcher import run_method_dispatcher
from .errors import RenderingError, UnsupportedOutputThemeError
from .interactive import input_settings
from .logger import LOGGER


async def render_visualization(
    visualization: Visualization,
    settings: RenderingSettings,
    *,
    output_themes_map: dict[str, OutputTheme],
    interaction_manager: type[AsyncInteractionManagerBase],
    interactive: bool,
) -> str | bytes:
    """Renders visualization."""

    if interactive:
        settings = await input_settings(
            settings, output_themes_map, interaction_manager
        )

    if settings.output_theme_name not in output_themes_map:
        raise UnsupportedOutputThemeError

    output_theme = output_themes_map[settings.output_theme_name]

    try:
        mermaid_diagram = mermaidx.render(  # pyright: ignore[reportUnknownMemberType]
            visualization.mermaid_code,
            config={
                "theme": output_theme.get_mermaid_theme(),
                "themeVariables": output_theme.get_mermaid_theme_vars(),
                "themeCSS": output_theme.get_css(),
            },
        )
    except Exception as e:
        LOGGER.exception(
            f'Unable to render "{visualization.title}" visualization'
        )
        raise RenderingError from e

    rendered_data = run_method_dispatcher(mermaid_diagram, settings)

    return rendered_data

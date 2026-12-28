"""Orchestrator."""

from pathlib import Path

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)

from ai_visualizer.api.cache import VisualizerCache
from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.api.models.output_theme import OutputTheme
from ai_visualizer.api.models.visualization import Visualization
from ai_visualizer.settings import (
    OutputFormat,
    RenderingSettings,
    VisualizationSettings,
)

from .rendering import render_visualization
from .saving import save_rendered_visualization
from .visualization import visualize_information


async def run_visualization(
    title: str | None,
    description: str | None,
    *,
    credentials: VisualizerCredentials,
    config: VisualizerConfig,
    cache: VisualizerCache | None,
    settings: VisualizationSettings,
    interaction_manager: type[AsyncInteractionManagerBase],
    use_cached_visualization: bool,
    show_progress: bool,
    interactive: bool,
) -> Visualization:
    """Runs visualization."""

    return await visualize_information(
        title,
        description,
        credentials=credentials,
        config=config,
        cache=cache,
        settings=settings,
        interaction_manager=interaction_manager,
        use_cached_visualization=use_cached_visualization,
        show_progress=show_progress,
        interactive=interactive,
    )


async def run_visualization_rendering(
    visualization: Visualization,
    *,
    settings: RenderingSettings,
    output_themes_map: dict[str, OutputTheme],
    interaction_manager: type[AsyncInteractionManagerBase],
    interactive: bool,
) -> str | bytes:
    """Runs visualization rendering."""

    return await render_visualization(
        visualization,
        settings=settings,
        output_themes_map=output_themes_map,
        interaction_manager=interaction_manager,
        interactive=interactive,
    )


async def run_visualization_saving(
    title: str,
    rendered_data: str | bytes,
    output_dir: Path | None,
    output_format: OutputFormat,
    *,
    interaction_manager: type[AsyncInteractionManagerBase],
    show_progress: bool,
    interactive: bool,
) -> Path:
    """Runs visualization saving."""

    return await save_rendered_visualization(
        title,
        rendered_data,
        output_dir,
        output_format,
        interaction_manager=interaction_manager,
        show_progress=show_progress,
        interactive=interactive,
    )

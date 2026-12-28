"""Core."""

import asyncio
from os import PathLike
from pathlib import Path
from typing import Literal, overload

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from pydantic import BaseModel, Field, SkipValidation

from ai_visualizer.api.builtin_themes.all import load_builtin_output_themes
from ai_visualizer.api.models.output_theme import OutputTheme
from ai_visualizer.internal.interaction import CLIManager
from ai_visualizer.settings import (
    RenderingSettings,
    VisualizationSettings,
)

from .cache import VisualizerCache
from .config import VisualizerConfig
from .credentials import VisualizerCredentials
from .dictconfig import VisualizerConfigDict
from .errors import (
    VisualizationError,
)
from .internal.pipeline import (
    run_visualization,
    run_visualization_rendering,
    save_rendered_visualization,
)
from .logger import LOGGER
from .models.visualization import Visualization


class Visualizer(BaseModel):
    """Visualizer."""

    credentials: VisualizerCredentials
    config: VisualizerConfig | VisualizerConfigDict | None = None
    custom_output_themes: list[OutputTheme] | None = None
    cache: VisualizerCache | None = None
    interaction_manager: SkipValidation[type[AsyncInteractionManagerBase]] = (
        Field(default_factory=lambda: CLIManager)
    )

    def _get_config(self) -> VisualizerConfig:
        """Returns configuration."""

        return VisualizerConfig.model_validate(self.config)

    async def _get_output_themes_map(self) -> dict[str, OutputTheme]:
        """Returns output themes map."""

        output_themes: list[OutputTheme] = [
            *await load_builtin_output_themes()
        ]

        if self.custom_output_themes:
            output_themes += self.custom_output_themes

        return {theme.name: theme for theme in output_themes}

    @overload
    async def visualize(
        self,
        title: str,
        description: str,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: Literal[False] = False,
    ) -> Visualization: ...
    @overload
    async def visualize(
        self,
        title: str | None = None,
        description: str | None = None,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: Literal[True],
    ) -> Visualization: ...
    async def visualize(
        self,
        title: str | None = None,
        description: str | None = None,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: bool = False,
    ) -> Visualization:
        """Visualizes information."""

        LOGGER.info("Visualizing information")

        settings = settings or VisualizationSettings()

        config = self._get_config()

        try:
            visualization = await run_visualization(
                title,
                description,
                credentials=self.credentials,
                config=config,
                cache=self.cache,
                settings=settings,
                interaction_manager=self.interaction_manager,
                use_cached_visualization=use_cached_visualization,
                show_progress=show_progress,
                interactive=interactive,
            )
        except Exception as e:
            LOGGER.exception("Unable to visualize information")
            raise VisualizationError from e

        LOGGER.info("Information visualized successfully")

        return visualization

    @overload
    def visualize_sync(
        self,
        title: str,
        description: str,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: Literal[False] = False,
    ) -> Visualization: ...
    @overload
    def visualize_sync(
        self,
        title: str | None = None,
        description: str | None = None,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: Literal[True],
    ) -> Visualization: ...
    def visualize_sync(
        self,
        title: str | None = None,
        description: str | None = None,
        *,
        settings: VisualizationSettings | None = None,
        use_cached_visualization: bool = False,
        show_progress: bool = False,
        interactive: bool = False,
    ) -> Visualization:
        """Visualizes information synchronously."""

        if interactive:
            visualization_coroutine = self.visualize(
                title,
                description,
                settings=settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=show_progress,
                interactive=interactive,
            )
        elif title is None:
            raise VisualizationError(
                "Interactive mode is disabled.Title must be specified."
            )
        elif description is None:
            raise VisualizationError(
                "Interactive mode is disabled.Description must be specified."
            )
        else:
            visualization_coroutine = self.visualize(
                title,
                description,
                settings=settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=show_progress,
                interactive=interactive,
            )

        return asyncio.run(visualization_coroutine)

    async def render_visualization(
        self,
        visualization: Visualization,
        *,
        settings: RenderingSettings | None = None,
        interactive: bool = False,
    ) -> str | bytes:
        """Renders visualization."""

        LOGGER.info(f'Rendering "{visualization.title}" visualization')

        settings = settings or RenderingSettings()
        output_themes_map = await self._get_output_themes_map()

        rendered_data = await run_visualization_rendering(
            visualization,
            settings=settings,
            output_themes_map=output_themes_map,
            interaction_manager=self.interaction_manager,
            interactive=interactive,
        )

        LOGGER.info(
            f'"{visualization.title}" visualization rendered successfully'
        )

        return rendered_data

    def render_visualization_sync(
        self,
        visualization: Visualization,
        *,
        settings: RenderingSettings | None = None,
        interactive: bool = False,
    ) -> str | bytes:
        """Renders visualization synchronously."""

        return asyncio.run(
            self.render_visualization(
                visualization,
                settings=settings,
                interactive=interactive,
            )
        )

    @overload
    async def save_visualization(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str],
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: Literal[False] = False,
    ) -> Path: ...
    @overload
    async def save_visualization(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str] | None = None,
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: Literal[True],
    ) -> Path: ...
    async def save_visualization(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str] | None = None,
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: bool = False,
    ) -> Path:
        """Saves visualization."""

        LOGGER.info(f'Saving "{visualization.title}" visualization')

        if output_dir is not None:
            output_dir = Path(output_dir)

        rendering_settings = rendering_settings or RenderingSettings()

        rendered_data = await self.render_visualization(
            visualization, settings=rendering_settings
        )

        output_path = await save_rendered_visualization(
            visualization.title,
            rendered_data,
            output_dir,
            rendering_settings.output_format,
            interaction_manager=self.interaction_manager,
            show_progress=show_progress,
            interactive=interactive,
        )

        return output_path

    @overload
    def save_visualization_sync(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str],
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: Literal[False] = False,
    ) -> Path: ...
    @overload
    def save_visualization_sync(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str] | None = None,
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: Literal[True],
    ) -> Path: ...
    def save_visualization_sync(
        self,
        visualization: Visualization,
        output_dir: str | PathLike[str] | None = None,
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
        interactive: bool = False,
    ) -> Path:
        """Saves visualization synchronously."""

        if interactive:
            saving_corotine = self.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
                show_progress=show_progress,
                interactive=interactive,
            )
        elif output_dir is None:
            raise VisualizationError(
                "Interactive mode is disabled."
                "Output directory must be specified."
            )
        else:
            saving_corotine = self.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
                show_progress=show_progress,
                interactive=interactive,
            )

        return asyncio.run(saving_corotine)

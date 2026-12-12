"""Core."""

import asyncio
from pathlib import Path, PurePath

import aiofiles
import mermaidx  # pyright: ignore[reportMissingTypeStubs]
from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from interaction_models.settings import MessageType
from pydantic import BaseModel, Field, SkipValidation
from pydantic_ai import AgentRunError

from ai_visualizer.internal.interaction import CLIManager
from ai_visualizer.output_themes.all import load_builtin_output_themes
from ai_visualizer.output_themes.base import VisualizationTheme
from ai_visualizer.settings import (
    CachingSettings,
    OutputFormat,
    RenderingSettings,
    VisualizationSettings,
)

from ..models import Visualization
from .cache import VisualizerCache
from .config import VisualizerConfig as VisualizerCustomConfig
from .credentials import VisualizerCredentials
from .errors import (
    UnsupportedOutputThemeError,
    VisualizationError,
    VisualizationRenderingError,
    VisualizationSavingError,
)
from .internal.agents.visualization import (
    VISUALIZATION_AGENT,
    VisualizationDependencies,
)
from .internal.config import VisualizerConfig
from .internal.utils import (
    get_llm_model,
    get_llm_provider,
    prepare_output_path,
)


class Visualizer(BaseModel):
    """Visualizer."""

    credentials: VisualizerCredentials
    custom_config: VisualizerCustomConfig | None = None
    custom_output_themes: list[VisualizationTheme] | None = None
    cache: VisualizerCache | None = None
    interaction_manager: SkipValidation[type[AsyncInteractionManagerBase]] = (
        Field(default_factory=lambda: CLIManager)
    )

    def _get_config(self) -> VisualizerConfig:
        """Returns configuration."""

        return VisualizerConfig.load(self.custom_config)

    async def _get_output_themes_map(self) -> dict[str, VisualizationTheme]:
        """Returns output themes map."""

        output_themes: list[VisualizationTheme] = [
            *await load_builtin_output_themes()
        ]

        if self.custom_output_themes:
            output_themes += self.custom_output_themes

        return {theme.name: theme for theme in output_themes}

    async def visualize(
        self,
        title: str,
        description: str,
        *,
        visualization_settings: VisualizationSettings | None = None,
        caching_settings: CachingSettings | None = None,
        show_progress: bool = False,
    ) -> Visualization:
        """Visualizes information."""

        visualization_settings = (
            visualization_settings or VisualizationSettings()
        )
        caching_settings = caching_settings or CachingSettings()

        if caching_settings.use_cached_visualization and self.cache:
            visualization = self.cache.visualizations.get_visualization(
                description,
                visualization_settings,
            )
            if visualization:
                return visualization

        config = self._get_config()
        llm_provider = get_llm_provider(
            self.credentials.llm_api_key,
            config.llm_api,
        )

        visualization_agent_llm_model = get_llm_model(
            config.agents.visualization.llm_model,
            llm_provider,
        )
        visualization_deps = VisualizationDependencies(
            quality=visualization_settings.quality,
            lang=visualization_settings.lang,
            title=title,
            mermaid_generation_agent_config=config.agents.mermaid_generation,
            mermaid_correction_agent_config=config.agents.mermaid_correction,
            llm_provider=llm_provider,
            interaction_manager=self.interaction_manager,
            show_progress=show_progress,
        )

        try:
            agent_response = await VISUALIZATION_AGENT.run(
                description,
                model=visualization_agent_llm_model,
                deps=visualization_deps,
                instructions=visualization_settings.user_instructions,
            )
        except AgentRunError as e:
            raise VisualizationError from e

        visualization = agent_response.output

        if self.cache:
            await self.cache.visualizations.cache_visualization(
                visualization,
                description=description,
                settings=visualization_settings,
            )

        return visualization

    def visualize_sync(
        self,
        title: str,
        description: str,
        *,
        visualization_settings: VisualizationSettings | None = None,
        caching_settings: CachingSettings | None = None,
        show_progress: bool = False,
    ) -> Visualization:
        """Visualizes information synchronously."""

        return asyncio.run(
            self.visualize(
                title,
                description,
                visualization_settings=visualization_settings,
                caching_settings=caching_settings,
                show_progress=show_progress,
            )
        )

    async def render_visualization(
        self,
        visualization: Visualization,
        settings: RenderingSettings | None = None,
    ) -> str | bytes:
        """Renders visualization."""

        settings = settings or RenderingSettings()

        output_themes_map = await self._get_output_themes_map()

        if settings.output_theme_name not in output_themes_map:
            raise UnsupportedOutputThemeError

        output_theme = output_themes_map[settings.output_theme_name]

        try:
            diagram_base = mermaidx.render(  # pyright: ignore[reportUnknownMemberType]
                visualization.mermaid_code,
                config={
                    "theme": output_theme.get_mermaid_theme(),
                    "themeVariables": output_theme.get_mermaid_theme_vars(),
                    "themeCSS": output_theme.get_css(),
                },
            )
        except Exception as e:
            raise VisualizationRenderingError from e

        match settings.output_format:
            case OutputFormat.SVG:
                try:
                    return diagram_base.svg()
                except Exception as e:
                    raise VisualizationRenderingError from e
            case OutputFormat.JPG:
                try:
                    return diagram_base.jpg(
                        width=settings.width,
                        height=settings.height,
                        scale=settings.scale,
                        background=settings.background_color,
                    )
                except Exception as e:
                    raise VisualizationRenderingError from e
            case OutputFormat.PNG:
                try:
                    return diagram_base.png(
                        width=settings.width,
                        height=settings.height,
                        scale=settings.scale,
                        background=settings.background_color,
                    )
                except Exception as e:
                    raise VisualizationRenderingError from e
            case OutputFormat.BMP:
                try:
                    return diagram_base.bmp(
                        width=settings.width,
                        height=settings.height,
                        scale=settings.scale,
                        background=settings.background_color,
                    )
                except Exception as e:
                    raise VisualizationRenderingError from e
            case OutputFormat.TGA:
                try:
                    return diagram_base.tga(
                        width=settings.width,
                        height=settings.height,
                        scale=settings.scale,
                        background=settings.background_color,
                    )
                except Exception as e:
                    raise VisualizationRenderingError from e
            case OutputFormat.PDF:
                try:
                    return diagram_base.pdf(
                        width=settings.width,
                        height=settings.height,
                        scale=(settings.scale or 1),
                        background=settings.background_color,
                    )
                except Exception as e:
                    raise VisualizationRenderingError from e

    def render_visualization_sync(
        self,
        visualization: Visualization,
        settings: RenderingSettings | None = None,
    ) -> str | bytes:
        """Renders visualization synchronously."""

        return asyncio.run(self.render_visualization(visualization, settings))

    async def save_visualization(
        self,
        visualization: Visualization,
        output_dir: str | PurePath,
        *,
        rendering_settings: RenderingSettings | None = None,
        show_progress: bool = False,
    ) -> Path:
        """Saves visualization."""

        rendering_settings = rendering_settings or RenderingSettings()

        output_path = prepare_output_path(
            output_dir=Path(output_dir),
            output_format=rendering_settings.output_format,
            output_title=visualization.title,
        )
        data = await self.render_visualization(
            visualization, rendering_settings
        )

        try:
            if isinstance(data, str):
                async with aiofiles.open(
                    output_path,
                    "w",
                    encoding="utf-8",
                ) as f:
                    await f.write(data)
            else:
                async with aiofiles.open(output_path, "wb") as f:
                    await f.write(data)
        except OSError as e:
            raise VisualizationSavingError from e

        if show_progress:
            await self.interaction_manager.print(
                f"Visualization sucessfully saved at {output_path.resolve()}",
                MessageType.SUCCESS,
            )

        return output_path

    def save_visualization_sync(
        self,
        visualization: Visualization,
        output_dir: str | PurePath,
        *,
        rendering_settings: RenderingSettings,
    ) -> Path:
        """Saves visualization synchronously."""

        return asyncio.run(
            self.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
            )
        )

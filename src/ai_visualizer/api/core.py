"""Core."""

import asyncio
from pathlib import Path, PurePath

import aiofiles
import mermaidx  # pyright: ignore[reportMissingTypeStubs]
from interaction_models import InteractionManagerBase
from pydantic_ai import AgentRunError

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
from .config import VisualizerConfig as VisualizerUserConfig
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
from .internal.config import VisualizerConfig as VisualizerInternalConfig
from .internal.interaction import InteractionManager
from .internal.utils import (
    get_llm_model,
    get_llm_provider,
    prepare_output_path,
)


class Visualizer:
    """Visualizer."""

    def __init__(
        self,
        credentials: VisualizerCredentials,
        config: VisualizerUserConfig | None = None,
        output_themes: list[VisualizationTheme] | None = None,
        cache: VisualizerCache | None = None,
        interaction_manager: type[InteractionManagerBase] | None = None,
    ) -> None:
        self.credentials = credentials
        self.config = VisualizerInternalConfig.load(config)

        builtin_output_themes = load_builtin_output_themes()
        self.output_themes: dict[str, VisualizationTheme] = {
            theme.name: theme
            for theme in [*builtin_output_themes, *(output_themes or [])]
        }

        self.cache = cache
        self.interaction_manager = interaction_manager or InteractionManager

    async def visualize(
        self,
        title: str,
        description: str,
        *,
        visualization_settings: VisualizationSettings | None = None,
        caching_settings: CachingSettings | None = None,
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

        llm_provider = get_llm_provider(
            self.credentials.llm_api_key,
            self.config.llm_api,
        )

        visualization_agent_llm_model = get_llm_model(
            self.config.agents.visualization.llm_model,
            llm_provider,
        )
        visualization_deps = VisualizationDependencies(
            quality=visualization_settings.quality,
            lang=visualization_settings.lang,
            title=title,
            mermaid_generation_agent_config=self.config.agents.mermaid_generation,
            mermaid_correction_agent_config=self.config.agents.mermaid_correction,
            llm_provider=llm_provider,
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
            self.cache.visualizations.cache_visualization(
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
    ) -> Visualization:
        """Visualizes information synchronously."""

        return asyncio.run(
            self.visualize(
                title,
                description,
                visualization_settings=visualization_settings,
                caching_settings=caching_settings,
            )
        )

    def render_visualization(
        self,
        visualization: Visualization,
        settings: RenderingSettings,
    ) -> str | bytes:
        """Renders visualization."""

        if settings.output_theme_name not in self.output_themes:
            raise UnsupportedOutputThemeError

        output_theme = self.output_themes[settings.output_theme_name]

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

    async def save_visualization(
        self,
        visualization: Visualization,
        output_dir: str | PurePath,
        *,
        rendering_settings: RenderingSettings,
    ) -> Path:
        """Saves visualization."""

        data = self.render_visualization(visualization, rendering_settings)
        output_path = prepare_output_path(
            output_dir=Path(output_dir),
            output_format=rendering_settings.output_format,
            output_title=visualization.title,
        )

        try:
            if isinstance(data, str):
                async with aiofiles.open(
                    output_path, "w", encoding="utf-8"
                ) as f:
                    await f.write(data)
            else:
                async with aiofiles.open(output_path, "wb") as f:
                    await f.write(data)
        except OSError as e:
            raise VisualizationSavingError from e

        return output_path

    def save_visualization_sync(
        self,
        visualization: Visualization,
        output_dir: str | PurePath,
        *,
        rendering_settings: RenderingSettings,
    ) -> Path:
        """Saves visualization."""

        return asyncio.run(
            self.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
            )
        )

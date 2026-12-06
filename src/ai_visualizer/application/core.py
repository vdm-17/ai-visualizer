"""Core."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

import pydantic_ai
from interaction_models import InteractionManagerBase
from pydantic import BaseModel, SkipValidation

from ai_visualizer.api import Visualizer
from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.settings import (
    OutputFormat,
    VisualizationQuality,
)

from .cache import Cache
from .config import Config
from .credentials import Credentials
from .definitions import EnvVariable
from .output_themes import OutputThemes
from .settings import (
    get_caching_settings,
    get_rendering_settings,
    get_visualization_settings,
)


class Application(BaseModel):
    """Application."""

    credentials: Credentials
    config: Config
    output_themes: OutputThemes
    cache: Cache
    interaction_manager: SkipValidation[type[InteractionManagerBase]]

    @classmethod
    async def load(
        cls,
        interaction_manager: type[InteractionManagerBase],
    ) -> Application:
        """Returns application."""

        data = await asyncio.gather(
            Credentials.load(),
            Config.load(),
            OutputThemes.load(),
            Cache.load(),
        )

        return Application(
            credentials=data[0],
            config=data[1],
            output_themes=data[2],
            cache=data[3],
            interaction_manager=interaction_manager,
        )

    def _get_visualizer(self) -> Visualizer:
        """Returns visualizer."""

        credentials = VisualizerCredentials(
            llm_api_key=self.credentials.llm_api_key
        )
        config = VisualizerConfig(
            llm_api={
                "provider": self.config.llm_api.provider.value,
                "base_url": self.config.llm_api.base_url,
            },
            agents={
                "visualization": {
                    "llm_model": self.config.agents.visualization.llm_model,
                    "max_output_tokens": (
                        self.config.agents.visualization.max_output_tokens
                    ),
                },
                "mermaid_generation": {
                    "llm_model": (
                        self.config.agents.mermaid_generation.llm_model
                    ),
                    "thinking_level": (
                        self.config.agents.mermaid_generation.thinking_level
                    ),
                    "max_output_tokens": (
                        self.config.agents.mermaid_generation.max_output_tokens
                    ),
                },
                "mermaid_correction": {
                    "llm_model": (
                        self.config.agents.mermaid_correction.llm_model
                    ),
                    "thinking_level": (
                        self.config.agents.mermaid_correction.thinking_level
                    ),
                    "max_output_tokens": (
                        self.config.agents.mermaid_correction.max_output_tokens
                    ),
                },
            },
        )

        return Visualizer(
            credentials=credentials,
            custom_config=config,
            custom_output_themes=self.output_themes.custom,
            interaction_manager=self.interaction_manager,
        )

    def _prepare_env(self) -> None:
        """Prepares environment."""

        pydantic_ai.BANNER_ENABLED = False

    async def visualize(
        self,
        title: str,
        description: str,
        output_dir: Path | None,
        *,
        output_format: OutputFormat | None,
        output_theme_name: str | None,
        quality: VisualizationQuality | None,
        lang: str | None,
        user_instructions: str | None,
        use_cached_visualization: bool | None,
        verbose: bool,
        interactive: bool,
    ) -> Path:
        """Visualizes information."""

        if not output_dir:
            env_output_dir = os.getenv(EnvVariable.OUTPUT_DIR)

            if env_output_dir:
                output_dir = Path(env_output_dir)

        if not output_dir:
            output_dir = Path()

        self._prepare_env()
        visualizer = self._get_visualizer()

        rendering_settings = get_rendering_settings(
            output_format=output_format,
            output_theme_name=output_theme_name,
            output_themes=self.output_themes.all,
            interaction_manager=self.interaction_manager,
            interactive=interactive,
        )
        visualization_settings = get_visualization_settings(
            quality=quality,
            lang=lang,
            user_instructions=user_instructions,
            default_lang=self.config.interface.lang,
            interaction_manager=self.interaction_manager,
            interactive=interactive,
        )
        caching_settings = get_caching_settings(
            use_cached_visualization=use_cached_visualization,
            interaction_manager=self.interaction_manager,
            interactive=interactive,
        )

        if verbose:
            self.interaction_manager.print()
            self.interaction_manager.print("Visualizing information...")

        visualization = await visualizer.visualize(
            title,
            description,
            visualization_settings=visualization_settings,
            caching_settings=caching_settings,
            show_progress=verbose,
        )
        return await visualizer.save_visualization(
            visualization,
            output_dir,
            rendering_settings=rendering_settings,
            show_progress=verbose,
        )

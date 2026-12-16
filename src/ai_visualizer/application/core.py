"""Core."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Literal, overload

import pydantic_ai
from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from pydantic import BaseModel, SkipValidation

from ai_visualizer.api import Visualizer
from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.settings import (
    RenderingSettings,
    VisualizationSettings,
)

from .cache import Cache
from .config import Config
from .credentials import Credentials
from .definitions import EnvVariable
from .errors import VisualizerRunningError
from .logger import LOGGER
from .output_themes import OutputThemes


class Application(BaseModel):
    """Application."""

    credentials: Credentials
    config: Config
    output_themes: OutputThemes
    cache: Cache
    interaction_manager: SkipValidation[type[AsyncInteractionManagerBase]]

    @classmethod
    async def load(
        cls,
        interaction_manager: type[AsyncInteractionManagerBase],
    ) -> Application:
        """Returns application."""

        LOGGER.debug("Loading application")

        credentials, config, output_themes, cache = await asyncio.gather(
            Credentials.load(),
            Config.load(),
            OutputThemes.load(),
            Cache.load(),
        )

        app = Application(
            credentials=credentials,
            config=config,
            output_themes=output_themes,
            cache=cache,
            interaction_manager=interaction_manager,
        )

        LOGGER.debug("Application loaded successfully")

        return app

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

    @overload
    async def run_visualizer(
        self,
        title: str | None = None,
        description: str | None = None,
        output_dir: str | os.PathLike[str] | None = None,
        *,
        visualization_settings: VisualizationSettings | None = None,
        rendering_settings: RenderingSettings | None = None,
        use_cached_visualization: bool = False,
        verbose: bool = True,
        interactive: Literal[True] = True,
    ) -> Path: ...
    @overload
    async def run_visualizer(
        self,
        title: str,
        description: str,
        output_dir: str | os.PathLike[str] | None = None,
        *,
        visualization_settings: VisualizationSettings | None = None,
        rendering_settings: RenderingSettings | None = None,
        use_cached_visualization: bool = False,
        verbose: bool = True,
        interactive: Literal[False],
    ) -> Path: ...
    async def run_visualizer(
        self,
        title: str | None = None,
        description: str | None = None,
        output_dir: str | os.PathLike[str] | None = None,
        *,
        visualization_settings: VisualizationSettings | None = None,
        rendering_settings: RenderingSettings | None = None,
        use_cached_visualization: bool = False,
        verbose: bool = True,
        interactive: bool = True,
    ) -> Path:
        """Runs visualizer."""

        LOGGER.debug("Running visualizer")

        if not output_dir:
            output_dir = os.getenv(EnvVariable.OUTPUT_DIR)

        if output_dir is None:
            output_dir = Path()
        else:
            output_dir = Path(output_dir)

        pydantic_ai.BANNER_ENABLED = False

        visualizer = self._get_visualizer()

        if interactive:
            visualization = await visualizer.visualize(
                title,
                description,
                visualization_settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=verbose,
                interactive=interactive,
            )
        elif title is None:
            raise VisualizerRunningError(
                "Interactive mode is disabled. Title must be specified."
            )
        elif description is None:
            raise VisualizerRunningError(
                "Interactive mode is disabled. Description must be specified."
            )
        else:
            visualization = await visualizer.visualize(
                title,
                description,
                visualization_settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=verbose,
                interactive=interactive,
            )

        output_path = await visualizer.save_visualization(
            visualization,
            output_dir,
            rendering_settings=rendering_settings,
            show_progress=verbose,
        )

        LOGGER.debug("Visualizer running completed successfully")

        return output_path

"""Core."""

from __future__ import annotations

import asyncio
import os
from gettext import gettext as _
from pathlib import Path
from typing import Literal, overload

import pydantic_ai
from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from pydantic import BaseModel, SkipValidation

from ai_visualizer.api.core import Visualizer
from ai_visualizer.settings import (
    RenderingSettings,
    VisualizationSettings,
)

from .cache import Cache
from .configs import Configs
from .credentials import Credentials
from .definitions import EnvVariable
from .errors import VisualizerRunningError
from .logger import LOGGER
from .output_themes import OutputThemes
from .settings import Settings


class Application(BaseModel):
    """Application."""

    credentials: Credentials
    settings: Settings
    configs: Configs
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

        (
            credentials,
            settings,
            configs,
            output_themes,
            cache,
        ) = await asyncio.gather(
            Credentials.load(),
            Settings.load(),
            Configs.load(),
            OutputThemes.load(),
            Cache.load(),
        )

        app = Application(
            credentials=credentials,
            settings=settings,
            configs=configs,
            output_themes=output_themes,
            cache=cache,
            interaction_manager=interaction_manager,
        )

        LOGGER.debug("Application loaded successfully")

        return app

    async def _get_visualizer(self, config_name: str) -> Visualizer:
        """Returns visualizer."""

        config = await self.configs.load_visualizer_config(config_name)
        credentials = await self.credentials.load_visualizer_credentials(
            config
        )

        return Visualizer(
            credentials=credentials,
            config=config,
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
        config_name: str | None = None,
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
        config_name: str | None = None,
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
        config_name: str | None = None,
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

        config_name = (
            config_name or self.settings.visualizer.default_config_name
        )

        pydantic_ai.BANNER_ENABLED = False

        if interactive:
            config_name = await self.interaction_manager.select(
                [(name, name) for name in self.configs.visualizer_sources],
                default=config_name,
                message=_("Select configuration"),
            )

            visualizer = await self._get_visualizer(config_name)

            visualization = await visualizer.visualize(
                title,
                description,
                settings=visualization_settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=verbose,
                interactive=interactive,
            )
            output_path = await visualizer.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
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
        elif output_dir is None:
            raise VisualizerRunningError(
                "Interactive mode is disabled. "
                "Output directory must be specified."
            )
        else:
            visualizer = await self._get_visualizer(config_name)

            visualization = await visualizer.visualize(
                title,
                description,
                settings=visualization_settings,
                use_cached_visualization=use_cached_visualization,
                show_progress=verbose,
                interactive=interactive,
            )
            output_path = await visualizer.save_visualization(
                visualization,
                output_dir,
                rendering_settings=rendering_settings,
                show_progress=verbose,
                interactive=interactive,
            )

        LOGGER.debug("Visualizer running completed successfully")

        return output_path

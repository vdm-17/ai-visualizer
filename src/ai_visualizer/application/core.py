"""Core."""

import os
from pathlib import Path

import pydantic_ai
from interaction_models import InteractionManagerBase, MessageType

from ai_visualizer.api import Visualizer
from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.settings import (
    OutputFormat,
    VisualizationQuality,
)

from .config import Config
from .credentials import Credentials
from .definitions import EnvVariable
from .output_themes import OutputThemes
from .settings import (
    get_caching_settings,
    get_rendering_settings,
    get_visualization_settings,
)


class Application:
    """Application."""

    def __init__(
        self,
        interaction_manager: type[InteractionManagerBase],
    ) -> None:
        self._credentials = Credentials.load()
        self._config = Config.load()
        self._output_themes = OutputThemes.load()
        self._interaction_manager = interaction_manager

    def _get_visualizer(self) -> Visualizer:
        """Returns visualizer."""

        credentials = VisualizerCredentials(
            llm_api_key=self._credentials.llm_api_key
        )
        config = VisualizerConfig(
            llm_api={
                "provider": self._config.llm_api.provider.value,
                "base_url": self._config.llm_api.base_url,
            },
            agents={
                "visualization": {
                    "llm_model": self._config.agents.visualization.llm_model,
                    "max_output_tokens": (
                        self._config.agents.visualization.max_output_tokens
                    ),
                },
                "mermaid_generation": {
                    "llm_model": (
                        self._config.agents.mermaid_generation.llm_model
                    ),
                    "thinking_level": (
                        self._config.agents.mermaid_generation.thinking_level
                    ),
                    "max_output_tokens": (
                        self._config.agents.mermaid_generation.max_output_tokens
                    ),
                },
                "mermaid_correction": {
                    "llm_model": (
                        self._config.agents.mermaid_correction.llm_model
                    ),
                    "thinking_level": (
                        self._config.agents.mermaid_correction.thinking_level
                    ),
                    "max_output_tokens": (
                        self._config.agents.mermaid_correction.max_output_tokens
                    ),
                },
            },
        )

        return Visualizer(
            credentials=credentials,
            config=config,
            output_themes=self._output_themes.custom,
            interaction_manager=self._interaction_manager,
        )

    def _prepare_env(self) -> None:
        """Prepares environment."""

        pydantic_ai.BANNER_ENABLED = False

    def visualize(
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
    ) -> None:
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
            output_themes=self._output_themes.all,
            interaction_manager=self._interaction_manager,
            interactive=interactive,
        )
        visualization_settings = get_visualization_settings(
            quality=quality,
            lang=lang,
            user_instructions=user_instructions,
            default_lang=self._config.interface.lang,
            interaction_manager=self._interaction_manager,
            interactive=interactive,
        )
        caching_settings = get_caching_settings(
            use_cached_visualization=use_cached_visualization,
            interaction_manager=self._interaction_manager,
            interactive=interactive,
        )

        if verbose:
            self._interaction_manager.print()
            self._interaction_manager.print("Visualizing information...")

        visualization = visualizer.visualize_sync(
            title,
            description,
            visualization_settings=visualization_settings,
            caching_settings=caching_settings,
        )
        output_path = visualizer.save_visualization_sync(
            visualization,
            output_dir,
            rendering_settings=rendering_settings,
        )

        if verbose:
            self._interaction_manager.print()
            self._interaction_manager.print(
                f"Visualization sucessfully saved at {output_path.resolve()}",
                MessageType.SUCCESS,
            )

"""Configuration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import ValidationError

from ai_visualizer.config import GeneralConfig

from .errors import InternalError


class ConfigError(InternalError):
    """Configuration error."""


class VisualizerConfigError(ConfigError):
    """Visualizer configuration error."""


class ConfigLoadingError(VisualizerConfigError):
    """Error: unable to load visualizer config."""


class VisualizerConfig(GeneralConfig):
    """Visualizer configuration."""

    @classmethod
    def load(
        cls,
        config_map: Mapping[Any, Any] | None = None,
    ) -> VisualizerConfig:
        """Loads configuration."""

        try:
            return VisualizerConfig.model_validate(config_map)
        except ValidationError as e:
            raise ConfigLoadingError from e

"""Configurations."""

from __future__ import annotations

import os
from pathlib import Path

import aiofiles
import aiofiles.os
import aiofiles.ospath
from pydantic import BaseModel, Field

from ai_visualizer.api.config import VisualizerConfig

from ..definitions import APP_DIRS, EnvVariable
from .builtin import BUILTIN_CONFIG_SOURCES
from .errors import ConfigLoadingError, ConfigSavingError
from .logger import LOGGER


def _get_source_dir() -> Path:
    """Returns path to the source."""

    return Path(os.getenv(EnvVariable.CONFIG_DIR) or APP_DIRS.user_config_path)


class Configs(BaseModel):
    """Configurations."""

    visualizer_builtin_sources: dict[str, Path] = Field(
        default_factory=lambda: BUILTIN_CONFIG_SOURCES,
        init=False,
    )
    visualizer_custom_sources: dict[str, Path] | None = None

    @property
    def visualizer_sources(self) -> dict[str, Path]:
        """All sources mapping."""

        return {
            **self.visualizer_builtin_sources,
            **(self.visualizer_custom_sources or {}),
        }

    @classmethod
    async def load(cls, source_dir: Path | None = None) -> Configs:
        """Loads config."""

        LOGGER.info("Loading configurations")

        if not source_dir:
            source_dir = _get_source_dir()

        visualizer_custom_sources: dict[str, Path] = {}

        try:
            for entry in await aiofiles.os.scandir(source_dir):
                entry = Path(entry)
                if (
                    await aiofiles.ospath.isfile(entry)
                    and entry.suffix == ".toml"
                ):
                    visualizer_config_name = entry.name.removesuffix(
                        entry.suffix
                    )
                    visualizer_custom_sources[visualizer_config_name] = entry
        except OSError as e:
            raise ConfigLoadingError from e

        configs = Configs(
            visualizer_custom_sources=(visualizer_custom_sources or None),
        )

        LOGGER.info("Configurations loaded successfully")

        return configs

    async def load_visualizer_config(self, name: str) -> VisualizerConfig:
        """Loads visualizer configuration by name."""

        LOGGER.info("Loading visualizer configuration")

        if name not in self.visualizer_sources:
            raise ConfigLoadingError

        source_path = self.visualizer_sources[name]

        if not (
            await aiofiles.ospath.exists(source_path)
            and await aiofiles.ospath.isfile(source_path)
        ):
            raise ConfigLoadingError

        try:
            async with aiofiles.open(source_path, encoding="utf-8") as f:
                config_toml = await f.read()
        except OSError as e:
            raise ConfigLoadingError from e

        config = VisualizerConfig.from_toml(config_toml)

        LOGGER.info("Summarizer configuration loaded successfully")

        return config

    @classmethod
    async def generate_default(cls, output_path: Path | None = None) -> None:
        """Generates default configuration."""

        LOGGER.info("Generating default configuration")

        if not output_path:
            output_path = _get_source_dir() / "default-config.toml"

        config_toml = VisualizerConfig().to_toml()

        try:
            async with aiofiles.open(output_path, "w", encoding="utf-8") as f:
                await f.write(config_toml)
        except OSError as e:
            raise ConfigSavingError from e

        LOGGER.info("Default configuration generated successfully")

    async def save(self, output_dir: Path | None = None) -> None:
        """Saves configuration."""

        LOGGER.info("Saving configuration")

        if not output_dir:
            output_dir = _get_source_dir()

        try:
            await aiofiles.os.makedirs(output_dir, exist_ok=True)
        except OSError as e:
            raise ConfigLoadingError from e

        for config_name in self.visualizer_custom_sources or {}:
            config_toml = (
                await self.load_visualizer_config(config_name)
            ).to_toml()
            output_path = output_dir / f"{config_name}.toml"

            try:
                async with aiofiles.open(
                    output_path, "w", encoding="utf-8"
                ) as f:
                    await f.write(config_toml)
            except OSError as e:
                raise ConfigSavingError from e

        LOGGER.info("Configuration saved successfully")

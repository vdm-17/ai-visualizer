"""Configuration."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import cast

import aiofiles
import aiofiles.os
import aiofiles.ospath
import tomli_w
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    model_serializer,
    model_validator,
)

from ai_visualizer.config import GeneralConfig

from .definitions import APP_DIRS, EnvVariable
from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("config")


class ConfigError(ApplicationError):
    """Config error."""


class ConfigSavingError(ConfigError):
    """Error: unable to save config."""


class ConfigLoadingError(ConfigError):
    """Error: unable to load config."""


class ConfigGenerationError(ConfigError):
    """Error: unable to generate config."""


def _get_source_path() -> Path:
    """Returns path to the source."""

    return Path(
        os.getenv(EnvVariable.CONFIG_FILE)
        or APP_DIRS.user_config_path / "config.toml"
    )


class InterfaceConfig(BaseModel):
    """Interface configuration."""

    lang: str = "eng"


class Config(GeneralConfig):
    """Configuration."""

    interface: InterfaceConfig = Field(default_factory=InterfaceConfig)
    disable_cache: bool = False

    @classmethod
    async def load(
        cls,
        source_path: Path | None = None,
    ) -> Config:
        """Loads configuration."""

        LOGGER.debug("Loading configuration")

        if not source_path:
            source_path = Path(
                os.getenv(EnvVariable.CONFIG_FILE)
                or APP_DIRS.user_config_path / "config.toml"
            )

        if await aiofiles.ospath.exists(
            source_path
        ) and not await aiofiles.ospath.isdir(source_path):
            try:
                async with aiofiles.open(source_path, encoding="utf-8") as f:
                    config_toml = await f.read()
                    config_map = tomllib.loads(config_toml)
            except (OSError, tomllib.TOMLDecodeError) as e:
                raise ConfigLoadingError from e

            try:
                config = Config.model_validate(config_map)
            except ValidationError as e:
                raise ConfigLoadingError from e
        else:
            config = Config()

        LOGGER.debug("Configuration loaded successfully")

        return config

    @classmethod
    async def generate_default(cls, output_path: Path) -> None:
        """Generates default config."""

        LOGGER.debug("Generating default configuration")

        await Config().save(output_path)

        LOGGER.debug("Default configuration generated successfully")

    @model_serializer
    def _serialize(self) -> dict[str, object]:
        general: dict[str, object] = {}
        others: dict[str, dict[str, object]] = {}

        for key in Config.model_fields:
            if key == "general":
                raise ValueError("The general key is reserved")

            value = getattr(self, key)

            if isinstance(value, BaseModel) and not isinstance(value, Config):
                others[key] = value.model_dump()
            else:
                general[key] = value

        return {"general": general, **others}

    @model_validator(mode="before")
    def _ungroup_general(cls, data: object) -> dict[object, object]:
        if not isinstance(data, dict):
            raise TypeError("Input must be a JSON object")

        data = cast(dict[object, object], data.copy())

        general = data.pop("general", {})
        if not isinstance(general, dict):
            raise TypeError("general must be a dict")

        return {**general, **data}

    def get_toml_text(self) -> str:
        """Returns config toml text."""

        return tomli_w.dumps(self.model_dump())

    async def save(self, output_path: Path | None = None) -> None:
        """Saves configuration."""

        LOGGER.debug("Saving configuration")

        if not output_path:
            output_path = _get_source_path()

        config_toml = self.get_toml_text()

        try:
            if not await aiofiles.ospath.exists(output_path.parent):
                await aiofiles.os.mkdir(output_path.parent)

            async with aiofiles.open(output_path, "w", encoding="utf-8") as f:
                await f.write(config_toml)
        except OSError as e:
            raise ConfigSavingError from e

        LOGGER.debug("Configuration saved successfully")

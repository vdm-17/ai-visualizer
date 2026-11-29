"""Configuration."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import cast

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


class ConfigError(ApplicationError):
    """Config error."""


class ConfigSavingError(ConfigError):
    """Error: unable to save config."""


class ConfigLoadingError(ConfigError):
    """Error: unable to load config."""


class ConfigGenerationError(ConfigError):
    """Error: unable to generate config."""


def get_config_path() -> Path:
    """Returns config path."""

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

    def save(self, filename: Path) -> None:
        """Saves config."""

        config_toml = self.get_toml_text()

        try:
            Path(filename).parent.mkdir(parents=True, exist_ok=True)

            with open(filename, "w", encoding="utf-8") as f:
                f.write(config_toml)
        except OSError as e:
            raise ConfigSavingError from e

    def dump(self) -> None:
        """Dumps config."""

        filename = get_config_path()
        self.save(filename)

    @classmethod
    def load(
        cls,
        filename: Path | None = None,
    ) -> Config:
        """Loads config."""

        if not filename:
            config_path = get_config_path()

            if config_path.exists() and not config_path.is_dir():
                filename = config_path

        if not filename:
            return Config()

        try:
            with open(filename, "rb") as f:
                config = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError) as e:
            raise ConfigLoadingError from e

        try:
            return Config.model_validate(config)
        except ValidationError as e:
            raise ConfigLoadingError from e

    @classmethod
    def generate_default(cls, filename: Path) -> None:
        """Generates default config."""

        Config().save(filename)

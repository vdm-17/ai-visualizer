"""Configuration models."""

import tomllib
from typing import Self

import tomli_w
from pydantic import BaseModel, ValidationError

from ai_visualizer.internal.utils import is_any_dict

from .errors import ModelsError


class ConfigModelsError(ModelsError):
    """Configuration models error."""


class TOMLValidationError(ConfigModelsError):
    """Error: invalid toml configuration."""


class TOMLSerializationError(ConfigModelsError):
    """Error: unable to serialize configuration to toml text."""


class ConfigUnitBase(BaseModel):
    """Configuration unit base."""


class ConfigBaseUnitBase(BaseModel):
    """Configuration base unit base."""

    @classmethod
    def from_toml(cls, config_toml: str) -> Self:
        """Returns configuration from toml text."""

        try:
            config_map = tomllib.loads(config_toml)
            config = cls.model_validate(config_map)
        except (tomllib.TOMLDecodeError, ValidationError) as e:
            raise TOMLValidationError from e

        return config

    def to_toml(self) -> str:
        """Serializes configuration to toml text."""

        return tomli_w.dumps(self.model_dump())


class ConfigUnitsGroupBase(ConfigUnitBase):
    """Configuration units group base."""

    @classmethod
    def from_toml(cls, config_toml: str) -> Self:
        """Returns configuration from toml text."""

        try:
            config_map = tomllib.loads(config_toml)
        except tomllib.TOMLDecodeError as e:
            raise TOMLValidationError from e

        general = config_map.pop("general", {})

        if not is_any_dict(general):
            raise TOMLValidationError("general must be a dict")

        config_map.update(general)

        try:
            config = cls.model_validate(config_map)
        except ValidationError as e:
            raise TOMLValidationError from e

        return config

    def to_toml(self) -> str:
        """Serializes configuration to toml text."""

        config_map = self.model_dump()

        general: dict[str, object] = {}

        for key, value in config_map.items():
            if key == "general":
                raise TOMLSerializationError("The general key is reserved")

            if not is_any_dict(value):
                general[key] = config_map.pop(key)

        config_map["general"] = general

        return tomli_w.dumps(self.model_dump())

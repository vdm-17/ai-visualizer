"""Settings."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path

import aiofiles
import aiofiles.os
import aiofiles.ospath
import tomli_w
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
)

from .definitions import APP_DIRS, EnvVariable
from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("settings")


class SettingsError(ApplicationError):
    """Settings error."""


class SettingsSavingError(SettingsError):
    """Error: unable to save settings."""


class SettingsLoadingError(SettingsError):
    """Error: unable to load settings."""


class SettingsGenerationError(SettingsError):
    """Error: unable to generate settings."""


def _get_source_path() -> Path:
    """Returns path to the source."""

    return Path(
        os.getenv(EnvVariable.SETTINGS_FILE)
        or APP_DIRS.user_data_path / "settings.toml"
    )


class VisualizerSettings(BaseModel):
    """Visualizer settings."""

    default_config_name: str = "medium-cost"


class CacheSettings(BaseModel):
    """Cache settings."""

    enable: bool = True


class InterfaceSettings(BaseModel):
    """Interface settings."""

    lang: str = "eng"


class Settings(BaseModel):
    """Settings."""

    visualizer: VisualizerSettings = Field(default_factory=VisualizerSettings)
    cache: CacheSettings = Field(default_factory=CacheSettings)
    interface: InterfaceSettings = Field(default_factory=InterfaceSettings)

    @classmethod
    async def load(
        cls,
        source_path: Path | None = None,
    ) -> Settings:
        """Loads settings."""

        LOGGER.info("Loading settings")

        if not source_path:
            source_path = _get_source_path()

        if await aiofiles.ospath.exists(
            source_path
        ) and await aiofiles.ospath.isfile(source_path):
            try:
                async with aiofiles.open(source_path, encoding="utf-8") as f:
                    settings_map = tomllib.loads(await f.read())
            except (OSError, tomllib.TOMLDecodeError) as e:
                raise SettingsLoadingError from e

            try:
                settings = Settings.model_validate(settings_map)
            except ValidationError as e:
                raise SettingsLoadingError from e
        else:
            settings = Settings()

        LOGGER.info("Settings loaded successfully")

        return settings

    @classmethod
    async def generate_default(cls, output_path: Path | None = None) -> None:
        """Generates default config."""

        LOGGER.info("Generating default settings")

        await Settings().save(output_path)

        LOGGER.info("Settings generated successfully")

    def to_toml(self) -> str:
        """Serializes configuration to toml."""

        return tomli_w.dumps(self.model_dump())

    async def save(self, output_path: Path | None = None) -> None:
        """Saves settings."""

        LOGGER.info("Saving settings")

        if not output_path:
            output_path = _get_source_path()

        settings_toml = self.to_toml()

        try:
            await aiofiles.os.makedirs(output_path.parent, exist_ok=True)

            async with aiofiles.open(output_path, "w", encoding="utf-8") as f:
                await f.write(settings_toml)
        except OSError as e:
            raise SettingsSavingError from e

        LOGGER.info("Settings saved successfully")

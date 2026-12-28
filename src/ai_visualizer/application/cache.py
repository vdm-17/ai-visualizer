"""Cache."""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

from ai_visualizer.api.cache import (
    CacheClearingError as SummarizerCacheClearingError,
)
from ai_visualizer.api.cache import (
    VisualizerCache,
)
from ai_visualizer.application.definitions import APP_DIRS, EnvVariable
from ai_visualizer.internal.models.cache import (
    CacheUnitBase,
    CacheUnitsGroupBase,
)

from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("cache")


class CacheError(ApplicationError):
    """Cache error."""


class CacheLoadingError(CacheError):
    """Error: unable to load cache."""


class CacheClearingError(CacheError):
    """Error: unable to clear cache."""


def _get_source_dir() -> Path:
    """Returns path to the source directory."""

    return Path(os.getenv(EnvVariable.CACHE_DIR) or APP_DIRS.user_cache_path)


class Cache(CacheUnitsGroupBase):
    """Cache."""

    visualizer: VisualizerCache

    @classmethod
    async def load(
        cls,
        source_dir: Path | None = None,
    ) -> Cache:
        """Loads cache."""

        LOGGER.info("Loading cache")

        if not source_dir:
            source_dir = _get_source_dir()

        cache = Cache(
            visualizer=(await VisualizerCache.load(_get_source_dir())),
        )

        LOGGER.info("Cache loaded successfully")

        return cache

    @classmethod
    async def clear(
        cls,
        source_dir: Path | None = None,
    ) -> None:
        """Clears cache."""

        LOGGER.info("Clearing cache")

        if not source_dir:
            source_dir = _get_source_dir()

        try:
            await VisualizerCache.clear(source_dir)
        except SummarizerCacheClearingError as e:
            raise CacheClearingError from e

        LOGGER.info("Cache cleared successfully")

    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        return [self.visualizer]

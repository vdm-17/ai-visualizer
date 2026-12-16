"""Cache."""

from __future__ import annotations

import os
from pathlib import Path

from ai_visualizer.application.definitions import APP_DIRS, EnvVariable
from ai_visualizer.cache import GeneralCache

from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("cache")


def _get_source_dir() -> Path:
    """Returns path to the source directory."""

    return Path(os.getenv(EnvVariable.CACHE_DIR) or APP_DIRS.user_cache_path)


class Cache(GeneralCache):
    """Cache."""

    @classmethod
    async def load(
        cls,
        source_dir: Path | None = None,
    ) -> Cache:
        """Loads cache."""

        LOGGER.debug("Loading cache")

        if not source_dir:
            source_dir = _get_source_dir()

        general_cache = await super().load(source_dir)

        cache = Cache(visualizations=general_cache.visualizations)

        LOGGER.debug("Cache loaded successfully")

        return cache

    @classmethod
    async def clear(
        cls,
        source_dir: Path | None = None,
    ) -> None:
        """Clears cache."""

        LOGGER.debug("Clearing cache")

        if not source_dir:
            source_dir = _get_source_dir()

        await super().clear(source_dir)

        LOGGER.debug("Cache cleared successfully")

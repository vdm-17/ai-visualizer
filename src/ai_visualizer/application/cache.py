"""Cache."""

from __future__ import annotations

import os
from pathlib import Path

from ai_visualizer.cache import GeneralCache

from .definitions import APP_DIRS, EnvVariable


class Cache(GeneralCache):
    """Cache."""

    @classmethod
    def load(
        cls,
        source_dir: Path | None = None,
    ) -> GeneralCache:
        if not source_dir:
            source_dir = Path(
                os.getenv(EnvVariable.CACHE_DIR) or APP_DIRS.user_cache_path
            )

        return super().load(source_dir)

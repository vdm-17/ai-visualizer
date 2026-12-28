"""Cache."""

from __future__ import annotations

from collections.abc import Sequence
from hashlib import sha256
from pathlib import Path

import aiofiles
from pydantic import (
    Field,
    TypeAdapter,
    ValidationError,
)

from ai_visualizer.internal.models.cache import (
    CacheBaseUnitBase,
    CacheUnitBase,
    CacheUnitsGroupBase,
)
from ai_visualizer.settings import VisualizationSettings

from .errors import APIError
from .models.visualization import Visualization


class CacheError(APIError):
    """Cache error."""


class CacheLoadingError(CacheError):
    """Error: unable to load cache."""


class CacheClearingError(CacheError):
    """Error: unable to clear cache."""


class CacheSavingError(CacheError):
    """Error: unable to save cache."""


class CacheValueIdentificationError(CacheError):
    """Error: unable to identificate cached value."""


def _get_visualization_id(
    description: str,
    settings: VisualizationSettings,
) -> str:
    """Returns visualization identifier."""

    visualization_hash = sha256(description.encode())
    visualization_hash.update(
        TypeAdapter(VisualizationSettings).dump_json(settings)
    )

    return visualization_hash.hexdigest()


class VisualizationsCache(CacheBaseUnitBase):
    """Visualizations cache."""

    @classmethod
    def get_source_path(cls, source_dir: Path) -> Path:
        """Returns source path."""

        return source_dir / "visualizations.json"

    @classmethod
    async def load(
        cls,
        source_dir: Path | None = None,
    ) -> VisualizationsCache:
        """Loads cache."""

        if not source_dir:
            return VisualizationsCache()

        source_path = VisualizationsCache.get_source_path(source_dir)

        try:
            async with aiofiles.open(source_path, encoding="utf-8") as f:
                data = await f.read()
                cache = VisualizationsCache.model_validate_json(data)
        except (OSError, ValidationError):
            return VisualizationsCache(save_path=source_path)

        cache.save_path = source_path

        return cache

    def get_visualization(
        self,
        description: str,
        settings: VisualizationSettings,
    ) -> Visualization | None:
        """Returs cached visualization."""

        identifier = _get_visualization_id(description, settings)

        if identifier not in self.data:
            return

        visualization_json = self.data[identifier]

        try:
            return Visualization.model_validate_json(visualization_json)
        except ValidationError:
            return

    async def cache_visualization(
        self,
        visualization: Visualization,
        *,
        description: str,
        settings: VisualizationSettings,
    ) -> None:
        """Caches visualization."""

        identifier = _get_visualization_id(description, settings)

        self.data[identifier] = visualization.model_dump_json()
        await self.save()


class VisualizerCache(CacheUnitsGroupBase):
    """Visualizer cache."""

    visualizations: VisualizationsCache = Field(
        default_factory=VisualizationsCache
    )

    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        return [self.visualizations]

    @classmethod
    async def load(cls, source_dir: Path) -> VisualizerCache:
        """Loads cache."""

        return VisualizerCache(
            visualizations=(await VisualizationsCache.load(source_dir)),
        )

    @classmethod
    async def clear(cls, source_dir: Path) -> None:
        """Clears cache."""

        await VisualizationsCache.clear(source_dir)

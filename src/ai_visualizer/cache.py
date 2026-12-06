"""Cache."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Self

import aiofiles
import aiofiles.os
from pydantic import (
    BaseModel,
    Field,
    TypeAdapter,
    ValidationError,
)

from .errors import AIVisualizerError
from .models import Visualization
from .settings import VisualizationSettings


class CacheError(AIVisualizerError):
    """Cache error."""


class CacheLoadingError(CacheError):
    """Error: unable to load cache."""


class CacheClearingError(CacheError):
    """Error: unable to clear cache."""


class CacheSavingError(CacheError):
    """Error: unable to save cache."""


class CacheValueIdentificationError(CacheError):
    """Error: unable to identificate cached value."""


class CacheUnitBase[**LoadingParams = ..., **ClearingParams = ...](
    BaseModel, ABC
):
    """Cache base."""

    @classmethod
    @abstractmethod
    async def load(
        cls,
        *args: LoadingParams.args,
        **kwargs: LoadingParams.kwargs,
    ) -> Self:
        """Clears cache."""

        raise NotImplementedError

    @classmethod
    @abstractmethod
    async def clear(
        cls,
        *args: ClearingParams.args,
        **kwargs: ClearingParams.kwargs,
    ) -> None:
        """Clears cache."""

        raise NotImplementedError

    @abstractmethod
    async def save(self) -> None:
        """Saves cache."""

        raise NotImplementedError


class CacheBaseUnitBase(CacheUnitBase):
    """Cache base unit base."""

    data: dict[str, str] = Field(default_factory=lambda: {})
    save_path: Path | None = Field(default=None, exclude=True)

    @classmethod
    @abstractmethod
    def get_source_path(cls, source_dir: Path) -> Path:
        """Returns source path."""

        raise NotImplementedError

    @classmethod
    async def clear(cls, source_dir: Path) -> None:
        """Clears cache."""

        source_path = cls.get_source_path(source_dir)

        try:
            await aiofiles.os.remove(source_path)
        except OSError as e:
            raise CacheClearingError from e

    async def save(self) -> None:
        """Saves cache."""

        if not self.save_path:
            return

        try:
            async with aiofiles.open(
                self.save_path, "w", encoding="utf-8"
            ) as f:
                await f.write(self.model_dump_json())
        except OSError as e:
            raise CacheSavingError from e


class CacheUnitsGroupBase[**LoadingParams = ...](
    CacheUnitBase[LoadingParams],
    ABC,
):
    """Cache units group base."""

    @abstractmethod
    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        raise NotImplementedError

    async def save(self) -> None:
        """Saves cache."""

        for top_unit in self.get_top_units():
            await top_unit.save()


@lru_cache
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


class GeneralCache(CacheUnitsGroupBase):
    """General cache."""

    visualizations: VisualizationsCache = Field(
        default_factory=VisualizationsCache
    )

    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        return [self.visualizations]

    @classmethod
    async def load(cls, source_dir: Path) -> GeneralCache:
        """Loads cache."""

        return GeneralCache(
            visualizations=(await VisualizationsCache.load(source_dir)),
        )

    @classmethod
    async def clear(cls, source_dir: Path) -> None:
        """Clears cache."""

        await VisualizationsCache.clear(source_dir)

"""Cache."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Self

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


class CacheUnitBase[**LoadingParams = ...](BaseModel, ABC):
    """Cache base."""

    @abstractmethod
    def save(self) -> None:
        """Saves cache."""

        raise NotImplementedError

    @abstractmethod
    def clear(self) -> None:
        """Clears cache."""

        raise NotImplementedError

    @classmethod
    @abstractmethod
    def load(
        cls,
        source_path: Path | None,
        *args: LoadingParams.args,
        **kwargs: LoadingParams.kwargs,
    ) -> Self:
        """Clears cache."""

        raise NotImplementedError


class CacheBaseUnitBase(CacheUnitBase):
    """Cache base unit base."""

    data: dict[str, str] = Field(default_factory=lambda: {})
    output_path: Path | None = Field(default=None, exclude=True)

    def save(self) -> None:
        """Saves cache."""

        if not self.output_path:
            return

        try:
            with open(self.output_path, "w", encoding="utf-8") as f:
                f.write(self.model_dump_json())
        except OSError as e:
            raise CacheLoadingError from e

    def clear(self) -> None:
        """Clears cache."""

        if not self.output_path:
            return

        try:
            os.remove(self.output_path)
        except OSError as e:
            raise CacheLoadingError from e


class CacheUnitsGroupBase[**LoadingParams = ...](
    CacheUnitBase[LoadingParams],
    ABC,
):
    """Cache units group base."""

    @abstractmethod
    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        raise NotImplementedError

    def save(self) -> None:
        """Saves cache."""

        for top_unit in self.get_top_units():
            top_unit.save()

    def clear(self) -> None:
        """Clears cache."""

        for top_unit in self.get_top_units():
            top_unit.clear()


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

    def cache_visualization(
        self,
        visualization: Visualization,
        *,
        description: str,
        settings: VisualizationSettings,
    ) -> None:
        """Caches visualization."""

        identifier = _get_visualization_id(description, settings)

        self.data[identifier] = visualization.model_dump_json()
        self.save()

    @classmethod
    def load(
        cls,
        source_path: Path | None = None,
    ) -> VisualizationsCache:
        """Loads cache."""

        if not source_path:
            return VisualizationsCache(output_path=source_path)

        try:
            with open(source_path, encoding="utf-8") as f:
                cache = VisualizationsCache.model_validate_json(f.read())
        except OSError:
            return VisualizationsCache(output_path=source_path)

        cache.output_path = source_path

        return cache


class GeneralCache(CacheUnitsGroupBase):
    """General cache."""

    visualizations: VisualizationsCache = Field(
        default_factory=VisualizationsCache
    )

    def get_top_units(self) -> Sequence[CacheUnitBase]:
        """Returns top units."""

        return [self.visualizations]

    @classmethod
    def load(cls, source_dir: Path) -> GeneralCache:
        """Loads cache."""

        visualizations_path = source_dir / "visualizations.json"

        return GeneralCache(
            visualizations=VisualizationsCache.load(visualizations_path),
        )

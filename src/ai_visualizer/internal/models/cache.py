"""Cache models."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path
from typing import Self

import aiofiles
import aiofiles.os
from pydantic import (
    BaseModel,
    Field,
)

from .errors import ModelsError


class CacheModelsError(ModelsError):
    """Cache error."""


class CacheLoadingError(CacheModelsError):
    """Error: unable to load cache."""


class CacheClearingError(CacheModelsError):
    """Error: unable to clear cache."""


class CacheSavingError(CacheModelsError):
    """Error: unable to save cache."""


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

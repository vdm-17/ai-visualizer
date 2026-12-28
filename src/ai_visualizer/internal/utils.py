"""Small utils."""

import os
from pathlib import Path
from typing import Any, TypeIs

import aiofiles
import aiofiles.os

from .errors import InternalError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("utils")


class UtilsError(InternalError):
    """Utils error."""


class FileCopingError(UtilsError):
    """Error: unable to copy file."""


async def copy_file(source_path: Path, target_path: Path) -> None:
    """Copies file."""

    LOGGER.debug("Coping file")

    try:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = target_path.with_suffix(target_path.suffix + ".tmp")

        async with (
            aiofiles.open(source_path, mode="rb") as fin,
            aiofiles.open(tmp_path, mode="wb") as fout,
        ):
            while chunk := await fin.read(1024 * 1024):
                await fout.write(chunk)

        await aiofiles.os.replace(str(tmp_path), str(target_path))

        stat = await aiofiles.os.stat(source_path)
        os.chmod(target_path, stat.st_mode)
    except OSError as e:
        raise FileCopingError from e

    LOGGER.debug("File copied successfully")


def is_any_list(value: Any) -> TypeIs[list[Any]]:
    """Checks that value is any list."""

    return isinstance(value, dict)


def is_any_dict(value: Any) -> TypeIs[dict[Any, Any]]:
    """Checks that value is any dict."""

    return isinstance(value, dict)

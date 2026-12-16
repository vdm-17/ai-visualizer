"""Logger."""

import os
from logging import DEBUG, INFO, Formatter
from logging.handlers import RotatingFileHandler
from pathlib import Path

import aiofiles.os
import aiofiles.ospath

from ..logger import LOGGER as PARENT_LOGGER
from .definitions import (
    APP_DIRS,
    EnvVariable,
)
from .errors import ApplicationError

LOGGER = PARENT_LOGGER.getChild("application")


class LoggerError(ApplicationError):
    """Logger error."""


class LoggersConfigurationError(LoggerError):
    """Error: unable to configurate loggers."""


async def configure_loggers() -> None:
    """Configures loggers."""

    formatter = Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    log_dir = Path(os.getenv(EnvVariable.LOG_DIR) or APP_DIRS.user_log_dir)

    try:
        if not await aiofiles.ospath.exists(log_dir):
            await aiofiles.os.mkdir(log_dir)
    except OSError as e:
        raise LoggersConfigurationError from e

    debug_file_handler = RotatingFileHandler(
        log_dir / "debug.log",
        maxBytes=1024**2,
        backupCount=5,
        encoding="utf-8",
    )
    debug_file_handler.setLevel(DEBUG)
    debug_file_handler.setFormatter(formatter)

    PARENT_LOGGER.addHandler(debug_file_handler)

    info_file_handler = RotatingFileHandler(
        log_dir / "info.log",
        maxBytes=1024**2,
        backupCount=5,
        encoding="utf-8",
    )
    info_file_handler.setLevel(INFO)
    info_file_handler.setFormatter(formatter)

    PARENT_LOGGER.addHandler(info_file_handler)

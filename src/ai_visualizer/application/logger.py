"""Logger."""

import os
from logging import DEBUG, Formatter, getLogger
from logging.handlers import RotatingFileHandler
from pathlib import Path

from ai_visualizer.logger import LOGGER as ROOT_LOGGER

from .definitions import (
    APP_DIRS,
    EnvVariable,
)

LOGGER = getLogger(__name__)


def configure_root_logger() -> None:
    """Configures root logger."""

    formatter = Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    log_dir = Path(os.getenv(EnvVariable.LOG_DIR) or APP_DIRS.user_log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "app.log"

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=1024**2,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(DEBUG)
    file_handler.setFormatter(formatter)

    ROOT_LOGGER.addHandler(file_handler)

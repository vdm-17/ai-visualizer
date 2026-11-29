"""Definitions."""

from enum import StrEnum
from gettext import gettext as _

from platformdirs import PlatformDirs


class EnvVariable(StrEnum):
    """Environment variable."""

    LLM_API_KEY = "LLM_API_KEY"
    LLM_API_KEY_FILE = "LLM_API_KEY_FILE"
    LOG_DIR = "LOG_DIR"
    CONFIG_FILE = "CONFIG_FILE"
    OUTPUT_THEME_DIR = "THEME_DIR"
    LOCALE_DIR = "LOCALE_DIR"
    OUTPUT_DIR = "OUTPUT_DIR"
    CACHE_DIR = "CACHE_DIR"
    TESSDATA_DIR = "TESSDATA_DIR"


DEFAULT_LOCALE = "en"

APP_NAME = "ai-visualizer"
APP_DESCRIPTION = _(
    "The utility for visualizing an information by a text "
    "description using AI."
)
APP_DIRS = PlatformDirs(
    appname=APP_NAME,
    appauthor=False,
    opinion=True,
    ensure_exists=True,
)

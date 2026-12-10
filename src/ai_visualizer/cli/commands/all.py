"""All commands."""

from cyclopts import App

from .auth import APP as AUTH_COMMAND
from .cache import APP as CACHE_COMMAND
from .config import APP as CONFIG_COMMAND
from .help import APP as HELP_COMMAND
from .interface import APP as INTERFACE_COMMAND
from .themes import APP as THEMES_COMMAND
from .version import APP as VERSION_COMMAND
from .visualize.command import APP as VISUALIZE_COMMAND

COMMANDS: tuple[App, ...] = (
    VISUALIZE_COMMAND,
    AUTH_COMMAND,
    CONFIG_COMMAND,
    THEMES_COMMAND,
    INTERFACE_COMMAND,
    CACHE_COMMAND,
    HELP_COMMAND,
    VERSION_COMMAND,
)

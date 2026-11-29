"""All commands."""

from typer import Typer

from .auth import app as auth_app
from .cache import app as cache_app
from .config import app as config_app
from .interface import app as interface_app
from .themes import app as themes_app
from .visualize import app as visualize_app

COMMANDS: tuple[Typer, ...] = (
    visualize_app,
    auth_app,
    config_app,
    themes_app,
    interface_app,
    cache_app,
)

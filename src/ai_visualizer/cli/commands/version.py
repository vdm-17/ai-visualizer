"""Version command."""

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    VERSION_COMMAND_DESCRIPTION,
)

APP = App(
    name=["--version", "-v"],
    help=VERSION_COMMAND_DESCRIPTION,
    group=DEFAULT_PARAMS_GROUP,
)


@APP.default
def version() -> None:
    """Version command."""

    APP.version_print()

"""Help command."""

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name=["--help", "-h"],
    help=HELP_COMMAND_DESCRIPTION,
    group=DEFAULT_PARAMS_GROUP,
)


@APP.default
def help() -> None:
    """Help command."""

    APP.help_print()

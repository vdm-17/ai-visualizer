"""Help command."""

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

APP = App(
    name=["--help", "-h"],
    help=HELP_DESCRIPTION,
    group=DEFAULT_PARAMS_GROUP,
    help_formatter=HELP_FORMATTER,
)


@APP.default
def help() -> None:
    """Help command."""

    APP.help_print()

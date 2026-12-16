"""Version command."""

from gettext import gettext as _

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
)

APP = App(
    name=["--version", "-v"],
    help=_("Shows version"),
    group=DEFAULT_PARAMS_GROUP,
)


@APP.default
def version() -> None:
    """Version command."""

    APP.version_print()

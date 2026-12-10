"""Main."""

import asyncio

from cyclopts import App

from ai_visualizer.application.definitions import (
    APP_NAME,
    get_app_description,
)
from ai_visualizer.application.i18n import configure_locale
from ai_visualizer.application.logger import configure_root_logger
from ai_visualizer.internal.interaction import CONSOLE, ERROR_CONSOLE

from .definitions import (
    DEFAULT_ARGS_GROUP,
    DEFAULT_COMMANDS_GROUP,
    DEFAULT_PARAMS_GROUP,
)
from .formatters import HELP_FORMATTER, error_formatter


async def _configure_env() -> None:
    """Configures environment."""

    configure_root_logger()
    await configure_locale()


def main() -> None:
    """Main."""

    asyncio.run(_configure_env())

    from ai_visualizer.cli.commands.all import COMMANDS

    app = App(
        name=APP_NAME,
        help=get_app_description(),
        help_formatter=HELP_FORMATTER,
        error_formatter=error_formatter,
        help_on_error=True,
        exit_on_error=True,
        group_commands=DEFAULT_COMMANDS_GROUP,
        group_arguments=DEFAULT_ARGS_GROUP,
        group_parameters=DEFAULT_PARAMS_GROUP,
        version_flags=None,
        help_flags=None,
        console=CONSOLE,
        error_console=ERROR_CONSOLE,
    )

    for command in COMMANDS:
        app.command(command)

    app()


if __name__ == "__main__":
    main()

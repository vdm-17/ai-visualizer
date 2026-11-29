"""Main."""

from typer import Typer

from ai_visualizer.application.definitions import APP_DESCRIPTION, APP_NAME
from ai_visualizer.application.i18n import configure_global_locale
from ai_visualizer.application.logger import configure_root_logger
from ai_visualizer.cli.commands.all import COMMANDS


def main() -> None:
    """Main."""

    configure_root_logger()
    configure_global_locale()

    app = Typer(
        name=APP_NAME,
        help=APP_DESCRIPTION,
        no_args_is_help=True,
    )

    for command in COMMANDS:
        app.add_typer(command)

    app(prog_name=APP_NAME)


if __name__ == "__main__":
    main()

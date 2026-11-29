"""Config command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

import typer

from ai_visualizer.application.definitions import APP_NAME

app = typer.Typer(
    name="config",
    help=_("Configurates the application."),
    no_args_is_help=True,
)


@app.command(help=_("Generates default config file."))
def generate(
    *,
    output_dir: Annotated[
        Path | None, typer.Argument(help=_("Path to an output directory"))
    ] = None,
    output_tag: Annotated[
        str, typer.Argument(help="Output file tag")
    ] = APP_NAME,
) -> None:
    """Generate command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    output_dir = output_dir or Path()
    output_path = output_dir / f"{output_tag}.toml"

    try:
        Config.generate_default(output_path)
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        (
            _("The application config successfully saved at")
            + f" {output_path.resolve()}"
        ),
        MessageType.SUCCESS,
    )


@app.command(help=_("Loads and setups user config."))
def load(
    filename: Annotated[
        Path, typer.Argument(help=_("Path to a config file."))
    ],
) -> None:
    """Load command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = Config.load(filename)
        config.dump()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("User config loaded successfully"), MessageType.SUCCESS
    )

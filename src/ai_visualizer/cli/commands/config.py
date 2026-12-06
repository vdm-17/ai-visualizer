"""Config command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.application.definitions import APP_NAME
from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name="config",
    help=_("Manages configuaration"),
    help_flags=None,
)


@APP.command(
    name=["--help", "-h"],
    group=DEFAULT_PARAMS_GROUP,
    help=HELP_COMMAND_DESCRIPTION,
)
def help() -> None:
    """Help command."""

    APP.help_print()


@APP.command(help=_("Generates file with default configuration"))
async def generate(
    *,
    output_dir: Annotated[
        Path | None, Parameter(help=_("Path to an output directory"))
    ] = None,
    output_tag: Annotated[
        str, Parameter(help=_("Output file tag"))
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
        await Config.generate_default(output_path)
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        (
            _("Configuration successfully saved at")
            + f" {output_path.resolve()}"
        ),
        MessageType.SUCCESS,
    )


@APP.command(help=_("Loads and setups custom configuration"))
async def load(
    source_path: Annotated[Path, Parameter(help=_("Path to a config file"))],
) -> None:
    """Load command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = await Config.load(source_path)
        await config.save()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Configuration loaded successfully"), MessageType.SUCCESS
    )

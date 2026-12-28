"""Config command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.application.definitions import APP_NAME
from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("config")

APP = App(
    name="config",
    help=_("Manages configuration"),
    help_formatter=HELP_FORMATTER,
    help_flags=None,
)


@APP.command(
    name=["--help", "-h"],
    group=DEFAULT_PARAMS_GROUP,
    help=HELP_DESCRIPTION,
)
def help() -> None:
    """Help command."""

    LOGGER.info('Running "help" command')

    APP.help_print()

    LOGGER.info('"help" command completed successfully')


@APP.command(help=_("Generates file with default configuration"))
async def generate(
    output_dir: Annotated[
        Path | None, Parameter(help=_("Path to an output directory"))
    ] = None,
    output_tag: Annotated[
        str, Parameter(help=_("Output file tag"))
    ] = APP_NAME,
) -> None:
    """Generate command."""

    LOGGER.info('Running "generate" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.configs import Configs
    from ai_visualizer.application.configs.errors import ConfigError
    from ai_visualizer.internal.interaction import (
        CLIManager,
    )

    output_dir = output_dir or Path()
    output_path = output_dir / f"{output_tag}.toml"

    try:
        await Configs.generate_default(output_path)
    except ConfigError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        (
            _("Configuration successfully saved at")
            + f" {output_path.resolve()}"
        ),
        MessageType.SUCCESS,
    )

    LOGGER.info('"generate" command completed succesfully')


@APP.command(help=_("Loads custom configuration"))
async def load(
    **source_paths: Annotated[
        Path, Parameter(help=_("Path to a configuration file"))
    ],
) -> None:
    """Load command."""

    LOGGER.info('Running "load" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.configs import Configs
    from ai_visualizer.application.configs.errors import ConfigError
    from ai_visualizer.internal.interaction import CLIManager

    try:
        configs = await Configs.load(**source_paths)
        await configs.save()
    except ConfigError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Configuration loaded successfully"), MessageType.SUCCESS
    )

    LOGGER.info('"load" command completed succesfully')

"""Auth command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("auth")

APP = App(
    name="auth",
    help=_("Manages credentials"),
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


@APP.command(help=_("Setups credentials"))
async def login(
    credentials_path: Annotated[
        Path | None,
        Parameter(
            short_alias=True,
            help=_("Path to a file with credentials"),
        ),
    ] = None,
    interactive: Annotated[
        bool,
        Parameter(
            help=_("Interactive mode"),
        ),
    ] = True,
) -> None:
    """Login command."""

    LOGGER.info('Running "login" command')

    from interaction_models.settings import MessageType
    from pydantic import SecretStr

    from ai_visualizer.application.configs import Configs
    from ai_visualizer.application.configs.errors import ConfigError
    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import CLIManager

    try:
        credentials = await Credentials.load(credentials_path)
        configs = await Configs.load()

        visualizer_config_name = await CLIManager.select(
            [(name, name) for name in configs.visualizer_sources],
            message=_("Select visualizer configuration name"),
        )
        visualizer_config = await configs.load_visualizer_config(
            visualizer_config_name
        )

        if interactive:
            llm_api_keys: dict[str, SecretStr] = (
                credentials.visualizer.llm_api_keys
                if credentials.visualizer
                else {}
            )

            for api_key_name in visualizer_config.agents.api_key_names:
                llm_api_keys[api_key_name] = await CLIManager.input(
                    _("Enter") + f" {api_key_name} " + _("API key"),
                    validator=SecretStr,
                    default=llm_api_keys.get(api_key_name),
                    is_password=True,
                )

            credentials.visualizer = credentials.visualizer
        elif credentials_path is None:
            await CLIManager.print(
                _(
                    "Interactive mode is disabled. "
                    "Credentials path must be specified."
                ),
                MessageType.EXCEPTION,
            )
            raise SystemExit(1)

        await credentials.save()
    except (ConfigError, CredentialsError) as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Login successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"login" command completed successfully')


@APP.command(help=_("Clears credentials"))
async def logout() -> None:
    """Logout command."""

    LOGGER.info('Running "logout" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.configs.errors import ConfigError
    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import CLIManager

    try:
        await Credentials().clear()
    except (ConfigError, CredentialsError) as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Logout successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"logout" command completed successfully')

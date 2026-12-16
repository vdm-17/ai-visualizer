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
from ai_visualizer.config import LLMProviderName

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
    llm_api_provider: Annotated[
        LLMProviderName | None,
        Parameter(
            short_alias=True,
            help=_("LLM API provider"),
        ),
    ] = None,
    llm_api_base_url: Annotated[
        str | None,
        Parameter(
            short_alias=True,
            help=_("Path to a file with credentials"),
        ),
    ] = None,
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

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import CLIManager

    try:
        config = await Config.load()

        if interactive:
            llm_api_provider = await CLIManager.select(
                [(provider, provider) for provider in LLMProviderName],
                default=(llm_api_provider or config.llm_api.provider),
                message=_("Select LLM API provider"),
            )
        elif llm_api_provider is None:
            await CLIManager.print(
                _(
                    "Interactive mode is disabled. "
                    "LLM API provider must be specified."
                ),
                MessageType.EXCEPTION,
            )
            raise SystemExit(1)
        else:
            config.llm_api.provider = llm_api_provider

        if interactive:
            llm_api_base_url = await CLIManager.input(
                _("Input LLM API base URL"),
                default=(llm_api_base_url or config.llm_api.base_url),
            )
        elif llm_api_base_url is None:
            await CLIManager.print(
                _(
                    "Interactive mode is disabled. "
                    "LLM API provider must be specified."
                ),
                MessageType.EXCEPTION,
            )
            raise SystemExit(1)
        else:
            config.llm_api.base_url = llm_api_base_url

        if interactive:
            llm_api_key = await CLIManager.input(
                _("Enter LLM API key"),
                validator=SecretStr,
                is_password=True,
            )
            credentials = Credentials(llm_api_key=llm_api_key)
        elif credentials_path is None:
            await CLIManager.print(
                _(
                    "Interactive mode is disabled. "
                    "Credentials path must be specified."
                ),
                MessageType.EXCEPTION,
            )
            raise SystemExit(1)
        else:
            credentials = await Credentials.load(credentials_path)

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

    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import CLIManager

    try:
        await Credentials.clear()
    except CredentialsError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Logout successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"logout" command completed successfully')

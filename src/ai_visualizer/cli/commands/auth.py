"""Auth command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

APP = App(
    name="auth",
    help=_("Manages credentials"),
    help_formatter=HELP_FORMATTER,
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


@APP.command(help=_("Setups credentials"))
async def login(
    source_path: Annotated[
        Path | None,
        Parameter(
            help=_("Path to a source file"),
        ),
    ] = None,
) -> None:
    """Login command."""

    from pydantic import SecretStr

    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import (
        CLIManager,
        MessageType,
    )

    try:
        if source_path:
            credentials = await Credentials.load(source_path)
        else:
            await CLIManager.print()
            llm_api_key = SecretStr(
                await CLIManager.input(
                    _("Your LLM API key"),
                    is_password=True,
                )
            )
            credentials = Credentials(llm_api_key=llm_api_key)

        await credentials.save()
    except CredentialsError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Login successfully"),
        MessageType.SUCCESS,
    )


@APP.command(help=_("Clears credentials"))
async def logout() -> None:
    """Logout command."""

    from ai_visualizer.application.credentials import (
        Credentials,
        CredentialsError,
    )
    from ai_visualizer.internal.interaction import (
        CLIManager,
        MessageType,
    )

    try:
        await Credentials.clear()
    except CredentialsError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Logout successfully"),
        MessageType.SUCCESS,
    )

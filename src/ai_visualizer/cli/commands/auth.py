"""Auth command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name="auth",
    help=_("Manages credentials"),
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
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        if source_path:
            credentials = await Credentials.load(source_path)
        else:
            InteractionManager.print()
            llm_api_key = SecretStr(
                InteractionManager.input(
                    _("Your LLM API key"),
                    password=True,
                )
            )
            credentials = Credentials(llm_api_key=llm_api_key)

        await credentials.save()
    except CredentialsError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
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
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        await Credentials.clear()
    except CredentialsError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Logout successfully"),
        MessageType.SUCCESS,
    )

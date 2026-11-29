"""Auth command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="auth",
    help=_("Authenticates to the LLM API."),
    no_args_is_help=True,
)


@app.command(help=_("Login to the application."))
def login(
    filename: Annotated[
        Path | None,
        typer.Argument(
            help="Path to a file with LLM API key",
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
        if filename:
            credentials = Credentials.load(filename)
        else:
            InteractionManager.print()
            llm_api_key = SecretStr(
                InteractionManager.input(
                    _("Your LLM API key"),
                    password=True,
                )
            )
            credentials = Credentials(llm_api_key=llm_api_key)

        credentials.save()
    except CredentialsError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("The authentication login successfully."),
        MessageType.SUCCESS,
    )


@app.command(help=_("Logout from the application."))
def logout() -> None:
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
        Credentials.clear()
    except CredentialsError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("The authentication logout successfully."),
        MessageType.SUCCESS,
    )

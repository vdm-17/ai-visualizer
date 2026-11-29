"""Interface command."""

from gettext import gettext as _
from typing import Annotated

import typer

from ai_visualizer.application.i18n import get_available_langs, get_translator

app = typer.Typer(
    name="interface",
    help=_("Manages application interface."),
    no_args_is_help=True,
)


def validate_lang(value: str | None) -> str | None:
    """Validates lang."""

    available_langs: list[str] = get_available_langs()

    if value is None or value in available_langs:
        return value

    raise typer.BadParameter("Available langs: " + ", ".join(available_langs))


@app.command(help=_("Select application interface language."))
def lang(
    lang: Annotated[
        str | None,
        typer.Argument(
            callback=validate_lang,
            help=_("One of the available langs."),
        ),
    ] = None,
) -> None:
    """Lang command."""

    from langcodes import Language

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    global _

    try:
        config = Config.load()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    if not lang:
        available_langs: list[str] = get_available_langs()

        InteractionManager.print()
        InteractionManager.print(
            _("Available langs") + ":", MessageType.TITLE_LEVEL_2
        )

        InteractionManager.print()
        InteractionManager.print(
            "\n".join(
                f"{i + 1}. {Language(lang).language_name()}"
                for i, lang in enumerate(available_langs)
            )
        )

        if config.interface.lang in available_langs:
            default_lang_id = available_langs.index(config.interface.lang) + 1
        else:
            default_lang_id = 1

        InteractionManager.print()
        selected_lang_id = int(
            InteractionManager.input(
                _("Select interface language"),
                choices=[str(i) for i in range(1, len(available_langs) + 1)],
                default=str(default_lang_id),
            )
        )
        lang = available_langs[selected_lang_id - 1]

    config.interface.lang = lang

    try:
        config.dump()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    _ = get_translator()

    InteractionManager.print()
    InteractionManager.print(
        _("The interface lang changed successfully."),
        MessageType.SUCCESS,
    )

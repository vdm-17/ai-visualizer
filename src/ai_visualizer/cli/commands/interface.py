"""Interface command."""

from gettext import gettext as _
from typing import Annotated, Any

from cyclopts import App, Parameter

from ai_visualizer.application.i18n import get_available_langs, get_translator
from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name="interface",
    help=_("Manages interface"),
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


@APP.command(
    name="install-completion",
    group=DEFAULT_PARAMS_GROUP,
    help=_("Installs completion"),
)
def install_completion() -> None:
    """Install completion command."""

    from ai_visualizer.cli.interaction import InteractionManager, MessageType

    APP.install_completion()

    InteractionManager.print()
    InteractionManager.print(
        _("Completion installed successfully"),
        MessageType.SUCCESS,
    )


@APP.command(
    name="show-completion",
    group=DEFAULT_PARAMS_GROUP,
    help=_("Shows completion"),
)
def show_completion() -> None:
    """Show completion command."""

    from ai_visualizer.cli.interaction import (
        InteractionManager,
    )

    completion = APP.generate_completion()
    InteractionManager.print(completion)


def _validate_lang(type_: Any, value: Any) -> str | None:
    """Validates lang."""

    available_langs: list[str] = get_available_langs()

    if value is None or value in available_langs:
        return value

    raise ValueError("Available langs: " + ", ".join(available_langs))


@APP.command(help=_("Changes interface language"))
async def change_lang(
    lang: Annotated[
        str | None,
        Parameter(
            validator=_validate_lang,
            help=_("One of the available langs"),
        ),
    ] = None,
) -> None:
    """Change lang command."""

    from langcodes import Language

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    global _

    try:
        config = await Config.load()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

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
        await config.save()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    _ = await get_translator()

    InteractionManager.print()
    InteractionManager.print(
        _("Interface language changed successfully"),
        MessageType.SUCCESS,
    )

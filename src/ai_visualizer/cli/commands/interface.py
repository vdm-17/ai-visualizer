"""Interface command."""

from gettext import gettext as _
from typing import Annotated, Any

from cyclopts import App, Parameter

from ai_visualizer.application.i18n import (
    load_available_langs,
    load_translator,
)
from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("version")

APP = App(
    name="interface",
    help=_("Manages interface"),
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

    LOGGER.info('Running "help"')

    APP.help_print()

    LOGGER.info('Command "help" completed successfully')


@APP.command(
    name="install-completion",
    group=DEFAULT_PARAMS_GROUP,
    help=_("Installs completion"),
)
async def install_completion() -> None:
    """Install completion command."""

    LOGGER.info('Running "install-completion" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.internal.interaction import CLIManager

    APP.install_completion()

    await CLIManager.print(
        _("Completion installed successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"install-completion" command completed successfully')


@APP.command(
    name="show-completion",
    group=DEFAULT_PARAMS_GROUP,
    help=_("Shows completion"),
)
async def show_completion() -> None:
    """Show completion command."""

    LOGGER.info('Running "show-completion" command')

    from ai_visualizer.internal.interaction import CLIManager

    completion = APP.generate_completion()
    await CLIManager.print(completion)

    LOGGER.info('"show-completion" command completed successfully')


def _validate_lang(type_: Any, value: Any) -> str | None:
    """Validates lang."""

    from langcodes import tag_is_valid

    if value is None or tag_is_valid(value):
        return value

    raise ValueError("Invalid language")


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

    LOGGER.info('Running "change-lang" command')

    from interaction_models.settings import MessageType
    from langcodes import Language

    from ai_visualizer.application.settings import Settings, SettingsError
    from ai_visualizer.internal.interaction import CLIManager

    global _

    try:
        config = await Settings.load()
    except SettingsError as e:
        await CLIManager.print()
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    if not lang:
        available_langs: list[str] = await load_available_langs()
        lang = await CLIManager.select(
            [
                (lang, Language.get(lang).language_name())
                for lang in available_langs
            ],
            message=_("Select interface language"),
        )

    config.interface.lang = lang

    try:
        await config.save()
    except SettingsError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    _ = await load_translator()

    await CLIManager.print(
        _("Interface lang changed successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"change-lang" command completed successfully')

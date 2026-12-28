"""Cache command."""

from gettext import gettext as _

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER

from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("cache")

APP = App(
    name="cache",
    help=_("Manages cache"),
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


@APP.command(help=_("Enables cache"))
async def enable() -> None:
    """Enable command."""

    LOGGER.info('Running "enable" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.settings import Settings, SettingsError
    from ai_visualizer.internal.interaction import CLIManager

    try:
        settings = await Settings.load()
        settings.cache.enable = True

        await settings.save()
    except SettingsError as e:
        await CLIManager.print()
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print()
    await CLIManager.print(
        _("Cache enabled successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"enable" command completed successfully')


@APP.command(help=_("Disables cache"))
async def disable() -> None:
    """Disable command."""

    LOGGER.info('Running "disable" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.settings import Settings, SettingsError
    from ai_visualizer.internal.interaction import CLIManager

    try:
        settings = await Settings.load()
        settings.cache.enable = False

        await settings.save()
    except SettingsError as e:
        await CLIManager.print()
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print()
    await CLIManager.print(
        _("Cache disabled successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"disable" command completed successfully')


@APP.command(help=_("Clears cache"))
async def clear() -> None:
    """Clear command."""

    LOGGER.info('Running "clear" command')

    from interaction_models.settings import MessageType

    from ai_visualizer.application.cache import Cache, CacheClearingError
    from ai_visualizer.internal.interaction import CLIManager

    try:
        await Cache.clear()
    except CacheClearingError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

    await CLIManager.print(
        _("Cache cleared successfully"),
        MessageType.SUCCESS,
    )

    LOGGER.info('"clear" command completed successfully')

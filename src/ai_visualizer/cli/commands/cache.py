"""Cache command."""

from gettext import gettext as _

from cyclopts import App

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name="cache",
    help=_("Manages cache"),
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


@APP.command(help=_("Enables cache"))
async def enable() -> None:
    """Enable command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = await Config.load()
        config.disable_cache = False

        await config.save()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Cache enabled successfully"),
        MessageType.SUCCESS,
    )


@APP.command(help=_("Disables cache"))
async def disable() -> None:
    """Disable command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = await Config.load()
        config.disable_cache = True

        await config.save()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Cache disabled successfully"),
        MessageType.SUCCESS,
    )


@APP.command(help=_("Clears cache"))
async def clear() -> None:
    """Clear command."""

    from ai_visualizer.application.cache import Cache
    from ai_visualizer.cache import CacheError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        await Cache.clear()
    except CacheError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Cache cleared successfully"),
        MessageType.SUCCESS,
    )

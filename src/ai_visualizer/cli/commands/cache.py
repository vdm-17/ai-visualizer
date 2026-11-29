"""Cache command."""

from gettext import gettext as _

import typer

app = typer.Typer(
    name="cache",
    help=_("Manages application cache."),
    no_args_is_help=True,
)


@app.command(help=_("Enable application cache."))
def enable() -> None:
    """Enable command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = Config.load()
        config.disable_cache = False

        config.dump()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("The application cache enabled successfully."),
        MessageType.SUCCESS,
    )


@app.command(help=_("Disable application cache."))
def disable() -> None:
    """Disable command."""

    from ai_visualizer.application.config import Config, ConfigError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        config = Config.load()
        config.disable_cache = True

        config.dump()
    except ConfigError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("The application cache disabled successfully."),
        MessageType.SUCCESS,
    )


@app.command(help=_("Clears application cache."))
def clear() -> None:
    """Clear command."""

    from ai_visualizer.application.cache import Cache
    from ai_visualizer.cache import CacheError
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        Cache().clear()
    except CacheError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("The application cache cleared successfully."),
        MessageType.SUCCESS,
    )

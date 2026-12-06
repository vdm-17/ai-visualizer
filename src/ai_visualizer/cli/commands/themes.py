"""Themes command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)

APP = App(
    name="themes",
    help=_("Manages output themes"),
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


@APP.command(help=_("Generates default output themes"))
async def generate(
    *,
    output_dir: Annotated[
        Path | None, Parameter(help=_("Path to an output directory"))
    ] = None,
) -> None:
    """Generate command."""

    from ai_visualizer.application.output_themes import (
        OutputThemes,
        OutputThemesError,
    )
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    output_dir = output_dir or Path()

    try:
        output_themes = await OutputThemes.load()
        await output_themes.save(output_dir, save_builtin=True)
    except OutputThemesError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        (_("Themes successfully saved at") + f" {output_dir.resolve()}"),
        MessageType.SUCCESS,
    )


@APP.command(help=_("Loads custom output themes"))
async def load(
    *source_paths: Annotated[
        Path, Parameter(help=_("Paths to the theme source files"))
    ],
) -> None:
    """Load command."""

    from ai_visualizer.application.output_themes import (
        OutputThemes,
        OutputThemesError,
    )
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )

    try:
        output_themes = await OutputThemes.load(*source_paths)
        await output_themes.save()
    except OutputThemesError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise SystemExit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Themes loaded successfully"), MessageType.SUCCESS
    )

"""Themes command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

import typer

app = typer.Typer(
    name="themes",
    help=_("Manages output themes"),
    no_args_is_help=True,
)


@app.command(help=_("Generates default output themes"))
def generate(
    *,
    output_dir: Annotated[
        Path | None, typer.Argument(help=_("Path to an output directory"))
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
        output_themes = OutputThemes.load()
        output_themes.save(output_dir, save_builtin=True)
    except OutputThemesError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        (
            _("Output themes successfully saved at")
            + f" {output_dir.resolve()}"
        ),
        MessageType.SUCCESS,
    )


@app.command(help=_("Loads user themes"))
def load(
    source_paths: Annotated[
        list[Path], typer.Argument(help=_("Paths to the output themes"))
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
        output_themes = OutputThemes.load(source_paths)
        output_themes.dump()
    except OutputThemesError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise typer.Exit(1)

    InteractionManager.print()
    InteractionManager.print(
        _("Output themes loaded successfully"), MessageType.SUCCESS
    )

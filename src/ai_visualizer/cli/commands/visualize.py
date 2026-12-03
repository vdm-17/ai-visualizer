"""Visualize command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from langcodes import tag_is_valid
from typer import Argument, BadParameter, Exit, Option, Typer

from ai_visualizer.settings import (
    OutputFormat,
    VisualizationQuality,
)

app = Typer(
    name="visualize",
    help=_("Visualizes information by text description."),
)


def _validate_lang(value: str | None) -> str | None:
    """Validates lang."""

    if isinstance(value, str) and not tag_is_valid(value):
        raise BadParameter("Invalid lang")

    return value


def _validate_output_theme(value: str | None) -> str | None:
    """Validates output theme."""

    if value is None:
        return

    from ai_visualizer.application.output_themes import OutputThemes

    available_themes = [theme.name for theme in OutputThemes.load().all]

    if value not in available_themes:
        raise BadParameter("Theme not available")

    return value


@app.callback(invoke_without_command=True, no_args_is_help=True)
def visualize(
    title: Annotated[str, Argument(help="Visualization title")],
    description: Annotated[
        str, Argument(help="Visualization text description")
    ],
    output_dir: Annotated[
        Path | None, Argument(help="Visualization output directory")
    ] = None,
    *,
    output_format: Annotated[
        OutputFormat | None,
        Option(
            "--output-format",
            "-of",
            help=_("Output format"),
        ),
    ] = None,
    output_theme: Annotated[
        str | None,
        Option(
            "--output-theme",
            "-ot",
            callback=_validate_output_theme,
            help=_("Output theme"),
        ),
    ] = None,
    quality: Annotated[
        VisualizationQuality | None,
        Option(
            "--quality",
            "-q",
            help=_("Visualization quality"),
        ),
    ] = None,
    lang: Annotated[
        str | None,
        Option(
            "--lang",
            "-l",
            callback=_validate_lang,
            help=_("Visualization lang"),
        ),
    ] = None,
    use_cached_visualization: Annotated[
        bool | None,
        Option(
            "--use-cached-visualization/--discard-cached-visualization",
            "-ucv/-dcv",
            help=_("Use cached summary"),
        ),
    ] = None,
    user_instructions: Annotated[
        str | None,
        Option(
            "--user-instructions",
            "-ui",
            help=_("User instructions"),
        ),
    ] = None,
    verbose: Annotated[
        bool,
        Option(
            "--verbose/--no-verbose",
            "-v/-nv",
            help=_("Verbose mode"),
        ),
    ] = True,
    interactive: Annotated[
        bool,
        Option(
            "--interactive/--no-interactive",
            "-i/-ni",
            help=_("Interactive mode"),
        ),
    ] = True,
) -> None:
    """Visualize command."""

    from ai_visualizer.application import Application
    from ai_visualizer.cli.interaction import (
        InteractionManager,
        MessageType,
    )
    from ai_visualizer.errors import AIVisualizerError

    try:
        core = Application(interaction_manager=InteractionManager)

        core.visualize(
            title,
            description,
            output_dir,
            user_instructions=user_instructions,
            output_format=output_format,
            output_theme_name=output_theme,
            quality=quality,
            lang=lang,
            use_cached_visualization=use_cached_visualization,
            verbose=verbose,
            interactive=interactive,
        )
    except AIVisualizerError as e:
        InteractionManager.print()
        InteractionManager.print(e, MessageType.ERROR)
        raise Exit(1)

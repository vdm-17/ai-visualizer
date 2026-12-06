"""Visualize command."""

import asyncio
from gettext import gettext as _
from pathlib import Path
from typing import Annotated, Any

from cyclopts import App, Parameter
from langcodes import tag_is_valid

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)
from ai_visualizer.settings import (
    OutputFormat,
    VisualizationQuality,
)

APP = App(
    name="visualize",
    help=_("Visualizes information by text description"),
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


def _validate_lang(_type: Any, value: Any) -> str | None:
    """Validates lang."""

    if isinstance(value, str) and not tag_is_valid(value):
        raise ValueError("Invalid lang")

    return value


def _validate_output_theme(type_: Any, value: Any) -> str | None:
    """Validates output theme."""

    if value is None:
        return

    from ai_visualizer.application.output_themes import OutputThemes

    output_themes = asyncio.run(OutputThemes.load())
    available_themes = [theme.name for theme in output_themes.all]

    if value not in available_themes:
        raise ValueError("Theme not available")

    return value


@APP.default
async def visualize(
    title: Annotated[str, Parameter(help="Visualization title")],
    description: Annotated[
        str, Parameter(help="Visualization text description")
    ],
    output_dir: Annotated[
        Path | None, Parameter(help="Path to an output directory")
    ] = None,
    *,
    output_format: Annotated[
        OutputFormat | None,
        Parameter(
            ["--output-format", "-of"],
            help=_("Output format"),
        ),
    ] = None,
    output_theme: Annotated[
        str | None,
        Parameter(
            ["--output-theme", "-ot"],
            validator=_validate_output_theme,
            help=_("Output theme"),
        ),
    ] = None,
    quality: Annotated[
        VisualizationQuality | None,
        Parameter(
            ["--quality", "-q"],
            help=_("Visualization quality"),
        ),
    ] = None,
    lang: Annotated[
        str | None,
        Parameter(
            ["--lang", "-l"],
            validator=_validate_lang,
            help=_("Visualization lang"),
        ),
    ] = None,
    use_cached_visualization: Annotated[
        bool | None,
        Parameter(
            ["--use-cached-visualization", "-ucv"],
            negative=["--discard-cached-visualization", "-dcv"],
            help=_("Use cached visualization"),
        ),
    ] = None,
    user_instructions: Annotated[
        str | None,
        Parameter(
            ["--user-instructions", "-ui"],
            help=_("User instructions"),
        ),
    ] = None,
    verbose: Annotated[
        bool,
        Parameter(
            ["--verbose", "-v"],
            negative=["--no-verbose", "-nv"],
            help=_("Verbose mode"),
        ),
    ] = True,
    interactive: Annotated[
        bool,
        Parameter(
            ["--interactive", "-i"],
            negative=["--no-interactive", "-ni"],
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
        core = await Application.load(InteractionManager)

        await core.visualize(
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
        raise SystemExit(1)

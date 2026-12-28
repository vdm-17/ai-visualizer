"""Command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Group, Parameter

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER
from ai_visualizer.settings import RenderingSettings, VisualizationSettings

APP = App(
    name="visualize",
    help=_("Visualizes information by text description"),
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

    APP.help_print()


@APP.default
async def visualize(
    title: Annotated[
        str | None, Parameter(help=_("Visualization title"))
    ] = None,
    description: Annotated[
        str | None, Parameter(help=_("Visualization text description"))
    ] = None,
    output_dir: Annotated[
        Path | None, Parameter(help=_("Path to an output directory"))
    ] = None,
    *,
    visualization_settings: Annotated[
        VisualizationSettings | None,
        Parameter(
            name="*",
            short_alias=True,
            group=Group(_("Visualization settings")),
        ),
    ] = None,
    rendering_settings: Annotated[
        RenderingSettings | None,
        Parameter(
            name="*",
            short_alias=True,
            group=Group(_("Rendering settings")),
        ),
    ] = None,
    use_cached_visualization: Annotated[
        bool,
        Parameter(
            short_alias=True,
            help=_("Use cached visualization"),
        ),
    ] = False,
    verbose: Annotated[
        bool,
        Parameter(
            short_alias=True,
            help=_("Verbose mode"),
        ),
    ] = True,
    interactive: Annotated[
        bool,
        Parameter(
            short_alias=True,
            help=_("Interactive mode"),
        ),
    ] = True,
) -> None:
    """Visualize command."""

    from ai_visualizer.application.core import Application
    from ai_visualizer.errors import AIVisualizerError
    from ai_visualizer.internal.interaction import (
        CLIManager,
        MessageType,
    )

    try:
        core = await Application.load(CLIManager)

        if interactive:
            await core.run_visualizer(
                title,
                description,
                output_dir,
                visualization_settings=visualization_settings,
                rendering_settings=rendering_settings,
                use_cached_visualization=use_cached_visualization,
                verbose=verbose,
                interactive=interactive,
            )
        elif title is None:
            await CLIManager.print(
                _("Interactive mode is disabled. Title must be specified."),
                MessageType.ERROR,
            )
            raise SystemExit(1)
        elif description is None:
            await CLIManager.print(
                _(
                    "Interactive mode is disabled. "
                    "Description must be specified.",
                ),
                MessageType.ERROR,
            )
            raise SystemExit(1)
    except AIVisualizerError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

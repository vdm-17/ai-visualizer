"""Command."""

from gettext import gettext as _
from pathlib import Path
from typing import Annotated

from cyclopts import App, Group, Parameter, ValidationError

from ai_visualizer.cli.definitions import (
    DEFAULT_PARAMS_GROUP,
    HELP_COMMAND_DESCRIPTION,
)
from ai_visualizer.cli.formatters import HELP_FORMATTER
from ai_visualizer.settings import (
    CachingSettings,
    RenderingSettings,
    VisualizationSettings,
)

APP = App(
    name="visualize",
    help=_("Visualizes information by text description"),
    help_formatter=HELP_FORMATTER,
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
    caching_settings: Annotated[
        CachingSettings | None,
        Parameter(
            name="*",
            short_alias=True,
            group=Group(_("Caching settings")),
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
    from ai_visualizer.errors import AIVisualizerError
    from ai_visualizer.internal.interaction import (
        CLIManager,
        MessageType,
    )

    from .settings import (
        input_caching_settings,
        input_description,
        input_output_dir,
        input_rendering_settings,
        input_title,
        input_visualization_settings,
    )

    try:
        core = await Application.load(CLIManager)

        if interactive:
            title = await input_title(title)
            description = await input_description(description)
            output_dir = await input_output_dir(output_dir)

            visualization_settings = (
                visualization_settings or VisualizationSettings()
            )
            visualization_settings.lang = core.config.interface.lang
            visualization_settings = await input_visualization_settings(
                visualization_settings,
            )

            rendering_settings = rendering_settings or RenderingSettings()
            rendering_settings = await input_rendering_settings(
                rendering_settings,
                core.output_themes.all,
            )

            caching_settings = caching_settings or CachingSettings()
            caching_settings = await input_caching_settings(
                caching_settings or CachingSettings(),
            )
        elif title is None:
            raise ValidationError(
                _("Interaction mode is disabled. Title must be specified.")
            )
        elif description is None:
            raise ValidationError(
                _(
                    "Interaction mode is disabled. "
                    "Description must be specified."
                )
            )

        await core.visualize(
            title,
            description,
            output_dir,
            visualization_settings=visualization_settings,
            rendering_settings=rendering_settings,
            caching_settings=caching_settings,
            verbose=verbose,
        )
    except AIVisualizerError as e:
        await CLIManager.print(str(e), MessageType.ERROR)
        raise SystemExit(1)

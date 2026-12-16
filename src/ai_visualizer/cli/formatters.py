"""Formatter."""

from gettext import gettext as _
from types import UnionType
from typing import Any, get_args, get_origin

import cyclopts
import cyclopts.help
from rich.console import Console, ConsoleOptions
from rich.panel import Panel
from rich.style import Style
from rich.table import Table
from rich.text import Text


class HelpFormatter:
    """Help formatter."""

    def __call__(
        self,
        console: Console,
        options: ConsoleOptions,
        panel: cyclopts.help.HelpPanel,
    ) -> None:
        """Render a help panel with custom styling."""

        if not panel.entries:
            return

        table = Table(show_header=True, header_style="bold magenta")

        if panel.format == "command":
            table.add_column(_("Command"), style="cyan", no_wrap=True)
        else:
            table.add_column(_("Parameter"), style="cyan", no_wrap=True)
            table.add_column(_("Type"), style="white")
            table.add_column(_("Default"), style="white")

        table.add_column(_("Description"), style="white")

        for entry in panel.entries:
            name = " ".join(entry.display_labels)

            if get_origin(entry.type) == UnionType:
                _type = " | ".join(
                    [t.__name__.split(".")[-1] for t in get_args(entry.type)]
                )
            elif isinstance(entry.type, type):
                _type = entry.type.__name__.split(".")[-1]
            else:
                _type = str(entry.type)

            default = str(entry.default)

            desc = ""
            if entry.description:
                if hasattr(entry.description, "plain"):
                    desc = entry.description.plain
                elif hasattr(entry.description, "__rich_console__"):
                    with console.capture() as capture:
                        console.print(entry.description, end="")
                    desc = capture.get()
                else:
                    desc = str(entry.description)

            if panel.format == "command":
                table.add_row(name, desc)
            else:
                table.add_row(name, _type, default, desc)

        panel_title = panel.title or _("Options")
        styled_panel = Panel(
            table,
            title=Text(str(panel_title), style=Style(color="blue", bold=True)),
            border_style="blue",
        )

        console.print(styled_panel)

    def render_usage(
        self,
        console: Console,
        options: ConsoleOptions,
        usage: Any,
    ) -> None:
        """Render the usage line."""

        if usage:
            console.print()
            console.print(
                _("Usage"),
                end=": ",
                style=Style(color="green", bold=True),
            )
            console.print(usage)

    def render_description(
        self,
        console: Console,
        options: ConsoleOptions,
        description: Any,
    ) -> None:
        """Render the description."""

        if description:
            console.print(description, style=Style(italic=True))


HELP_FORMATTER = HelpFormatter()


def error_formatter(err: cyclopts.CycloptsError) -> Panel:
    """Error formatter."""

    match err:
        case cyclopts.ValidationError():
            print(err)
            title = _("Validation error")
            text = (
                _("Value") + f" [bold]{err.value}[/bold] " + _("is invalid.")
            )
        case cyclopts.UnknownOptionError():
            title = _("Unknown option")

            if isinstance(err.root_input_tokens, list):
                option = " ".join(err.root_input_tokens)
            else:
                option = ""

            text = (
                _("Option") + f' [bold]"{option}"[/bold] ' + _("is unknown.")
            )
        case cyclopts.CoercionError():
            title = _("Coercion error")
            text = (
                _("Unable to coerce value")
                + f" [bold]{err.token}[/bold] "
                + _("to")
                + f" [bold]{err.target_type}[/bold] "
                + _("type.")
            )
        case cyclopts.UnknownCommandError():
            title = _("Unknown command")

            if isinstance(err.root_input_tokens, list):
                command = " ".join(err.root_input_tokens)
            else:
                command = ""

            text = (
                _("Command") + f' [bold]"{command}"[/bold] ' + _("is unknown.")
            )
        case cyclopts.UnusedCliTokensError():
            title = _("Unused CLI tokens")
            text = _("Not all CLI tokens were used as expected.")
        case cyclopts.TokenizationError():
            title = _("Tokenization error")
            text = _(
                "A string of CLI tokens could not be split "
                "(e.g. unbalanced quotes)."
            )
        case cyclopts.ConsumeMultipleError():
            title = _("Consume multiple error")
            text = _(
                "The number of values provided doesn't meet "
                "consume_multiple constraints."
            )
        case cyclopts.MissingArgumentError():
            title = _("Missing argument")

            if isinstance(err.root_input_tokens, list):
                param = " ".join(err.root_input_tokens)
            else:
                param = ""

            text = (
                _("Parameter")
                + f" [bold]{param}[/bold] "
                + _("requires an argument.")
            )
        case cyclopts.RequiresEqualsError():
            title = _("Requires equals error")
            text = _(
                "A long option requires [bold]=[\bold] to assign a value "
                "(e.g., [bold]--option=value[/bold])."
            )
        case cyclopts.RepeatArgumentError():
            title = _("Repeat argument error")
            text = _(
                "The same parameter has erroneously been specified "
                "multiple times."
            )
        case cyclopts.MixedArgumentError():
            title = _("Mixed argument error")
            text = _(
                "Cannot supply keywords and non-keywords to the same argument."
            )
        case cyclopts.CombinedShortOptionError():
            title = _("Combined short option error")
            text = _(
                "Cannot combine short, token-consuming options "
                "with short flags."
            )
        case _:
            title = _("Error")
            text = str(err)

    return Panel(
        text,
        title=Text(str(title), style=Style(color="bright_red", bold=True)),
        title_align="left",
        border_style="bright_red",
        padding=(1, 1),
    )

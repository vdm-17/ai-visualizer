"""Definitions."""

from interaction_models.settings import MessageType
from rich.style import Style
from rich.theme import Theme

CLI_THEME = Theme(
    {
        "cyclopts.default": Style(color="blue", bold=True),
        "cyclopts.required": Style(color="bright_red", bold=True),
        "cyclopts.name": Style(color="bright_cyan", bold=True),
        MessageType.IMPORTANT: Style(color="cyan", bold=True),
        MessageType.TITLE: Style(color="salmon1", bold=True),
        MessageType.SUBTITLE: Style(color="magenta", bold=True),
        MessageType.SUCCESS: Style(color="green", bold=True),
        MessageType.WARNING: Style(color="yellow", bold=True),
        MessageType.EXCEPTION: Style(color="deep_pink2", bold=True),
        MessageType.ERROR: Style(color="deep_pink2", bold=True),
    }
)

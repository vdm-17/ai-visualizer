"""Definitions."""

from rich.style import Style
from rich.theme import Theme

from ai_visualizer.interaction import MessageType

THEME = Theme(
    {
        MessageType.HIGHLIGHT: Style(color="cyan", bold=True),
        MessageType.TITLE_LEVEL_1: Style(color="salmon1", bold=True),
        MessageType.TITLE_LEVEL_2: Style(color="magenta", bold=True),
        MessageType.SUCCESS: Style(color="green", bold=True),
        MessageType.WARNING: Style(color="yellow", bold=True),
        MessageType.ERROR: Style(color="deep_pink2", bold=True),
    }
)

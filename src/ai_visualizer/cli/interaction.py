"""Interaction with user."""

from collections.abc import Iterable, Sequence
from gettext import gettext as _
from typing import Any, Self

from interaction_models import MessageType
from rich.console import Console
from rich.progress import Progress, TaskID
from rich.prompt import Confirm, Prompt

from .definitions import THEME

_CONSOLE = Console(theme=THEME, tab_size=4)
_STDERR_CONSOLE = Console(stderr=True, theme=THEME, tab_size=4)


class ProgressBar:
    """Progress bar."""

    _progress: Progress
    _task_id: TaskID

    def __init__(
        self,
        items: Iterable[Any] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
    ) -> None:
        _CONSOLE.print()
        self._progress = Progress(console=_CONSOLE)
        self._progress.start()

        if items and isinstance(items, Sequence):
            total = len(items)

        self._items = iter(items) if items else None
        self._task_id = self._progress.add_task(
            total=total, description=(description or "")
        )

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> Any:
        try:
            item = next(self._items) if self._items else None
        except StopIteration:
            self.close()
            raise

        self.update()
        return item

    def update(self, step: int = 1) -> None:
        """Updates progress."""

        self._progress.advance(self._task_id, step)

    def close(self) -> None:
        """Closes progress bar."""

        self._progress.remove_task(self._task_id)
        self._progress.stop()


class InteractionManager:
    """Interaction manager."""

    @classmethod
    def print(
        cls,
        message: object | None = None,
        message_type: MessageType = MessageType.DEFAULT,
        *,
        end: str | None = None,
    ) -> None:
        """Prints message."""

        if message is None:
            message = ""
        if end is None:
            end = "\n"

        if message_type in {MessageType.WARNING, MessageType.ERROR}:
            _STDERR_CONSOLE.print(message, style=message_type, end=end)
        else:
            message_style = (
                message_type if message_type != MessageType.DEFAULT else None
            )

            _CONSOLE.print(message, style=message_style, end=end)

    @classmethod
    def input(
        cls,
        prompt: str | None = None,
        *,
        choices: list[str] | None = None,
        default: str | None = None,
        password: bool = False,
    ) -> str:
        """Asks for input message."""

        if prompt is None:
            prompt = ""

        if default:
            selected_value = Prompt.ask(
                prompt,
                choices=choices,
                default=default,
                password=password,
                console=_CONSOLE,
            )
        else:
            selected_value = Prompt.ask(
                prompt,
                choices=choices,
                password=password,
                console=_CONSOLE,
            )

        return selected_value

    @classmethod
    def choice[Option](
        cls,
        options: list[Option],
        *,
        default: Option | None = None,
        title: str | None = None,
        prompt: str | None = None,
    ) -> Option:
        """Asks for option choice."""

        if title is None:
            title = _("Options")
        if prompt is None:
            prompt = _("Select option")

        if default is not None and default not in options:
            options = [default, *options]

        cls.print(f"{title}:", MessageType.TITLE_LEVEL_2)
        cls.print()

        option_map: dict[str, Option] = {}

        for i, value in enumerate(options):
            value_id = str(i + 1)

            option_map[value_id] = value

            default_tag = _("DEFAULT")

            cls.print(value_id + ".", end=" ")
            if value == default:
                cls.print(f"{value} [{default_tag}]", MessageType.HIGHLIGHT)
            else:
                cls.print(value)

        if default:
            default_id = str(options.index(default) + 1)
        else:
            default_id = None

        cls.print()
        selected_id = cls.input(
            prompt,
            choices=[*option_map],
            default=default_id,
        )

        return option_map[selected_id]

    @classmethod
    def confirm(
        cls,
        prompt: str | None = None,
        default: bool | None = None,
    ) -> bool:
        """Asks for confirm action."""

        if prompt is None:
            prompt = ""

        if default is None:
            return Confirm.ask(prompt, console=_CONSOLE)
        else:
            return Confirm.ask(prompt, default=default, console=_CONSOLE)

    @classmethod
    def create_progress_bar(
        cls,
        items: Iterable[Any] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
    ) -> ProgressBar:
        """Creates progress bar."""

        return ProgressBar(
            items,
            total=total,
            description=description,
        )

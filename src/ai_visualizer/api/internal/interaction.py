"""Interaction with user."""

import sys
from collections.abc import Sequence
from gettext import gettext as _

from tqdm import tqdm

from ai_visualizer.interaction import (
    InteractionManagerBase,
    MessageType,
    ProgressBarBase,
)


class ProgressBar(ProgressBarBase):
    """Progress bar."""

    def __init__(
        self,
        items: Sequence[object] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
    ) -> None:
        super().__init__(items, total=total, description=description)

        self._bar = tqdm(total=self._total, desc=self._description)

    def update(self, step: int = 1) -> None:
        """Updates progress."""

        self._bar.update(step)

    def close(self) -> None:
        """Closes progress bar."""

        self._bar.close()


class InteractionManager(InteractionManagerBase):
    """Interaction manager"""

    @classmethod
    def print(
        cls,
        message: object = None,
        message_type: MessageType = MessageType.DEFAULT,
        *,
        end: str | None = None,
    ) -> None:
        """Prints message."""

        if message_type in {MessageType.WARNING, MessageType.ERROR}:
            file = sys.stderr
        else:
            file = sys.stdout

        print(message, file=file, end=end)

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
            prompt = _("Please input value")

        while True:
            user_input = input(prompt + ": ").strip()

            if default is not None and not user_input:
                return user_input
            if choices is None:
                return user_input
            if user_input in choices:
                return user_input

            cls.print(_("Please enter valid choice"))

    @classmethod
    def choice[Option: object](
        cls,
        options: list[Option],
        *,
        default: Option | None = None,
        title: str | None = None,
        prompt: str | None = None,
    ) -> Option:
        """Asks for choice option."""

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

        yes_tag = _("Y")
        no_tag = _("N")
        options_tag = f"[{yes_tag}/{no_tag}]"
        default_option_tag = None if default is None else f"({default})"

        full_prompt = f"{prompt} {options_tag} {default_option_tag}: "

        while True:
            user_input = input(full_prompt).strip().upper()

            if user_input == "" and default is not None:
                return default
            if user_input == yes_tag:
                return True
            if user_input == no_tag:
                return False

            cls.print(_("Please enter Y or N"))

    @classmethod
    def create_progress_bar(
        cls,
        items: Sequence[object] | None = None,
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

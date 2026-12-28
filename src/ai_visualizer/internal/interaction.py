"""Interaction with user."""

from __future__ import annotations

from collections.abc import (
    AsyncIterable,
    Awaitable,
    Callable,
    Coroutine,
    Sequence,
)
from gettext import gettext as _
from inspect import isawaitable
from pathlib import Path
from typing import Any, Self, TypeIs, get_args, get_origin, get_type_hints

import questionary
from interaction_models.settings import MessageType
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress

from ai_visualizer.definitions import CLI_THEME

CONSOLE = Console(theme=CLI_THEME, tab_size=4)
ERR_CONSOLE = Console(stderr=True, theme=CLI_THEME, tab_size=4)


def _get_func_return_type(fn: Callable[..., Any]) -> type | None:
    """Reutrns function return type."""

    hints = get_type_hints(fn)
    ret = hints.get("return")

    if ret is None:
        return None

    if get_origin(ret) is Coroutine:
        args = get_args(ret)
        return args[-1] if args else None

    return ret


def _is_awaitable[Value](
    value: Value | Awaitable[Value],
) -> TypeIs[Awaitable[Value]]:
    """Checks that value is awaitable."""

    return isawaitable(value)


class CLIProgressBar:
    """CLI progress bar."""

    def __init__(
        self,
        items: AsyncIterable[Any] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
    ) -> None:
        prefix = "\n" if prefix is None else prefix

        if prefix:
            CONSOLE.print(end=prefix)

        self._progress = Progress(console=ERR_CONSOLE)
        self._progress.start()
        self._suffix = suffix

        self._items = None if items is None else aiter(items)
        self._task_id = self._progress.add_task(
            total=total, description=(description or "")
        )

    def __aiter__(self) -> Self:
        return self

    async def __anext__(self) -> Any:
        try:
            item = await anext(self._items) if self._items else None
        except StopIteration:
            await self.close()
            raise

        await self.update()
        return item

    async def update(self, step: int = 1) -> None:
        """Updates progress."""

        self._progress.advance(self._task_id, step)

    async def close(self) -> None:
        """Closes bar."""

        self._progress.remove_task(self._task_id)
        self._progress.stop()

        if self._suffix:
            CONSOLE.print(end=self._suffix)


class CLIManager:
    """CLI manager."""

    @classmethod
    async def print(
        cls,
        message: str | None = None,
        message_type: MessageType = MessageType.DEFAULT,
        *,
        message_prefix: str | None = None,
        message_suffix: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Prints message."""

        message = "" if message is None else message
        message_prefix = "" if message_prefix is None else message_prefix
        message_suffix = "" if message_suffix is None else message_suffix
        prefix = "\n" if prefix is None else prefix
        suffix = "\n" if suffix is None else suffix

        message = message_prefix + message + message_suffix

        if message_type in {MessageType.WARNING, MessageType.ERROR}:
            ERR_CONSOLE.print(prefix, end="")
            ERR_CONSOLE.print(
                Panel(
                    message,
                    title=message_type.capitalize(),
                    title_align="left",
                    border_style=message_type,
                    padding=(1, 1),
                ),
                end="",
            )
            ERR_CONSOLE.print(suffix, end="")
        else:
            message_style = (
                message_type if message_type != MessageType.DEFAULT else None
            )

            CONSOLE.print(
                prefix + message + suffix,
                style=message_style,
                end="",
            )

    @classmethod
    async def input[Value](
        cls,
        message: str | None = None,
        *,
        default: Value | None = None,
        is_password: bool = False,
        validator: Callable[[str], Value | Awaitable[Value]] = lambda v: v,
        message_prefix: str | None = None,
        message_suffix: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
        **kwargs: Any,
    ) -> Value:
        """Asks for input message."""

        message = "" if message is None else message
        message_prefix = "" if message_prefix is None else message_prefix
        message_suffix = ":" if message_suffix is None else message_suffix
        prefix = "\n" if prefix is None else prefix
        suffix = "" if suffix is None else suffix

        message = message_prefix + message

        if default is not None:
            message += f" ({default})"

        message += message_suffix

        if is_password:
            question = questionary.password(message)
        elif validator is Path or _get_func_return_type(validator) is Path:
            question = questionary.path(message)
        else:
            question = questionary.text(message)

        if prefix:
            await cls.print(prefix=prefix, suffix="")

        while True:
            answer_input = await question.ask_async(
                patch_stdout=True, kbi_msg=""
            )

            if answer_input is None:
                raise KeyboardInterrupt

            if default is not None:
                if not answer_input:
                    return default
                if isinstance(answer_input, Path) and str(answer_input) == ".":
                    return default

            try:
                answer = validator(str(answer_input))

                if _is_awaitable(answer):
                    answer = await answer

            except Exception as e:
                if isinstance(e, KeyboardInterrupt):
                    raise

                if validator is int:
                    message = _("Please, enter valid integer number")
                elif validator is Path:
                    message = _("Please, enter valid path")
                else:
                    message = str(e)

                await cls.print(
                    message,
                    MessageType.EXCEPTION,
                    prefix="",
                    suffix="\n",
                )
            else:
                break

        if suffix:
            await cls.print(prefix="", suffix=suffix)

        return answer

    @classmethod
    async def select[Value](
        cls,
        options: Sequence[tuple[Value, str]],
        *,
        default: Value | None = None,
        message: str | None = None,
        message_prefix: str | None = None,
        message_suffix: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
        **kwargs: Any,
    ) -> Value:
        """Asks for option choice."""

        message = "" if message is None else message
        message_prefix = "" if message_prefix is None else message_prefix
        message_suffix = ":" if message_suffix is None else message_suffix
        prefix = "\n" if prefix is None else prefix
        suffix = "" if suffix is None else suffix

        message = message_prefix + message + message_suffix

        if default and default not in {opt[0] for opt in options}:
            options = (*options, (default, str(default)))

        choices: list[questionary.Choice] = []
        default_choice = None

        for opt_value, opt_title in options:
            opt_choice = questionary.Choice(opt_title, opt_value)
            choices.append(opt_choice)

            if opt_value == default:
                default_choice = opt_choice

        question = questionary.select(
            message=message,
            choices=choices,
            default=default_choice,
            instruction=_("(Use arrow keys)"),
        )

        if prefix:
            await cls.print(prefix=prefix, suffix="")

        answer = await question.ask_async(patch_stdout=True)

        if suffix:
            await cls.print(prefix="", suffix=suffix)

        return answer

    @classmethod
    async def confirm(
        cls,
        message: str | None = None,
        *,
        default: bool | None = None,
        message_prefix: str | None = None,
        message_suffix: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
        **kwargs: Any,
    ) -> bool:
        """Asks for confirm action."""

        message = message or ""
        message_prefix = "" if message_prefix is None else message_prefix
        message_suffix = "?" if message_suffix is None else message_suffix
        prefix = "\n" if prefix is None else prefix
        suffix = "" if suffix is None else suffix

        message = message_prefix + message + message_suffix
        default = True if default is None else default

        question = questionary.confirm(message, default=default)

        if prefix:
            await cls.print(prefix=prefix, suffix="")

        answer = await question.ask_async(patch_stdout=True)

        if suffix:
            await cls.print(prefix=prefix, suffix="")

        return answer

    @classmethod
    async def create_progress_bar(
        cls,
        items: AsyncIterable[Any] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
        prefix: str | None = None,
        suffix: str | None = None,
        **kwargs: Any,
    ) -> CLIProgressBar:
        """Creates progress bar."""

        return CLIProgressBar(
            items,
            total=total,
            description=description,
            prefix=prefix,
            suffix=suffix,
        )

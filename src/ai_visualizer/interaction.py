"""Interaction with user."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from enum import StrEnum


class MessageType(StrEnum):
    """Message type."""

    DEFAULT = "default"
    HIGHLIGHT = "highlight"
    TITLE_LEVEL_1 = "title_level_1"
    TITLE_LEVEL_2 = "title_level_2"
    PROGRESS = "progress"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"


class ProgressBarBase(ABC):
    """Progress bar base."""

    def __init__(
        self,
        items: Sequence[object] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
    ) -> None:
        self._items = [*(items or [])[::-1]]
        self._total = total or len(items or [])
        self._description = description
        self._is_started = False

    def __iter__(self):
        return self

    def __next__(self):
        if self._is_started:
            self.update()
        else:
            self._is_started = True

        try:
            return self._items.pop()
        except IndexError:
            self.close()
            raise StopIteration

    @abstractmethod
    def update(self, step: int = 1) -> None:
        """Updates progress state."""

        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        """Closes progress bar."""

        raise NotImplementedError


class InteractionManagerBase(ABC):
    """Interaction manager base."""

    @classmethod
    @abstractmethod
    def print(
        cls,
        message: object = None,
        message_type: MessageType = MessageType.DEFAULT,
        *,
        end: str | None = None,
    ) -> None:
        """Prints message."""

    @classmethod
    @abstractmethod
    def input(
        cls,
        prompt: str | None = None,
        *,
        choices: list[str] | None = None,
        default: str | None = None,
        password: bool = False,
    ) -> str:
        """Asks for input message."""

    @classmethod
    @abstractmethod
    def choice[Option: object](
        cls,
        options: list[Option],
        *,
        default: Option | None = None,
        title: str | None = None,
        prompt: str | None = None,
    ) -> Option:
        """Asks for choice option."""

    @classmethod
    @abstractmethod
    def confirm(
        cls,
        prompt: str | None = None,
        default: bool | None = None,
    ) -> bool:
        """Asks for confirm action."""

    @classmethod
    @abstractmethod
    def create_progress_bar(
        cls,
        items: Sequence[object] | None = None,
        *,
        total: int | None = None,
        description: str | None = None,
    ) -> ProgressBarBase:
        """Creates progress bar."""

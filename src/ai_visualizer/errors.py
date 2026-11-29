"""Errors."""

from inspect import cleandoc


class AIVisualizerError(Exception):
    """
    AI Visualizer error.

    Provides default error message based on the inherited
    error docstring if no message is received.
    """

    def __init__(self, message: str | None = None) -> None:
        if message is None:
            message = cleandoc(self.__doc__ or "")

        super().__init__(message)


class VisualizationError(AIVisualizerError):
    """Error: unable to visualize information."""


class VisualizationRenderingError(AIVisualizerError):
    """Error: unable to render visualization."""


class VisualizationSavingError(AIVisualizerError):
    """Error: unable to save visualization."""


class UnsupportedExtensionError(AIVisualizerError):
    """Error: unsupported file extension."""

"""Errors."""

from ..errors import AIVisualizerError


class ApplicationError(AIVisualizerError):
    """Application error."""


class VisualizerRunningError(ApplicationError):
    """Error: unable to run visualizer."""

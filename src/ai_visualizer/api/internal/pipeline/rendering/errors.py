"""Errors."""

from ..errors import PipelineError


class RenderingError(PipelineError):
    """Error: unable to render visualization."""


class UnsupportedOutputThemeError(RenderingError):
    """Error: unsupported output theme."""

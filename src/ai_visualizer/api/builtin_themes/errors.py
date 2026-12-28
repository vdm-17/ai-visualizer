"""Errors."""

from ...errors import AIVisualizerError


class OutputThemesError(AIVisualizerError):
    """Output theme error."""


class ThemeLoadingError(OutputThemesError):
    """Error: unable to load output theme."""

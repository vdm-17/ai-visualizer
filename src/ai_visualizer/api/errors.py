"""Errors."""

from ..errors import AIVisualizerError


class APIError(AIVisualizerError):
    """API error."""


class VisualizerError(APIError):
    """Visualizer error."""


class VisualizationError(VisualizerError):
    """Error: unable to visualize information."""


class VisualizationRenderingError(VisualizerError):
    """Visualization rendering error."""


class UnsupportedOutputThemeError(VisualizationRenderingError):
    """Error: unsupported output theme."""


class VisualizationSavingError(VisualizerError):
    """Error: unable to save visualization."""

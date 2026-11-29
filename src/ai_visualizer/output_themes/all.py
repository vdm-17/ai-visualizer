"""All builtin themes."""

from .base import VisualizationTheme
from .classic import load_classic_theme
from .modern import load_modern_theme


def load_builtin_output_themes() -> list[VisualizationTheme]:
    """Loads builtin output themes."""

    classic_theme = load_classic_theme()
    modern_theme = load_modern_theme()

    return [classic_theme, modern_theme]

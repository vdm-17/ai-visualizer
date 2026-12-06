"""All builtin themes."""

from .base import VisualizationTheme
from .classic import load_classic_theme
from .modern import load_modern_theme


async def load_builtin_output_themes() -> list[VisualizationTheme]:
    """Loads builtin output themes."""

    return [
        await load_classic_theme(),
        await load_modern_theme(),
    ]

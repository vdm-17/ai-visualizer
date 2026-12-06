"""Theme."""

import aiofiles

from ai_visualizer.output_themes.base import (
    CSSValidationError,
    VisualizationTheme,
)
from ai_visualizer.settings import BuiltinOutputThemeName

from .definitions import CSS_PATH
from .errors import ModernThemeLoadingError


async def load_modern_theme() -> VisualizationTheme:
    """Loads modern theme."""

    try:
        async with aiofiles.open(CSS_PATH, encoding="utf-8") as f:
            _THEME_CSS = await f.read()
    except OSError as e:
        raise ModernThemeLoadingError from e

    try:
        return VisualizationTheme.validate_css(
            _THEME_CSS, BuiltinOutputThemeName.MODERN
        )
    except CSSValidationError as e:
        raise ModernThemeLoadingError from e

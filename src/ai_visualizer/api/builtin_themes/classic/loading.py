"""Loading."""

import aiofiles

from ai_visualizer.api.models.output_theme import (
    CSSValidationError,
    OutputTheme,
)
from ai_visualizer.settings import BuiltinOutputThemeName

from .definitions import CSS_PATH
from .errors import ClassicThemeLoadingError


async def load_classic_theme() -> OutputTheme:
    """Loads classic theme."""

    try:
        async with aiofiles.open(CSS_PATH, encoding="utf-8") as f:
            _THEME_CSS = await f.read()
    except OSError as e:
        raise ClassicThemeLoadingError from e

    try:
        return OutputTheme.validate_css(
            _THEME_CSS, BuiltinOutputThemeName.CLASSIC
        )
    except CSSValidationError as e:
        raise ClassicThemeLoadingError from e

"""Output themes."""

from __future__ import annotations

import os
from pathlib import Path

import aiofiles
import aiofiles.os
import aiofiles.ospath
from pydantic import BaseModel

from ai_visualizer.application.definitions import APP_DIRS, EnvVariable
from ai_visualizer.output_themes.all import load_builtin_output_themes
from ai_visualizer.output_themes.base import VisualizationTheme

from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("output_themes")


class OutputThemesError(ApplicationError):
    """Themes error."""


class ThemesSavingError(OutputThemesError):
    """Error: unable to save themes."""


class ThemesLoadingError(OutputThemesError):
    """Error: unable to load themes."""


def _get_source_dir() -> Path:
    """Returns path to the source directory."""

    return Path(
        os.getenv(EnvVariable.OUTPUT_THEME_DIR)
        or APP_DIRS.user_data_path / "output_themes"
    )


class OutputThemes(BaseModel):
    """Output themes."""

    builtin: list[VisualizationTheme] | None = None
    custom: list[VisualizationTheme] | None = None

    @property
    def all(self) -> list[VisualizationTheme]:
        """Returns all themes."""

        themes: list[VisualizationTheme] = []

        if self.builtin:
            themes += self.builtin
        if self.custom:
            themes += self.custom

        return themes

    @classmethod
    async def load(cls, *source_paths: Path) -> OutputThemes:
        """Loads themes."""

        LOGGER.debug("Loading themes")

        if not source_paths:
            source_dir = _get_source_dir()

            try:
                if await aiofiles.ospath.exists(
                    source_dir
                ) and await aiofiles.ospath.isdir(source_dir):
                    source_paths = tuple(
                        [
                            Path(entry)
                            for entry in await aiofiles.os.scandir(source_dir)
                        ]
                    )
                else:
                    source_paths = ()
            except OSError as e:
                raise ThemesLoadingError from e

        builtin_themes: list[
            VisualizationTheme
        ] = await load_builtin_output_themes()
        custom_themes: list[VisualizationTheme] = []

        for entry in source_paths:
            if entry.is_dir() or entry.suffix != ".css":
                continue

            theme_name = entry.name.removesuffix(entry.suffix)

            try:
                async with aiofiles.open(entry, encoding="utf-8") as f:
                    theme_css = await f.read()
            except OSError as e:
                raise ThemesLoadingError from e

            custom_themes.append(
                VisualizationTheme.validate_css(theme_css, theme_name)
            )

        themes = OutputThemes(builtin=builtin_themes, custom=custom_themes)

        LOGGER.debug("Themes loaded successfully")

        return themes

    async def save(
        self,
        output_dir: Path | None = None,
        save_builtin: bool = False,
    ) -> None:
        """Saves theme."""

        LOGGER.debug("Saving themes")

        if not output_dir:
            output_dir = _get_source_dir()

        try:
            if not await aiofiles.ospath.exists(output_dir):
                await aiofiles.os.mkdir(output_dir)
        except OSError as e:
            raise ThemesSavingError from e

        if save_builtin:
            saving_themes = self.all
        elif self.custom:
            saving_themes = self.custom
        else:
            return

        for theme in saving_themes:
            theme_output_path = output_dir / f"{theme.name}.css"
            theme_css = theme.get_css()

            try:
                async with aiofiles.open(
                    theme_output_path, "w", encoding="utf-8"
                ) as f:
                    await f.write(theme_css)
            except OSError as e:
                raise ThemesSavingError from e

        LOGGER.debug("Themes saved successfully")

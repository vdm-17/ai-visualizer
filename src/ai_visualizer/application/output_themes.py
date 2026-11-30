"""Output themes."""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

from pydantic import BaseModel, Field

from ai_visualizer.application.definitions import APP_DIRS, EnvVariable
from ai_visualizer.output_themes.all import load_builtin_output_themes
from ai_visualizer.output_themes.base import VisualizationTheme

from .errors import ApplicationError


class OutputThemesError(ApplicationError):
    """Themes error."""


class ThemesSavingError(OutputThemesError):
    """Error: unable to save themes."""


class ThemesLoadingError(OutputThemesError):
    """Error: unable to load themes."""


def get_output_theme_dir() -> Path:
    """Returns output theme dir."""

    return Path(
        os.getenv(EnvVariable.OUTPUT_THEME_DIR)
        or APP_DIRS.user_data_path / "output_themes"
    )


class OutputThemes(BaseModel):
    """Output themes."""

    custom: list[VisualizationTheme] = Field(default_factory=(lambda: []))

    @property
    def builtin(self) -> list[VisualizationTheme]:
        """Returns builtin themes."""

        return load_builtin_output_themes()

    @property
    def all(self) -> list[VisualizationTheme]:
        """Returns all themes."""

        return [*self.builtin, *self.custom]

    def save(self, dirname: Path, save_builtin: bool = False) -> None:
        """Saves theme."""

        try:
            Path(dirname).parent.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise ThemesSavingError from e

        if save_builtin:
            saving_themes = self.all
        else:
            saving_themes = self.custom

        for theme in saving_themes:
            theme_path = dirname / f"{theme.name}.css"
            theme_css = theme.get_css()

            try:
                with open(theme_path, "w", encoding="utf-8") as f:
                    f.write(theme_css)
            except OSError as e:
                raise ThemesSavingError from e

    def dump(self) -> None:
        """Dumps theme."""

        theme_dir = get_output_theme_dir()
        self.save(theme_dir)

    @classmethod
    def load(cls, theme_paths: Iterable[Path] | None = None) -> OutputThemes:
        """Loads themes."""

        if not theme_paths:
            theme_dir = get_output_theme_dir()

            if theme_dir.exists():
                theme_paths = [Path(entry) for entry in os.scandir(theme_dir)]
            else:
                theme_paths = []

        custom_themes: list[VisualizationTheme] = []

        for entry in theme_paths:
            if entry.is_dir() or entry.suffix != ".css":
                continue

            theme_name = entry.name.removesuffix(entry.suffix)

            try:
                with open(entry, encoding="utf-8") as f:
                    theme_css = f.read()
            except OSError as e:
                raise ThemesLoadingError from e

            theme = VisualizationTheme.validate_css(theme_css, theme_name)
            custom_themes.append(theme)

        return OutputThemes(custom=custom_themes)

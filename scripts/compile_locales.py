"""Compile locales."""

import subprocess
from pathlib import Path

from ai_visualizer.definitions import LOCALE_DOMAIN

PROJECT_DIR = Path(__file__).resolve().parents[1]
LOCALE_DIR = PROJECT_DIR / "locales"


def compile_locales() -> None:
    """Compiles interface locales."""

    subprocess.run(
        ["pybabel", "compile", "-d", LOCALE_DIR, "-D", LOCALE_DOMAIN],
        check=True,
    )


if __name__ == "__main__":
    compile_locales()

"""Generate locale templates."""

import subprocess
import sys
from importlib import import_module
from pathlib import Path

from ai_visualizer.definitions import LOCALE_DOMAIN, LOCALIZABLE_PACKAGES

PROJECT_DIR = Path(__file__).resolve().parents[1]
LOCALE_DIR = PROJECT_DIR / "locales"


def generate_locales() -> None:
    """Generates locale templates."""

    LOCALE_DIR.mkdir(parents=True, exist_ok=True)

    template_path = LOCALE_DIR / f"{LOCALE_DOMAIN}.pot"
    source_dirs: list[Path] = []

    for package_name in LOCALIZABLE_PACKAGES:
        package = import_module(package_name)
        if not package.__file__:
            raise ValueError

        package_dir = Path(package.__file__).resolve().parent
        source_dirs.append(package_dir)

    subprocess.run(
        [
            "pybabel",
            "extract",
            "-F",
            "pyproject.toml",
            "-o",
            template_path,
            *source_dirs,
        ],
        check=True,
    )

    locales_langs = sys.argv[1:]

    for lang in locales_langs:
        subprocess.run(
            [
                "pybabel",
                "init",
                "-i",
                template_path,
                "-D",
                LOCALE_DOMAIN,
                "-d",
                LOCALE_DIR,
                "-l",
                lang,
            ],
            check=True,
        )


if __name__ == "__main__":
    generate_locales()

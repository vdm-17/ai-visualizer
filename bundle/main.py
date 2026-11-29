"""Main."""

import os
import sys
from pathlib import Path

from ai_visualizer import cli
from ai_visualizer.application.definitions import EnvVariable


def _get_bundle_root() -> Path:
    """Returns bundle root path."""

    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore

    return Path(__file__).resolve().parent


def main() -> None:
    """Main."""

    bundle_root = _get_bundle_root()

    os.environ[EnvVariable.LOCALE_DIR] = str(bundle_root / "locales")

    cli.main()


if __name__ == "__main__":
    main()

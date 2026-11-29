"""Build."""

import os
import subprocess
from pathlib import Path

PROJECT_DIR = Path(__file__).parents[1].resolve()
BUILDER_DIR = Path(__file__).parent.resolve()

BUILD_DIR = PROJECT_DIR / "build"
DIST_DIR = PROJECT_DIR / "dist"

SPEC_FILENAME = BUILDER_DIR / "bundle.spec"


def build_bundle() -> None:
    """Builds bundle."""

    os.environ["PROJECT_DIR"] = str(PROJECT_DIR)
    os.environ["BUILDER_DIR"] = str(BUILDER_DIR)

    print("--> Running PyInstaller builder...")

    subprocess.run(
        [
            "uv",
            "run",
            "pyinstaller",
            "--workpath",
            BUILD_DIR,
            "--distpath",
            DIST_DIR,
            SPEC_FILENAME,
        ],
        check=True,
    )

    print("✅ Build complete! Check the 'dist' directory.")


if __name__ == "__main__":
    build_bundle()

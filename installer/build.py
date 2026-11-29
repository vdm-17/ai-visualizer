"""Build installer."""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).parents[1].resolve()
INSTALLER_DIR = Path(__file__).parent.resolve()

DIST_DIR = PROJECT_DIR / "dist"
PYPROJECT_TOML_PATH = PROJECT_DIR / "pyproject.toml"
INNO_SETUP_SCRIPT_PATH = INSTALLER_DIR / "setup.iss"
NFPM_CONFIG_PATH = INSTALLER_DIR / "nfpm.yaml"


def build_installer() -> None:
    """Builds bundle installer."""

    load_dotenv()

    with open(PYPROJECT_TOML_PATH, "rb") as f:
        project_info = tomllib.load(f)["project"]

    os.environ["VERSION"] = project_info["version"]
    os.environ["DESCRIPTION"] = project_info["description"]

    if sys.platform == "win32":
        iscc_bin_path = os.environ["ISCC_BIN"]

        print("--> Running Inno Setup builder...")

        subprocess.run(
            [
                iscc_bin_path,
                INNO_SETUP_SCRIPT_PATH,
            ],
            check=True,
        )
    elif sys.platform == "darwin":
        pass
    else:
        DIST_DIR.mkdir(parents=True, exist_ok=True)

        print("--> Running nfpm builder...")

        subprocess.run(
            [
                "nfpm",
                "package",
                "--config nfpm.yaml",
                f"--target {DIST_DIR}",
            ],
            cwd=INSTALLER_DIR,
            check=True,
        )

    print("✅ Build complete! Check the 'dist' directory.")


if __name__ == "__main__":
    build_installer()

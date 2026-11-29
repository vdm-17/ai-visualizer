"""Generate default config."""

import sys
from pathlib import Path

from ai_visualizer.application.config import Config

PROJECT_DIR = Path(__file__).parents[1].resolve()
CONFIG_PATH = PROJECT_DIR / "config.toml"


def generate_default_config() -> None:
    """Generates default config."""

    check_only = "--check" in sys.argv
    force_error = "--force-error" in sys.argv

    default_config = Config()
    default_config_toml = default_config.get_toml_text()

    if not CONFIG_PATH.exists():
        is_synced = False
    else:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            exists_config_toml = f.read()

        if default_config_toml == exists_config_toml:
            is_synced = True
        else:
            is_synced = False

    if is_synced:
        print("Config is synced!")
        exit_code = 0
    elif check_only:
        print("Config is not synced!", file=sys.stderr)
        exit_code = 1
    else:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            f.write(default_config_toml)

        print("Config has been synced!")

        if force_error:
            exit_code = 1
        else:
            exit_code = 0

    raise SystemExit(exit_code)


if __name__ == "__main__":
    generate_default_config()

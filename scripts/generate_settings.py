"""Generate settings."""

import sys
from pathlib import Path

from ai_visualizer.application.settings import Settings

PROJECT_DIR = Path(__file__).parents[1].resolve()
SETTINGS_PATH = PROJECT_DIR / "settings.toml"


def generate_settings() -> None:
    """Generates default config."""

    check_only = "--check" in sys.argv
    force_error = "--force-error" in sys.argv

    default_settings = Settings()
    default_settings_toml = default_settings.to_toml()

    if not SETTINGS_PATH.exists():
        is_synced = False
    else:
        with open(SETTINGS_PATH, encoding="utf-8") as f:
            exists_config_toml = f.read()

        if default_settings_toml == exists_config_toml:
            is_synced = True
        else:
            is_synced = False

    if is_synced:
        print("Settings is synced!")
        exit_code = 0
    elif check_only:
        print("Settings is not synced!", file=sys.stderr)
        exit_code = 1
    else:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            f.write(default_settings_toml)

        print("Settings has been synced!")

        if force_error:
            exit_code = 1
        else:
            exit_code = 0

    raise SystemExit(exit_code)


if __name__ == "__main__":
    generate_settings()

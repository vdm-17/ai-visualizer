"""Definitions."""

from pathlib import Path

SOURCES_DIR = Path(__file__).resolve().parent / "sources"

BUILTIN_CONFIG_SOURCES = {
    name: SOURCES_DIR / f"{name}.toml"
    for name in ("low-cost", "medium-cost", "high-cost")
}

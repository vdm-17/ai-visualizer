"""Specification."""

import os
from pathlib import Path

from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_submodules,
)

APP_NAME = "ai-visualizer"

PACKAGES_WITH_DATA = ["ai_visualizer"]
PACKAGES_WITH_HIDDEN_IMPORTS = [
    "typer",
    "shellingham",
    "tiktoken",
    "tiktoken_ext",
]

project_dir = Path(os.environ["PROJECT_DIR"])
builder_dir = Path(os.environ["BUILDER_DIR"])

entry_path =  builder_dir / "main.py"

datas = [(project_dir / "locales", "locales")]
for package in PACKAGES_WITH_DATA:
    datas += collect_data_files(package)

hiddenimports: list[str] = []
for package in PACKAGES_WITH_HIDDEN_IMPORTS:
    hiddenimports += collect_submodules(package)

a = Analysis(
    [str(entry_path)],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=2,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_NAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=APP_NAME,
)

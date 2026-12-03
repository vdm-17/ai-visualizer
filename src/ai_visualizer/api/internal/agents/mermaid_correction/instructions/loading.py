"""Loading."""

from pathlib import Path

import aiofiles

from ai_visualizer.api.internal.settings import MermaidDiagramType

from .definitions import SOURCES_DIR
from .errors import InstructionsLoadingError


async def _load_instruction(tag: str, source_dir: Path = SOURCES_DIR) -> str:
    """Loads instruction."""

    source_path = source_dir / f"{tag}.md"

    try:
        async with aiofiles.open(source_path, encoding="utf-8") as f:
            return await f.read()
    except OSError as e:
        raise InstructionsLoadingError from e


async def _load_general_instructions() -> str:
    """Loads general instructions."""

    return await _load_instruction("general", SOURCES_DIR)


async def _load_diagram_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads diagram instructions."""

    source_dir = SOURCES_DIR / "diagram"

    return await _load_instruction(diagram_type, source_dir)


async def load_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads instructions."""

    items: list[str] = [
        await _load_general_instructions(),
        await _load_diagram_instructions(diagram_type),
    ]

    return "\n\n".join(items)

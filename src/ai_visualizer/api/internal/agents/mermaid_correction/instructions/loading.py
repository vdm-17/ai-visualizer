"""Loading."""

from pathlib import Path

from ai_visualizer.api.internal.settings import MermaidDiagramType

from .definitions import SOURCES_DIR
from .errors import InstructionsLoadingError


def _load_instruction(tag: str, source_dir: Path = SOURCES_DIR) -> str:
    """Loads instruction."""

    source_path = source_dir / f"{tag}.md"

    try:
        with open(source_path, encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        raise InstructionsLoadingError from e


def _load_general_instructions() -> str:
    """Loads general instructions."""

    return _load_instruction("general", SOURCES_DIR)


def _load_diagram_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads diagram instructions."""

    source_dir = SOURCES_DIR / "diagram"

    return _load_instruction(diagram_type, source_dir)


def load_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads instructions."""

    items: list[str] = [
        _load_general_instructions(),
        _load_diagram_instructions(diagram_type),
    ]

    return "\n\n".join(items)

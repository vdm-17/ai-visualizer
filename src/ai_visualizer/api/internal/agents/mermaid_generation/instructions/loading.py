"""Loading."""

from pathlib import Path

from langcodes import Language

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


def _load_general_instructions(
    diagram_type: MermaidDiagramType,
    lang: str,
) -> str:
    """Loads general instructions."""

    lang = Language.get(lang).language_name()

    return _load_instruction("general", SOURCES_DIR).format(
        diagram_type=diagram_type,
        lang=lang,
    )


def _load_base_syntax_instructions() -> str:
    """Loads base syntax instructions."""

    return _load_instruction("base-syntax", SOURCES_DIR)


def _load_diagram_syntax_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads diagram instructions."""

    source_dir = SOURCES_DIR / "diagram-syntax"

    return _load_instruction(diagram_type, source_dir)


def load_instructions(diagram_type: MermaidDiagramType, lang: str) -> str:
    """Loads instructions."""

    items: list[str] = [
        _load_general_instructions(diagram_type, lang),
        _load_base_syntax_instructions(),
        _load_diagram_syntax_instructions(diagram_type),
    ]

    return "\n\n".join(items)

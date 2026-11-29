"""Loading."""

from pathlib import Path

from ai_visualizer.api.internal.settings import MermaidDiagramType

from .definitions import SOURCES_DIR
from .errors import MermaidSyntaxDocsError


def _load_doc(tag: str, source_dir: Path = SOURCES_DIR) -> str:
    """Loads documentation."""

    source_path = source_dir / f"{tag}.md"

    try:
        with open(source_path, encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        raise MermaidSyntaxDocsError from e


def _load_general_doc() -> str:
    """Loads general documentation."""

    return _load_doc("general")


def _load_diagram_doc(diagram_type: MermaidDiagramType) -> str:
    """Loads diagram syntax documentation."""

    source_dir = SOURCES_DIR / "diagram"

    return _load_doc(diagram_type, source_dir)


def load_mermaid_doc(diagram_type: MermaidDiagramType) -> str:
    """Loads mermaid documentation."""

    items: list[str] = [
        _load_general_doc(),
        _load_diagram_doc(diagram_type),
    ]

    return "\n\n".join(items)

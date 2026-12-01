"""Dependencies."""

from dataclasses import dataclass

from ai_visualizer.api.internal.settings import MermaidDiagramType


@dataclass(slots=True, frozen=True)
class Dependencies:
    """Dependencies."""

    diagram_type: MermaidDiagramType

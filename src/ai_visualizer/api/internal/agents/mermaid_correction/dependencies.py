"""Dependencies."""

from dataclasses import dataclass

from ai_visualizer.api.internal.settings import MermaidDiagramType
from ai_visualizer.settings import VisualizationQuality


@dataclass(slots=True, frozen=True)
class Dependencies:
    """Dependencies."""

    quality: VisualizationQuality
    diagram_type: MermaidDiagramType

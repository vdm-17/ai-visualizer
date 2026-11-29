"""Dependencies."""

from dataclasses import dataclass

from pydantic_ai.providers import Provider

from ai_visualizer.api.internal.settings import MermaidDiagramType
from ai_visualizer.config import MermaidCorrectionAgentConfig
from ai_visualizer.settings import VisualizationQuality


@dataclass(slots=True, frozen=True, kw_only=True)
class Dependencies:
    """Dependencies."""

    diagram_type: MermaidDiagramType
    quality: VisualizationQuality
    lang: str
    mermaid_correction_agent_config: MermaidCorrectionAgentConfig
    llm_provider: Provider

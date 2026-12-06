"""Dependencies."""

from dataclasses import dataclass

from interaction_models import InteractionManagerBase
from pydantic_ai.providers import Provider

from ai_visualizer.api.internal.settings import MermaidDiagramType
from ai_visualizer.config import MermaidCorrectionAgentConfig


@dataclass(slots=True, frozen=True, kw_only=True)
class Dependencies:
    """Dependencies."""

    diagram_type: MermaidDiagramType
    lang: str
    mermaid_correction_agent_config: MermaidCorrectionAgentConfig
    llm_provider: Provider
    interaction_manager: type[InteractionManagerBase]
    show_progress: bool

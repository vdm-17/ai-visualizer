"""Dependencies."""

from dataclasses import dataclass

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from pydantic_ai.providers import Provider as LLMProvider

from ai_visualizer.config import (
    MermaidCorrectionAgentConfig,
    MermaidGenerationAgentConfig,
)
from ai_visualizer.settings import VisualizationQuality


@dataclass(slots=True, frozen=True, kw_only=True)
class Dependencies:
    """Dependencies."""

    quality: VisualizationQuality
    lang: str
    title: str
    mermaid_generation_agent_config: MermaidGenerationAgentConfig
    mermaid_correction_agent_config: MermaidCorrectionAgentConfig
    llm_provider: LLMProvider
    interaction_manager: type[AsyncInteractionManagerBase]
    show_progress: bool

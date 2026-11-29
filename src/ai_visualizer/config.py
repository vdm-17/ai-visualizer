"""Configuration."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field
from pydantic_ai.settings import ThinkingLevel


class LLMProviderName(StrEnum):
    """LLM provider name."""

    OPENAI = "openai"


class LLMAPIConfig(BaseModel):
    """LLM API configuration."""

    provider: LLMProviderName = LLMProviderName.OPENAI
    base_url: str = "https://api.openai.com/v1"


class VisualizationAgentConfig(BaseModel):
    """Visualization agent configuration."""

    llm_model: str = "gpt-5.2"
    thinking: ThinkingLevel = "medium"
    max_output_tokens: int = 10000


class MermaidGenerationAgentConfig(BaseModel):
    """Mermaid generation agent configuration."""

    llm_model: str = "gpt-5.2"
    thinking: ThinkingLevel = "medium"
    max_output_tokens: int = 10000


class MermaidCorrectionAgentConfig(BaseModel):
    """Mermaid correction agent configuration."""

    llm_model: str = "gpt-5.2"
    thinking: ThinkingLevel = "high"
    max_output_tokens: int = 10000


class AgentsConfig(BaseModel):
    """Agents config."""

    visualization: VisualizationAgentConfig = Field(
        default_factory=VisualizationAgentConfig
    )
    mermaid_generation: MermaidGenerationAgentConfig = Field(
        default_factory=MermaidGenerationAgentConfig
    )
    mermaid_correction: MermaidCorrectionAgentConfig = Field(
        default_factory=MermaidCorrectionAgentConfig
    )


class GeneralConfig(BaseModel):
    """General configuration."""

    llm_api: LLMAPIConfig = Field(default_factory=LLMAPIConfig)
    agents: AgentsConfig = Field(default_factory=AgentsConfig)

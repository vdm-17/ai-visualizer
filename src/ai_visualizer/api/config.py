"""Configuration."""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from typing import Any

from pydantic import Field, ValidationError
from pydantic_ai.settings import ThinkingLevel

from ai_visualizer.internal.models.config import (
    ConfigBaseUnitBase,
    ConfigUnitsGroupBase,
)

from .errors import APIError


class ConfigError(APIError):
    """Configuration error."""


class ConfigLoadingError(ConfigError):
    """Error: unable to load visualizer config."""


class LLMProviderName(StrEnum):
    """LLM provider name."""

    OPENAI = "openai"


class AgentConfigBase(ConfigBaseUnitBase):
    """Agent configuration base."""

    llm_model: str
    provider: LLMProviderName = LLMProviderName.OPENAI
    api_base_url: str = "https://api.openai.com/v1"
    api_key_name: str = "openai"


class VisualizationAgentConfig(AgentConfigBase):
    """Visualization agent configuration."""

    llm_model: str = "gpt-6-luna"
    max_output_tokens: int = 4 * (10**4)


class MermaidGenerationAgentConfig(AgentConfigBase):
    """Mermaid generation agent configuration."""

    llm_model: str = "gpt-6-luna"
    thinking_level: ThinkingLevel = "low"
    max_output_tokens: int = 2 * (10**4)


class MermaidCorrectionAgentConfig(AgentConfigBase):
    """Mermaid correction agent configuration."""

    llm_model: str = "gpt-6-luna"
    thinking_level: ThinkingLevel = "medium"
    max_output_tokens: int = 2 * (10**4)


class AgentsConfig(ConfigUnitsGroupBase):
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

    @property
    def api_key_names(self) -> tuple[str, ...]:
        """API key names."""

        return tuple(
            [
                config.api_key_name
                for config in (
                    self.visualization,
                    self.mermaid_generation,
                    self.mermaid_correction,
                )
            ]
        )


class VisualizerConfig(ConfigUnitsGroupBase):
    """Visualizer configuration."""

    agents: AgentsConfig = Field(default_factory=AgentsConfig)

    @classmethod
    def load(
        cls,
        config_map: Mapping[Any, Any] | None = None,
    ) -> VisualizerConfig:
        """Loads configuration."""

        try:
            return VisualizerConfig.model_validate(config_map)
        except ValidationError as e:
            raise ConfigLoadingError from e

"""Configuration."""

from __future__ import annotations

from typing import Literal, NotRequired, TypedDict

type LLMProviderName = Literal["openai"]


class MermaidCorrectionAgentConfig(TypedDict):
    """
    Mermaid correction agent configuration.
    """

    llm_model: NotRequired[str]
    thinking: NotRequired[
        bool | Literal["minimal", "low", "medium", "high", "xhigh", "max"]
    ]
    max_output_tokens: NotRequired[int]


class MermaidGenerationAgentConfig(TypedDict):
    """
    Mermaid generation agent configuration.
    """

    llm_model: NotRequired[str]
    thinking: NotRequired[
        bool | Literal["minimal", "low", "medium", "high", "xhigh", "max"]
    ]
    max_output_tokens: NotRequired[int]


class VisualizationAgentConfig(TypedDict):
    """
    Visualization agent configuration.
    """

    llm_model: NotRequired[str]
    thinking: NotRequired[
        bool | Literal["minimal", "low", "medium", "high", "xhigh", "max"]
    ]
    max_output_tokens: NotRequired[int]


class AgentsConfig(TypedDict):
    """
    Agents config.
    """

    visualization: NotRequired[VisualizationAgentConfig]
    mermaid_generation: NotRequired[MermaidGenerationAgentConfig]
    mermaid_correction: NotRequired[MermaidCorrectionAgentConfig]


class LLMAPIConfig(TypedDict):
    """
    LLM API configuration.
    """

    provider: NotRequired[LLMProviderName]
    base_url: NotRequired[str]


class GeneralConfig(TypedDict):
    """
    General configuration.
    """

    llm_api: NotRequired[LLMAPIConfig]
    agents: NotRequired[AgentsConfig]


class VisualizerConfig(GeneralConfig):
    """
    Visualizer configuration.
    """

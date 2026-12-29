"""Configuration."""

from __future__ import annotations

from typing import Literal, NotRequired, TypedDict

type LLMProviderNameDict = Literal["openai"]


class MermaidCorrectionAgentConfigDict(TypedDict):
    """
    Mermaid correction agent configuration.
    """

    llm_model: NotRequired[str]
    llm_provider: NotRequired[LLMProviderNameDict]
    api_base_url: NotRequired[str]
    api_key_name: NotRequired[str]
    thinking_level: NotRequired[
        bool | Literal["minimal", "low", "medium", "high", "xhigh", "max"]
    ]
    max_output_tokens: NotRequired[int]


class MermaidGenerationAgentConfigDict(TypedDict):
    """
    Mermaid generation agent configuration.
    """

    llm_model: NotRequired[str]
    llm_provider: NotRequired[LLMProviderNameDict]
    api_base_url: NotRequired[str]
    api_key_name: NotRequired[str]
    thinking_level: NotRequired[
        bool | Literal["minimal", "low", "medium", "high", "xhigh", "max"]
    ]
    max_output_tokens: NotRequired[int]


class VisualizationAgentConfigDict(TypedDict):
    """
    Visualization agent configuration.
    """

    llm_model: NotRequired[str]
    llm_provider: NotRequired[LLMProviderNameDict]
    api_base_url: NotRequired[str]
    api_key_name: NotRequired[str]
    max_output_tokens: NotRequired[int]


class ConfigUnitBaseDict(TypedDict):
    """
    Configuration unit base.
    """


class ConfigUnitsGroupBaseDict(ConfigUnitBaseDict):
    """
    Configuration units group base.
    """


class AgentsConfigDict(TypedDict):
    """
    Agents config.
    """

    visualization: NotRequired[VisualizationAgentConfigDict]
    mermaid_generation: NotRequired[MermaidGenerationAgentConfigDict]
    mermaid_correction: NotRequired[MermaidCorrectionAgentConfigDict]


class VisualizerConfigDict(ConfigUnitsGroupBaseDict):
    """
    Visualizer configuration.
    """

    agents: NotRequired[AgentsConfigDict]

"""Agent."""

from pydantic_ai import Agent, ModelRetry, ModelSettings, RunContext

from ai_visualizer.api.internal.mermaid_doc import load_mermaid_doc
from ai_visualizer.api.internal.mermaid_validation import (
    MermaidValidationError,
    validate_mermaid,
)

from .dependencies import Dependencies
from .instructions import load_instructions


def _get_model_settings(ctx: RunContext[Dependencies]) -> ModelSettings:
    """Returns llm model settings."""

    return ModelSettings(
        thinking=ctx.deps.quality.value,
    )


def _validate_output_mermaid(mermaid_code: str) -> str:
    """Validates output."""

    try:
        return validate_mermaid(mermaid_code)
    except MermaidValidationError as e:
        raise ModelRetry(str(e))


AGENT = Agent(
    name="Mermaid correction agent",
    description="Corrects mermaid code",
    output_type=_validate_output_mermaid,
    deps_type=Dependencies,
    model_settings=_get_model_settings,
)


@AGENT.instructions
def _get_instructions(ctx: RunContext[Dependencies]) -> str:
    """Returns agent instructions."""

    return load_instructions(ctx.deps.diagram_type)


@AGENT.tool
def _get_mermaid_doc(ctx: RunContext[Dependencies]) -> str:
    """Returns mermaid syntax documentation."""

    return load_mermaid_doc(ctx.deps.diagram_type)

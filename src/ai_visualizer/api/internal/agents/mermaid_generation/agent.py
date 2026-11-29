"""Agent."""

from pydantic_ai import Agent, ModelSettings, RunContext

from .correction import correct_output_mermaid
from .dependencies import Dependencies
from .instructions import load_instructions


def _get_model_settings(ctx: RunContext[Dependencies]) -> ModelSettings:
    """Returns llm model settings."""

    return ModelSettings(
        thinking=ctx.deps.quality.value,
    )


AGENT = Agent(
    name="Mermaid generation agent",
    description="Generates Mermaid code by text description",
    output_type=correct_output_mermaid,
    deps_type=Dependencies,
    model_settings=_get_model_settings,
)


@AGENT.instructions
def _get_instructions(ctx: RunContext[Dependencies]) -> str:
    """Returns agent instructions."""

    return load_instructions(ctx.deps.diagram_type, ctx.deps.lang)

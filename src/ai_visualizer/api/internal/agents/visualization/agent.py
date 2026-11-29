"""Agent."""

from pydantic_ai import Agent, ModelSettings, RunContext

from .dependencies import Dependencies
from .generation import generate_visualization
from .instructions import load_instructions


def _get_model_settings(ctx: RunContext[Dependencies]) -> ModelSettings:
    """Returns llm model settings."""

    return ModelSettings(
        thinking=ctx.deps.quality.value,
    )


AGENT = Agent(
    name="Visualization agent",
    description="Generates visualization based on a text description.",
    output_type=generate_visualization,
    deps_type=Dependencies,
    model_settings=_get_model_settings,
)


@AGENT.instructions
def _get_instructions() -> str:
    """Returns agent instructions."""

    return load_instructions()

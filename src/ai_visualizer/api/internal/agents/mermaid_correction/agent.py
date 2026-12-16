"""Agent."""

from pydantic_ai import Agent, ModelRetry, RunContext

from ai_visualizer.api.internal.services.mermaid_doc_loader import (
    load_mermaid_doc,
)
from ai_visualizer.api.internal.services.mermaid_validator import (
    ValidationError,
    validate_mermaid,
)

from .dependencies import Dependencies
from .instructions import load_instructions


def _validate_output_mermaid(mermaid_code: str) -> str:
    """Validates output."""

    try:
        return validate_mermaid(mermaid_code)
    except ValidationError as e:
        raise ModelRetry(str(e))


AGENT = Agent(
    name="Mermaid correction agent",
    description="Corrects mermaid code",
    output_type=_validate_output_mermaid,
    deps_type=Dependencies,
)


@AGENT.instructions
async def _get_instructions(ctx: RunContext[Dependencies]) -> str:
    """Returns agent instructions."""

    return await load_instructions(ctx.deps.diagram_type)


@AGENT.tool
async def _get_mermaid_doc(ctx: RunContext[Dependencies]) -> str:
    """Returns mermaid syntax documentation."""

    return await load_mermaid_doc(ctx.deps.diagram_type)

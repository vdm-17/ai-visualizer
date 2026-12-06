"""Mermaid correction."""

from gettext import gettext as _

from pydantic_ai import AgentRunError, ModelRetry, ModelSettings, RunContext

from ai_visualizer.api.internal.mermaid_validation import (
    MermaidValidationError,
    validate_mermaid,
)
from ai_visualizer.api.internal.settings import MermaidDiagramType
from ai_visualizer.api.internal.utils import get_llm_model

from ..mermaid_correction import (
    MERMAID_CORRECTION_AGENT,
    MermaidCorrectionDependencies,
)
from .dependencies import Dependencies


async def correct_output_mermaid(
    ctx: RunContext[Dependencies],
    code: str,
    diagram_type: MermaidDiagramType,
) -> str:
    """
    Corrects mermaid code.

    Returns a detailed error traceback to the LLM if normaliation fails,
    enabling self-correction.
    """

    try:
        return validate_mermaid(code)
    except MermaidValidationError:
        pass

    if validate_mermaid(code):
        return code

    mermaid_correction_llm_model = get_llm_model(
        ctx.deps.mermaid_correction_agent_config.llm_model,
        ctx.deps.llm_provider,
    )
    mermaid_correction_llm_model_settings = ModelSettings(
        thinking=ctx.deps.mermaid_correction_agent_config.thinking_level,
        max_tokens=ctx.deps.mermaid_correction_agent_config.max_output_tokens,
    )
    mermaid_correction_deps = MermaidCorrectionDependencies(diagram_type)

    if ctx.deps.show_progress:
        ctx.deps.interaction_manager.print()
        ctx.deps.interaction_manager.print(_("Correcting mermaid code..."))

    try:
        agent_response = await MERMAID_CORRECTION_AGENT.run(
            code,
            model=mermaid_correction_llm_model,
            model_settings=mermaid_correction_llm_model_settings,
            deps=mermaid_correction_deps,
            usage=ctx.usage,
        )
    except AgentRunError as e:
        raise ModelRetry(str(e))

    return agent_response.output

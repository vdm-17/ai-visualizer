"""Mermaid generation."""

from gettext import gettext as _

from pydantic_ai import ModelSettings, RunContext

from ai_visualizer.api.internal.settings import MermaidDiagramType
from ai_visualizer.api.internal.utils import get_llm_model
from ai_visualizer.models import Visualization

from ..mermaid_generation import (
    MERMAID_GENERATION_AGENT,
    MermaidGenerationDependencies,
)
from .dependencies import Dependencies
from .logger import LOGGER


async def generate_visualization(
    ctx: RunContext[Dependencies],
    diagram_description: str,
    diagram_type: MermaidDiagramType,
) -> Visualization:
    """
    Generates visualization in accordance with the selected parameters.

    Returns a detailed error traceback to the LLM if parsing fails,
    enabling self-correction.
    """

    LOGGER.debug(f'Generating "{ctx.deps.title}" visualization')

    mermaid_generation_deps = MermaidGenerationDependencies(
        lang=ctx.deps.lang,
        diagram_type=diagram_type,
        mermaid_correction_agent_config=ctx.deps.mermaid_correction_agent_config,
        llm_provider=ctx.deps.llm_provider,
        interaction_manager=ctx.deps.interaction_manager,
        show_progress=ctx.deps.show_progress,
    )

    mermaid_generation_llm_model = get_llm_model(
        ctx.deps.mermaid_generation_agent_config.llm_model,
        ctx.deps.llm_provider,
    )
    mermaid_generation_llm_model_settings = ModelSettings(
        thinking=ctx.deps.mermaid_generation_agent_config.thinking_level,
        max_tokens=ctx.deps.mermaid_generation_agent_config.max_output_tokens,
    )

    if ctx.deps.show_progress:
        await ctx.deps.interaction_manager.print(
            _("Generating mermaid code...")
        )

    LOGGER.debug("Generating mermaid code")

    mermaid_code = (
        await MERMAID_GENERATION_AGENT.run(
            diagram_description,
            model=mermaid_generation_llm_model,
            model_settings=mermaid_generation_llm_model_settings,
            deps=mermaid_generation_deps,
        )
    ).output

    LOGGER.debug("Mermaid code generated successfully")

    visualization = Visualization(
        title=ctx.deps.title,
        mermaid_code=mermaid_code,
    )

    LOGGER.debug(
        f'"{visualization.title}" visualization generated successfully'
    )

    return visualization

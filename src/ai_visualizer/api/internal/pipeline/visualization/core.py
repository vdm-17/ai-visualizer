"""Core."""

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)
from pydantic import ValidationError
from pydantic_ai import AgentRunError
from pydantic_ai.providers import Provider as LLMProvider

from ai_visualizer.api.cache import VisualizerCache
from ai_visualizer.api.internal.agents.visualization import (
    VISUALIZATION_AGENT,
    VisualizationDependencies,
)
from ai_visualizer.api.internal.utils import get_llm_model
from ai_visualizer.config import AgentsConfig
from ai_visualizer.models import Visualization
from ai_visualizer.settings import VisualizationSettings

from .errors import VisualizationError
from .interactive import (
    input_description,
    input_settings,
    input_title,
    input_use_cached_visualization,
)


async def visualize_information(
    title: str | None,
    description: str | None,
    settings: VisualizationSettings,
    *,
    agents_config: AgentsConfig,
    llm_provider: LLMProvider,
    cache: VisualizerCache | None,
    interaction_manager: type[AsyncInteractionManagerBase],
    use_cached_visualization: bool,
    show_progress: bool,
    interactive: bool,
) -> Visualization:
    """Visualizes information."""

    if interactive:
        title = await input_title(title, interaction_manager)
        description = await input_description(description, interaction_manager)
        settings = await input_settings(settings, interaction_manager)
        use_cached_visualization = await input_use_cached_visualization(
            use_cached_visualization, interaction_manager
        )
    elif title is None:
        raise VisualizationError(
            "Interactive mode is disabled. Title must be specified."
        )
    elif description is None:
        raise VisualizationError(
            "Interactive mode is disabled. Description must be specified."
        )

    if use_cached_visualization and cache:
        visualization = cache.visualizations.get_visualization(
            description,
            settings,
        )
    else:
        visualization = None

    if not visualization:
        visualization_llm_model = get_llm_model(
            agents_config.visualization.llm_model,
            llm_provider,
        )
        visualization_deps = VisualizationDependencies(
            quality=settings.quality,
            lang=settings.lang,
            title=title,
            mermaid_generation_agent_config=agents_config.mermaid_generation,
            mermaid_correction_agent_config=agents_config.mermaid_correction,
            llm_provider=llm_provider,
            interaction_manager=interaction_manager,
            show_progress=show_progress,
        )

        try:
            visualization = (
                await VISUALIZATION_AGENT.run(
                    description,
                    model=visualization_llm_model,
                    deps=visualization_deps,
                    instructions=settings.user_instructions,
                )
            ).output
        except (AgentRunError, ValidationError) as e:
            raise VisualizationError from e

        if cache:
            await cache.visualizations.cache_visualization(
                visualization,
                description=description,
                settings=settings,
            )

    return visualization

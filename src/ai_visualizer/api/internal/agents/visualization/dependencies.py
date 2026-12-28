"""Dependencies."""

from dataclasses import dataclass

from interaction_models.managers.asynchronous import (
    AsyncInteractionManagerBase,
)

from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.settings import VisualizationQuality


@dataclass(slots=True, frozen=True, kw_only=True)
class Dependencies:
    """Dependencies."""

    quality: VisualizationQuality
    lang: str
    title: str
    credentials: VisualizerCredentials
    config: VisualizerConfig
    interaction_manager: type[AsyncInteractionManagerBase]
    show_progress: bool

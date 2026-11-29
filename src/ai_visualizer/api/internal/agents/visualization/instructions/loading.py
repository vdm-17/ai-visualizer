"""Loading."""

from ..errors import VisualizationAgentError
from .definitions import SOURCE_PATH


class InstructionsLoadingError(VisualizationAgentError):
    """Error: unable to load agent instructions."""


def load_instructions() -> str:
    """Loads instructions."""

    try:
        with open(SOURCE_PATH, encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        raise InstructionsLoadingError from e

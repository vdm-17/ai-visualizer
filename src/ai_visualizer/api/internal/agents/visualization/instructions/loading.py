"""Loading."""

import aiofiles

from ..errors import VisualizationAgentError
from .definitions import SOURCE_PATH


class InstructionsLoadingError(VisualizationAgentError):
    """Error: unable to load agent instructions."""


async def load_instructions() -> str:
    """Loads instructions."""

    try:
        async with aiofiles.open(SOURCE_PATH, encoding="utf-8") as f:
            return await f.read()
    except OSError as e:
        raise InstructionsLoadingError from e

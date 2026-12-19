"""Loading."""

from string import Template

import aiofiles

from ai_visualizer.api.internal.settings import MermaidDiagramType

from .definitions import SOURCE_PATH
from .errors import InstructionsLoadingError


async def load_instructions(diagram_type: MermaidDiagramType) -> str:
    """Loads instructions."""

    try:
        async with aiofiles.open(SOURCE_PATH, encoding="utf-8") as f:
            template = Template(await f.read())
    except OSError as e:
        raise InstructionsLoadingError from e

    return template.substitute(diagram_type=diagram_type)

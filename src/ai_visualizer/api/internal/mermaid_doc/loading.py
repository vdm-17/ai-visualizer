"""Loading."""

import httpx2

from ai_visualizer.api.internal.settings import MermaidDiagramType

from .definitions import DIAGRAM_SYNTAX_BASE_URL, GENERAL_SYNTAX_URL
from .errors import DocsLoadingError


async def _load_doc(target_url: str) -> str:
    """Loads documentation."""

    try:
        async with httpx2.AsyncClient() as client:
            response = await client.get(target_url)

        response.raise_for_status()
    except (
        httpx2.HTTPStatusError,
        httpx2.ConnectError,
        httpx2.ReadError,
        httpx2.TimeoutException,
    ) as e:
        raise DocsLoadingError from e

    return response.content.decode()


async def _load_general_doc() -> str:
    """Loads general documentation."""

    return await _load_doc(GENERAL_SYNTAX_URL)


async def _load_diagram_doc(diagram_type: MermaidDiagramType) -> str:
    """Loads diagram syntax documentation."""

    target_filename = f"{diagram_type}.md"
    target_url = f"{DIAGRAM_SYNTAX_BASE_URL}/{target_filename}"

    return await _load_doc(target_url)


async def load_mermaid_doc(diagram_type: MermaidDiagramType) -> str:
    """Loads mermaid documentation."""

    items: list[str] = [
        await _load_general_doc(),
        await _load_diagram_doc(diagram_type),
    ]

    return "\n\n".join(items)

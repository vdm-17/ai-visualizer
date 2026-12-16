"""Method dispatcher."""

from mermaidx import DiagramBase

from ai_visualizer.settings import OutputFormat, RenderingSettings

from .errors import RenderingError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("dispatcher")


class MethodDispatcherError(RenderingError):
    """Method dispatcher error."""


def run_method_dispatcher(
    mermaid_diagram: DiagramBase,
    settings: RenderingSettings,
) -> str | bytes:
    """Runs method dispatcher."""

    LOGGER.debug("Running method dispatcher")

    try:
        match settings.output_format:
            case OutputFormat.SVG:
                rendered_data = mermaid_diagram.svg()
            case OutputFormat.JPG:
                rendered_data = mermaid_diagram.jpg(
                    width=settings.width,
                    height=settings.height,
                    scale=settings.scale,
                    background=settings.background_color,
                )
            case OutputFormat.PNG:
                rendered_data = mermaid_diagram.png(
                    width=settings.width,
                    height=settings.height,
                    scale=settings.scale,
                    background=settings.background_color,
                )
            case OutputFormat.BMP:
                rendered_data = mermaid_diagram.bmp(
                    width=settings.width,
                    height=settings.height,
                    scale=settings.scale,
                    background=settings.background_color,
                )
            case OutputFormat.TGA:
                rendered_data = mermaid_diagram.tga(
                    width=settings.width,
                    height=settings.height,
                    scale=settings.scale,
                    background=settings.background_color,
                )
            case OutputFormat.PDF:
                rendered_data = mermaid_diagram.pdf(
                    width=settings.width,
                    height=settings.height,
                    scale=(settings.scale or 1),
                    background=settings.background_color,
                )
    except Exception as e:
        raise MethodDispatcherError from e

    LOGGER.debug("Method dispatcher running completed successfully")

    return rendered_data

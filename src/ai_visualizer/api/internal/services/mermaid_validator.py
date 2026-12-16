"""Mermaid validator."""

import mermaidx

from .errors import ServiceError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("mermaid_validator")


class MermaidValidatorError(ServiceError):
    """Mermaid validator error."""


class ValidationError(MermaidValidatorError):
    """Error: invalid mermaid code."""


def validate_mermaid(code: str) -> str:
    """
    Validates a Mermaid code.

    Returns a detailed error traceback to the LLM if parsing fails,
    enabling self-correction.
    """

    LOGGER.debug("Validating mermaid")

    try:
        mermaidx.render(code).svg()  # pyright: ignore[reportUnknownMemberType]
    except Exception as e:  # noqa: BLE001
        raise ValidationError(
            f"MERMAID SYNTAX VALIDATION ERROR:\n"
            f"Provided Code: {code}\n"
            f"Error Details: {e!s}\n"
            "Please fix the syntax based on the limitations "
            "and retry."
        )

    LOGGER.debug("Mermaid validated successfully")

    return code

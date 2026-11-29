"""Mermaid validation."""

import mermaidx  # pyright: ignore[reportMissingTypeStubs]

from .errors import InternalError


class MermaidValidationError(InternalError):
    """Error: invalid mermaid code."""


def validate_mermaid(code: str) -> str:
    """
    Validates a Mermaid code.

    Returns a detailed error traceback to the LLM if parsing fails,
    enabling self-correction.
    """

    try:
        mermaidx.render(code).svg()  # pyright: ignore[reportUnknownMemberType]
    except Exception as e:  # noqa: BLE001
        raise MermaidValidationError(
            f"MERMAID SYNTAX VALIDATION ERROR:\n"
            f"Provided Code: {code}\n"
            f"Error Details: {e!s}\n"
            "Please fix the syntax based on the limitations "
            "and retry."
        )

    return code

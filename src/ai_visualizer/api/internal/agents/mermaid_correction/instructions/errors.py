"""Errors."""

from ..errors import MermaidGenerationAgentError


class InstructionsError(MermaidGenerationAgentError):
    """Instructions error."""


class InstructionsLoadingError(MermaidGenerationAgentError):
    """Error: unable to load instructions."""

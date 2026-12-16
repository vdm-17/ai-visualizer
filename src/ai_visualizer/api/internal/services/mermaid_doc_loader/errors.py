"""Errors."""

from ..errors import ServiceError


class MermaidDocLoaderError(ServiceError):
    """Mermaid documentation loader error."""


class DocLoadingError(MermaidDocLoaderError):
    """Error: unable to load documentation."""

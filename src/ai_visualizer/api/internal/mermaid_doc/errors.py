"""Errors."""

from ....errors import AIVisualizerError


class MermaidSyntaxDocsError(AIVisualizerError):
    """Mermaid syntax documentation error."""


class DocsLoadingError(MermaidSyntaxDocsError):
    """Error: unable to load documentation."""

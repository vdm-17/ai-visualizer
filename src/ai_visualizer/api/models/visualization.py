"""Visualization models."""

from pydantic import BaseModel


class Visualization(BaseModel):
    """Visualization."""

    mermaid_code: str
    title: str

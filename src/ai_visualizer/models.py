"""Models."""

from pydantic import BaseModel


class Visualization(BaseModel):
    """Visualization."""

    title: str
    mermaid_code: str

"""Credentials."""

from __future__ import annotations

from pydantic import SecretStr

from ai_visualizer.internal.models.credentials import CredentialsBase


class VisualizerCredentials(CredentialsBase):
    """Visualizer credentials."""

    llm_api_keys: dict[str, SecretStr]

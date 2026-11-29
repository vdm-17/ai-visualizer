"""Credentials."""

from __future__ import annotations

from pydantic import BaseModel, SecretStr


class GeneralCredentials(BaseModel):
    """General credentials."""

    llm_api_key: SecretStr

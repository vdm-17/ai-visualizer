"""Credentials models."""

from typing import Any, Self

import yaml
from pydantic import (
    BaseModel,
    SecretStr,
    ValidationError,
    field_serializer,
)

from ai_visualizer.internal.utils import is_any_dict, is_any_list

from .errors import ModelsError


class CredentialsModelsError(ModelsError):
    """Credentials models error."""


class YAMLValidationError(CredentialsModelsError):
    """Error: invalid YAML credentials."""


class YAMLSerializationError(CredentialsModelsError):
    """Error: unable to serialize credentials to YAML."""


def _resolve_secret(secret: Any) -> Any:
    """Resolves secret."""

    if isinstance(secret, SecretStr):
        return secret
    if is_any_list(secret):
        for i, value in enumerate(secret):
            secret[i] = _resolve_secret(value)
    if is_any_dict(secret):
        for key, value in secret.items():
            secret[key] = _resolve_secret(value)

    return secret


class CredentialsBase(BaseModel):
    """Credentials base."""

    @field_serializer("*")
    def dump_secret(self, v: Any) -> Any:
        """Dumps secret."""

        return _resolve_secret(v)

    @classmethod
    def from_yaml(cls, credentials_yaml: str) -> Self:
        """Returns config from toml text."""

        try:
            credentials = cls.model_validate(yaml.safe_load(credentials_yaml))
        except (ValidationError, yaml.YAMLError) as e:
            raise YAMLValidationError from e

        return credentials

    def to_yaml(self) -> str:
        """Serializes config to toml text."""

        try:
            return yaml.safe_dump(self.model_dump())
        except yaml.YAMLError as e:
            raise YAMLSerializationError from e

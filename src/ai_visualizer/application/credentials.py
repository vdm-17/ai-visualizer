"""Credentials."""

from __future__ import annotations

import os
from pathlib import Path

import keyring
from keyring.errors import (
    KeyringError,
    NoKeyringError,
    PasswordDeleteError,
    PasswordSetError,
)
from pydantic import SecretStr

from ai_visualizer.application.definitions import APP_NAME, EnvVariable
from ai_visualizer.credentials import GeneralCredentials

from .errors import ApplicationError

_LLM_API_USERNAME = "llm-api"


class CredentialsError(ApplicationError):
    """Credentials error."""


class BackendNotFoundError(CredentialsError):
    """Error: not found backend for credentials manager."""


class CredentialsSavingError(CredentialsError):
    """Error: unable to save credentials."""


class CredentialsClearingError(CredentialsError):
    """Error: unable to clear credentials."""


class CredentialsLoadingError(CredentialsError):
    """Error: unable to load credentials."""


class Credentials(GeneralCredentials):
    """Credentials."""

    def save(self) -> None:
        """Saves credentials."""

        try:
            keyring.set_password(
                APP_NAME,
                _LLM_API_USERNAME,
                self.llm_api_key.get_secret_value(),
            )
        except PasswordSetError as e:
            raise CredentialsSavingError from e
        except NoKeyringError:
            raise BackendNotFoundError

    @classmethod
    def clear(cls) -> None:
        """Clears credentials."""

        try:
            keyring.delete_password(APP_NAME, _LLM_API_USERNAME)
        except PasswordDeleteError as e:
            raise CredentialsClearingError from e
        except NoKeyringError:
            raise BackendNotFoundError

    @classmethod
    def load(cls, filename: Path | None = None) -> Credentials:
        """Loads credentials."""

        if filename:
            try:
                with open(filename, encoding="utf-8") as f:
                    llm_api_key = f.read().strip()
            except OSError as e:
                raise CredentialsLoadingError from e
        else:
            llm_api_key = None

        if not llm_api_key:
            try:
                llm_api_key = keyring.get_password(APP_NAME, _LLM_API_USERNAME)
            except KeyringError:
                llm_api_key = None

        if not llm_api_key:
            llm_api_key = os.getenv(EnvVariable.LLM_API_KEY)

        if not llm_api_key:
            env_filename = os.getenv(EnvVariable.LLM_API_KEY_FILE)

            if env_filename:
                try:
                    with open(env_filename, encoding="utf-8") as f:
                        llm_api_key = f.read().strip()
                except OSError as e:
                    raise CredentialsLoadingError from e

        if not llm_api_key:
            raise CredentialsLoadingError

        return Credentials(llm_api_key=SecretStr(llm_api_key))

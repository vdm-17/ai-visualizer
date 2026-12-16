"""Credentials."""

from __future__ import annotations

import os
from pathlib import Path

import aiofiles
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
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("credentials")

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

    @classmethod
    async def load(cls, source_path: Path | None = None) -> Credentials:
        """Loads credentials."""

        LOGGER.debug("Loading credentials")

        if source_path:
            try:
                async with aiofiles.open(source_path, encoding="utf-8") as f:
                    llm_api_key = (await f.read()).strip()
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
            env_source_path = os.getenv(EnvVariable.LLM_API_KEY_FILE)

            if env_source_path:
                try:
                    async with aiofiles.open(
                        env_source_path,
                        encoding="utf-8",
                    ) as f:
                        llm_api_key = (await f.read()).strip()
                except OSError as e:
                    raise CredentialsLoadingError from e

        if not llm_api_key:
            raise CredentialsLoadingError

        credentials = Credentials(llm_api_key=SecretStr(llm_api_key))

        LOGGER.debug("Credentials loaded successfully")

        return credentials

    @classmethod
    async def clear(cls) -> None:
        """Clears credentials."""

        LOGGER.debug("Clearing credentials")

        try:
            keyring.delete_password(APP_NAME, _LLM_API_USERNAME)
        except PasswordDeleteError as e:
            raise CredentialsClearingError from e
        except NoKeyringError:
            raise BackendNotFoundError

        LOGGER.debug("Credentials cleared successfully")

    async def save(self) -> None:
        """Saves credentials."""

        LOGGER.debug("Saving credentials")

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

        LOGGER.debug("Credentials saved successfully")

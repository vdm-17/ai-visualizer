"""Credentials."""

from __future__ import annotations

import os
from pathlib import Path

import aiofiles
import aiofiles.os
import keyring
import yaml
from keyring.errors import (
    KeyringError,
)
from pydantic import SecretStr, ValidationError

from ai_visualizer.api.config import VisualizerConfig
from ai_visualizer.api.credentials import VisualizerCredentials
from ai_visualizer.internal.models.credentials import CredentialsBase
from ai_visualizer.internal.utils import is_any_dict

from .definitions import APP_NAME, EnvVariable
from .errors import ApplicationError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("credentials")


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


_SUMMARIZER_KEY = "summarizer"
_LLM_API_KEYS_KEY = "llm_api_keys"

_SUMMARIZER_SERVICE_NAME = f"{APP_NAME}/{_SUMMARIZER_KEY}"
_LLM_API_KEYS_SERVICE_NAME = f"{_SUMMARIZER_SERVICE_NAME}/{_LLM_API_KEYS_KEY}"


def _load_value(
    *,
    env_name: str,
    username: str,
    service_name: str,
) -> SecretStr:
    """Loads value."""

    value = os.getenv(env_name)
    value = None if value is None else SecretStr(value)

    if not value:
        try:
            value = keyring.get_password(service_name, username)
        except KeyringError:
            value = None

        value = None if value is None else SecretStr(value)

    if not value:
        raise CredentialsLoadingError

    return value


class Credentials(CredentialsBase):
    """Credentials."""

    visualizer: VisualizerCredentials | None = None
    save_path: Path | None = None

    @classmethod
    async def load(
        cls,
        source_path: Path | None = None,
    ) -> Credentials:
        """Loads credentials."""

        credentials = None

        if source_path:
            try:
                async with aiofiles.open(source_path, encoding="utf-8") as f:
                    source_map = yaml.safe_load(await f.read())
            except OSError:
                source_map = None
            else:
                if not is_any_dict(source_map):
                    source_map = None

            if source_map:
                try:
                    credentials = Credentials.model_validate(source_map)
                except ValidationError as e:
                    raise CredentialsLoadingError from e

        credentials = credentials or Credentials()
        credentials.save_path = source_path

        return credentials

    async def load_visualizer_credentials(
        self,
        config: VisualizerConfig,
    ) -> VisualizerCredentials:
        """Loads summarizer credentials."""

        source_path = os.getenv(EnvVariable.CREDENTIALS_FILE)
        source_path = None if source_path is None else Path(source_path)

        credentials = (await Credentials.load(source_path)).visualizer

        llm_api_keys: dict[str, SecretStr] = {}

        for api_key_name in config.agents.api_key_names:
            api_key = _load_value(
                env_name=f"{api_key_name.upper()}_API_KEY",
                username=api_key_name,
                service_name=_LLM_API_KEYS_SERVICE_NAME,
            )
            if api_key:
                llm_api_keys[api_key_name]

        if credentials:
            llm_api_keys.update(credentials.llm_api_keys)
        if self.visualizer:
            llm_api_keys.update(self.visualizer.llm_api_keys)

        credentials = VisualizerCredentials(llm_api_keys=llm_api_keys)

        return credentials

    async def save(self) -> None:
        """Saves credentials."""

        LOGGER.info("Saving credentials")

        is_saved = False

        for save_path in (
            self.save_path,
            os.getenv(EnvVariable.CREDENTIALS_FILE),
        ):
            if not save_path:
                continue

            save_path = Path(save_path)

            try:
                credentials = await Credentials.load(save_path)

                if self.visualizer:
                    if credentials.visualizer:
                        credentials.visualizer.llm_api_keys.update(
                            self.visualizer.llm_api_keys
                        )
                else:
                    credentials.visualizer = credentials.visualizer

                credentials_yaml = credentials.to_yaml()

                async with aiofiles.open(
                    save_path, "w", encoding="utf-8"
                ) as f:
                    await f.write(credentials_yaml)
            except OSError as e:
                LOGGER.warning(e)
            else:
                is_saved = True

        if self.visualizer:
            for api_key_name, api_key in self.visualizer.llm_api_keys.items():
                try:
                    keyring.set_password(
                        _LLM_API_KEYS_SERVICE_NAME,
                        api_key_name,
                        api_key.get_secret_value(),
                    )
                except KeyringError as e:
                    LOGGER.warning(e)
                    break
            else:
                is_saved = True

        if not is_saved:
            raise CredentialsSavingError

        LOGGER.info("Credentials saved successfully")

    async def clear(self) -> None:
        """Clears credentials."""

        LOGGER.info("Clearing credentials")

        for save_path in (
            self.save_path,
            os.getenv(EnvVariable.CREDENTIALS_FILE),
        ):
            if not save_path:
                continue

            save_path = Path(save_path)

            try:
                await aiofiles.os.remove(save_path)
            except OSError as e:
                LOGGER.warning(e)

        if self.visualizer:
            for api_key_name in self.visualizer.llm_api_keys:
                try:
                    keyring.delete_password(
                        _LLM_API_KEYS_SERVICE_NAME,
                        api_key_name,
                    )
                except KeyringError as e:
                    LOGGER.warning(e)

        self.visualizer = None

        LOGGER.info("Credentials cleared successfully")

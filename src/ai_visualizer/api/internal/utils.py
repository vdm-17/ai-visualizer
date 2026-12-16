"""Small utils."""

from pathlib import Path

import aiofiles.os
import aiofiles.ospath
from openai import AsyncOpenAI
from pydantic import SecretStr
from pydantic_ai.models import Model as LLMModel
from pydantic_ai.models import infer_model
from pydantic_ai.providers import Provider as LLMProvider
from pydantic_ai.providers.openai import OpenAIProvider

from ai_visualizer.config import LLMAPIConfig, LLMProviderName
from ai_visualizer.settings import OutputFormat

from .errors import InternalError
from .logger import LOGGER as PARENT_LOGGER

LOGGER = PARENT_LOGGER.getChild("utils")


class UtilsError(InternalError):
    """Utils error."""


class OutputPathPreparationError(UtilsError):
    """Error: unable to prepare output path."""


def get_llm_provider(
    api_key: SecretStr,
    api_config: LLMAPIConfig,
) -> LLMProvider:
    """Returns llm provider."""

    match api_config.provider:
        case LLMProviderName.OPENAI:
            openai_client = AsyncOpenAI(
                api_key=api_key.get_secret_value(),
                base_url=api_config.base_url,
            )
            return OpenAIProvider(openai_client=openai_client)


def get_llm_model(model_name: str, provider: LLMProvider) -> LLMModel:
    """Returns llm model."""

    return infer_model(f"{provider.name}:{model_name}", lambda _: provider)


async def prepare_output_path(
    *,
    output_dir: Path,
    output_format: OutputFormat,
    output_title: str,
) -> Path:
    """Prepares output path."""

    LOGGER.debug("Preparing output path")

    output_title = output_title.replace(" ", "-")
    output_title = "".join(
        char for char in output_title if (char.isalnum() or char in {"-", "_"})
    )

    copies_count = 0

    while True:
        copy_tag = f" ({copies_count})" if copies_count else ""
        resolved_output_name = f"{output_title}{copy_tag}.{output_format}"

        output_path = Path(output_dir, resolved_output_name)

        try:
            if not await aiofiles.ospath.exists(output_path):
                break
        except OSError as e:
            raise OutputPathPreparationError from e

        copies_count += 1

    try:
        if not await aiofiles.ospath.exists(output_dir):
            await aiofiles.os.mkdir(output_dir)
    except OSError as e:
        raise OutputPathPreparationError from e

    LOGGER.debug("Output path prepared successfully")

    return output_path

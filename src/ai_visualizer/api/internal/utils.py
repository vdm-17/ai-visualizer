"""Small utils."""

from openai import AsyncOpenAI
from pydantic import SecretStr
from pydantic_ai.models import Model as LLMModel
from pydantic_ai.models import infer_model
from pydantic_ai.providers import Provider as LLMProvider
from pydantic_ai.providers.openai import OpenAIProvider

from ai_visualizer.config import LLMAPIConfig, LLMProviderName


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

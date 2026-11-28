from langchain_core.language_models import BaseChatModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

from finscope.agents.settings import BaseAgentSettings


def create_chat_model(
        settings: BaseAgentSettings,
) -> BaseChatModel:
    match settings.provider:
        case "groq":
            return ChatGroq(
                model=settings.model,
                api_key=settings.api_key,
                temperature=settings.temperature,
                timeout=settings.timeout_seconds,
                max_tokens=settings.max_tokens,
            )

        case "openai":
            return ChatOpenAI(
                model=settings.model,
                api_key=settings.api_key,
                temperature=settings.temperature,
                timeout=settings.timeout_seconds,
                max_tokens=settings.max_tokens,
            )

        case "google":
            return ChatGoogleGenerativeAI(
                model=settings.model,
                api_key=settings.api_key,
                temperature=settings.temperature,
                timeout=settings.timeout_seconds,
                client_args={"trust_env": False},
                max_tokens=settings.max_tokens,
            )

        case "nvidia":
            return ChatNVIDIA(
                model=settings.model,
                api_key=settings.api_key,
                temperature=settings.temperature,
                timeout=settings.timeout_seconds,
                max_tokens=settings.max_tokens,
            )

        case "ollama":
            return ChatOllama(
                model=settings.model,
                temperature=settings.temperature,
                client_kwargs={
                    "timeout": settings.timeout_seconds,
                },
            )

        case _:
            raise ValueError(
                f"Unsupported provider: {settings.provider}"
            )

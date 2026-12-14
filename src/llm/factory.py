from typing import Any

from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from src.app.settings import Settings, get_settings


def get_chat_model(
    settings: Settings | None = None,
    *,
    reasoning: bool | None = None,
    json_mode: bool = False,
    json_schema: dict[str, Any] | None = None,
    max_output_tokens: int | None = None,
) -> Any:
    """Return the configured LangChain chat-model abstraction.

    Team agents should depend on this factory (or an evolved equivalent), not
    directly on Ollama or ICC-specific code.
    Optional reasoning control applies only to Ollama models supporting it.
    Thinking-only model variants cannot be made non-thinking by this flag.
    """
    settings = settings or get_settings()
    token_limit = (
        max_output_tokens
        if max_output_tokens is not None and max_output_tokens > 0
        else settings.llm_max_output_tokens
    )

    if settings.llm_provider == "ollama":
        effective_reasoning = False if (json_mode and reasoning is None) else reasoning
        return ChatOllama(
            model=settings.llm_model,
            base_url=settings.llm_base_url,
            temperature=settings.llm_temperature,
            client_kwargs={"timeout": settings.llm_timeout_seconds},
            num_predict=token_limit,
            reasoning=effective_reasoning,
            format=json_schema if json_schema is not None else ("json" if json_mode else None),
        )

    if settings.llm_provider == "openai_compatible":
        # Many self-hosted OpenAI-compatible services support Chat Completions
        # but not the OpenAI Responses API. Keep the starter on the common path.
        chat_model = ChatOpenAI(
            model=settings.llm_model,
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key or "not-required",
            temperature=settings.llm_temperature,
            timeout=settings.llm_timeout_seconds,
            max_tokens=token_limit,
            max_retries=0,
            stream_usage=False,
            use_responses_api=False,
        )
        if json_mode and hasattr(chat_model, "bind"):
            return chat_model.bind(response_format={"type": "json_object"})
        return chat_model

    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")


def get_embeddings(settings: Settings | None = None) -> Any:
    """Return the configured embedding-model abstraction for later RAG work."""
    settings = settings or get_settings()

    if settings.embedding_provider == "ollama":
        return OllamaEmbeddings(
            model=settings.embedding_model,
            base_url=settings.embedding_base_url,
        )

    if settings.embedding_provider == "openai_compatible":
        return OpenAIEmbeddings(
            model=settings.embedding_model,
            base_url=settings.embedding_base_url,
            api_key=settings.embedding_api_key or "not-required",
        )

    raise ValueError(
        f"Unsupported embedding provider: {settings.embedding_provider}"
    )

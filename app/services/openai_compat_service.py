from openai import APIError, APITimeoutError, AsyncAzureOpenAI, AsyncOpenAI

from app.models.schemas import ChatRequest, ChatResponse
from app.services._openai_mappers import from_openai_completion, to_openai_message


class OpenAICompatService:
    """Service compatible API OpenAI (Azure OpenAI ou Ollama via /v1)."""

    def __init__(
        self,
        client: AsyncOpenAI | AsyncAzureOpenAI,
        model: str,
        timeout: float = 30.0,
    ) -> None:
        self._client = client
        self._model = model
        self._timeout = timeout

    async def chat(self, request: ChatRequest) -> ChatResponse:
        try:
            completion = await self._client.chat.completions.create(
                model=self._model,
                messages=[to_openai_message(m) for m in request.messages],
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                timeout=self._timeout,
            )
        except APITimeoutError as exc:
            raise LLMTimeoutError(f"LLM timeout après {self._timeout}s") from exc
        except APIError as exc:
            raise LLMUpstreamError(f"Erreur upstream LLM : {exc}") from exc

        return from_openai_completion(completion)


class LLMTimeoutError(Exception):
    """Le LLM n'a pas répondu dans le délai imparti."""


class LLMUpstreamError(Exception):
    """Le LLM upstream a retourné une erreur (4xx/5xx, etc.)."""

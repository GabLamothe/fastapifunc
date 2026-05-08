from typing import Protocol

from app.models.schemas import ChatRequest, ChatResponse


class LLMService(Protocol):
    """Contrat pour tout service d'inférence LLM."""

    async def chat(self, request: ChatRequest) -> ChatResponse: ...

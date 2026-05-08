from functools import lru_cache
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from openai import AsyncAzureOpenAI, AsyncOpenAI

from app.config import LLMBackend, Settings, get_settings
from app.models.schemas import ChatRequest, ChatResponse
from app.services.llm_service import LLMService
from app.services.openai_compat_service import (
    LLMTimeoutError,
    LLMUpstreamError,
    OpenAICompatService,
)
from app.services.stub_llm_service import StubLLMService

router = APIRouter(prefix="/api/llm", tags=["llm"])


@lru_cache
def _build_llm_service(backend: LLMBackend) -> LLMService:
    """Construit le service LLM selon le backend configuré.
    Caché : un seul client par backend pour toute la vie du process."""
    settings = get_settings()

    if backend == LLMBackend.STUB:
        return StubLLMService()

    if backend == LLMBackend.AZURE:
        if not (
            settings.azure_openai_endpoint
            and settings.azure_openai_api_key
            and settings.azure_openai_deployment
        ):
            raise RuntimeError(
                "Backend 'azure' sélectionné mais AZURE_OPENAI_ENDPOINT, "
                "AZURE_OPENAI_API_KEY ou AZURE_OPENAI_DEPLOYMENT manquant."
            )
        client = AsyncAzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key.get_secret_value(),
            api_version=settings.azure_openai_api_version,
        )
        return OpenAICompatService(
            client=client,
            model=settings.azure_openai_deployment,
            timeout=settings.llm_request_timeout_seconds,
        )

    if backend == LLMBackend.OLLAMA:
        client = AsyncOpenAI(
            base_url=settings.ollama_base_url,
            api_key="ollama",  # Ollama ignore la clé mais le SDK exige un non-vide
        )
        return OpenAICompatService(
            client=client,
            model=settings.ollama_model,
            timeout=settings.llm_request_timeout_seconds,
        )

    raise RuntimeError(f"Backend inconnu : {backend}")


def get_llm_service(
    settings: Annotated[Settings, Depends(get_settings)],
) -> LLMService:
    return _build_llm_service(settings.llm_backend)


LLMServiceDep = Annotated[LLMService, Depends(get_llm_service)]


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat(request: ChatRequest, service: LLMServiceDep) -> ChatResponse:
    try:
        return await service.chat(request)
    except LLMTimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=str(exc),
        ) from exc
    except LLMUpstreamError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

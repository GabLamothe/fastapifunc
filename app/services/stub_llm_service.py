from app.models.schemas import ChatRequest, ChatResponse, Message, Role


class StubLLMService:
    """Implémentation stub. Renvoie des réponses canned, utile pour tests et dev offline."""

    def __init__(self, model_name: str = "stub-model-v0") -> None:
        self._model_name = model_name

    async def chat(self, request: ChatRequest) -> ChatResponse:
        last_user_message = next(
            (m for m in reversed(request.messages) if m.role == Role.USER),
            None,
        )

        echo = last_user_message.content if last_user_message else "(aucun message utilisateur)"
        reply = f"[stub] J'ai bien reçu : {echo}"

        return ChatResponse(
            model=self._model_name,
            message=Message(role=Role.ASSISTANT, content=reply),
            finish_reason="stop",
            usage={
                "prompt_tokens": sum(len(m.content) for m in request.messages),
                "completion_tokens": len(reply),
                "total_tokens": sum(len(m.content) for m in request.messages) + len(reply),
            },
        )

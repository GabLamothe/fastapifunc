"""
Conversion entre les modèles de domaine de l'app et les types du SDK OpenAI.
Module privé du package `services`. Ne pas importer depuis l'extérieur.
"""

from typing import Literal

from openai.types.chat import (
    ChatCompletion,
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)

from app.models.schemas import ChatResponse, Message, Role

FinishReason = Literal["stop", "length", "error"]


def to_openai_message(message: Message) -> ChatCompletionMessageParam:
    """Convertit un Message du domaine vers le TypedDict OpenAI approprié."""
    if message.role == Role.SYSTEM:
        return ChatCompletionSystemMessageParam(
            role="system",
            content=message.content,
        )
    if message.role == Role.USER:
        return ChatCompletionUserMessageParam(
            role="user",
            content=message.content,
        )
    if message.role == Role.ASSISTANT:
        return ChatCompletionAssistantMessageParam(
            role="assistant",
            content=message.content,
        )
    # Garde-fou : si on ajoute un Role à l'enum sans gérer le cas ici,
    # on veut un échec explicite plutôt qu'un envoi silencieux d'un mauvais format.
    raise ValueError(f"Rôle non supporté pour OpenAI : {message.role}")


def from_openai_completion(completion: ChatCompletion) -> ChatResponse:
    """Convertit une ChatCompletion du SDK OpenAI vers notre ChatResponse."""
    choice = completion.choices[0]
    return ChatResponse(
        model=completion.model,
        message=Message(
            role=Role.ASSISTANT,
            content=choice.message.content or "",
        ),
        finish_reason=_map_finish_reason(choice.finish_reason),
        usage={
            "prompt_tokens": completion.usage.prompt_tokens if completion.usage else 0,
            "completion_tokens": completion.usage.completion_tokens if completion.usage else 0,
            "total_tokens": completion.usage.total_tokens if completion.usage else 0,
        },
    )


def _map_finish_reason(reason: str | None) -> FinishReason:
    """Mappe les finish_reasons OpenAI vers notre Literal restreint."""
    if reason == "length":
        return "length"
    if reason in ("stop", "end_turn", None):
        return "stop"
    return "error"

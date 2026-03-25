from __future__ import annotations

import json
from typing import Any, Optional, Type

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.core.config import settings


def resolve_provider(provider: Optional[str]) -> str:
    return (provider or settings.default_provider or "minimax").lower()


def get_model_name(provider: str, purpose: str = "text") -> str:
    if provider == "qwen":
        return settings.qwen_vision_model if purpose == "vision" else settings.qwen_model
    if provider == "minimax":
        return settings.minimax_model
    return "mock"


def is_provider_configured(provider: str) -> bool:
    if provider == "qwen":
        return bool(settings.qwen_api_key)
    if provider == "minimax":
        return bool(settings.minimax_api_key)
    return True


def build_chat_model(provider: str, purpose: str = "text", temperature: float = 0.2) -> ChatOpenAI:
    if provider == "qwen":
        return ChatOpenAI(
            api_key=settings.qwen_api_key,
            base_url=settings.qwen_base_url,
            model=get_model_name("qwen", purpose),
            temperature=temperature,
        )

    return ChatOpenAI(
        api_key=settings.minimax_api_key,
        base_url=settings.minimax_base_url,
        model=get_model_name("minimax", purpose),
        temperature=max(temperature, 0.1),
    )


def invoke_structured_json(
    provider: str,
    schema: Type[BaseModel],
    system_prompt: str,
    user_prompt: str,
    fallback_payload: dict[str, Any],
) -> BaseModel:
    if not is_provider_configured(provider):
        return schema.model_validate(fallback_payload)

    parser = PydanticOutputParser(pydantic_object=schema)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "{system_prompt}\n{format_instructions}"),
            ("human", "{user_prompt}"),
        ]
    )
    chain = prompt | build_chat_model(provider) | parser

    try:
        return chain.invoke(
            {
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
                "format_instructions": parser.get_format_instructions(),
            }
        )
    except Exception:
        return schema.model_validate(fallback_payload)


def invoke_text(provider: str, system_prompt: str, user_prompt: str, fallback_text: str) -> str:
    if not is_provider_configured(provider):
        return fallback_text

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
    )
    chain = prompt | build_chat_model(provider)

    try:
        message = chain.invoke(
            {
                "system_prompt": system_prompt,
                "user_prompt": user_prompt,
            }
        )
        content = message.content
        if isinstance(content, list):
            return json.dumps(content, ensure_ascii=False)
        return str(content)
    except Exception:
        return fallback_text


def invoke_vision_text(
    provider: str,
    system_prompt: str,
    user_prompt: str,
    image_data_url: str,
    fallback_text: str,
) -> str:
    if provider != "qwen" or not is_provider_configured(provider):
        return fallback_text

    model = build_chat_model(provider, purpose="vision")
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=[
                {"type": "text", "text": user_prompt},
                {"type": "image_url", "image_url": {"url": image_data_url}},
            ]
        ),
    ]

    try:
        message = model.invoke(messages)
        content = message.content
        if isinstance(content, list):
            return json.dumps(content, ensure_ascii=False)
        return str(content)
    except Exception:
        return fallback_text

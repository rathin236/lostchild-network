"""Thin LLM provider interface.

The MVP wires Azure AI Foundry through the OpenAI-compatible endpoint that
Foundry exposes per deployed model. Keeping a Protocol here means we can swap
providers (Anthropic direct, OpenAI direct, local) without touching agents.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any, Protocol

from openai import AsyncAzureOpenAI

from src.config import get_settings


class LLMClient(Protocol):
    async def structured(
        self,
        *,
        system: str,
        user: str,
        schema: dict[str, Any],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Return a JSON object matching `schema`. Raises if it cannot."""
        ...


class AzureFoundryClient:
    def __init__(
        self,
        endpoint: str,
        api_key: str,
        api_version: str,
        deployment: str,
    ) -> None:
        self._deployment = deployment
        self._client = AsyncAzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version,
        )

    async def structured(
        self,
        *,
        system: str,
        user: str,
        schema: dict[str, Any],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        resp = await self._client.chat.completions.create(
            model=self._deployment,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{system}\n\n"
                        "Respond with a single JSON object matching this schema "
                        f"(no prose, no markdown fences):\n{json.dumps(schema)}"
                    ),
                },
                {"role": "user", "content": user},
            ],
        )
        return json.loads(resp.choices[0].message.content or "{}")


class StubLLM:
    """Returns deterministic empty payloads. Used when no credentials are set."""

    async def structured(self, **_: Any) -> dict[str, Any]:
        return {"_stub": True}


@lru_cache
def get_llm() -> LLMClient:
    s = get_settings()
    if not s.azure_ai_endpoint or not s.azure_ai_api_key:
        return StubLLM()
    return AzureFoundryClient(
        endpoint=s.azure_ai_endpoint,
        api_key=s.azure_ai_api_key,
        api_version=s.azure_ai_api_version,
        deployment=s.azure_ai_deployment,
    )

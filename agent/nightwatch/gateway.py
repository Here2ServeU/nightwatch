"""The gatekeeper: every model call goes through the LiteLLM proxy.

- One OpenAI-compatible endpoint, so the model provider can be swapped.
- A primary model, then a fallback model (for example a small local one).
- A daily token budget per tenant. When it is spent, callers use rules instead.
"""

import logging
from dataclasses import dataclass

import httpx

log = logging.getLogger(__name__)


class BudgetExceeded(RuntimeError):
    pass


class GatewayUnavailable(RuntimeError):
    pass


@dataclass
class Completion:
    text: str
    model: str
    tokens: int


class Gateway:
    def __init__(
        self,
        base_url: str,
        api_key: str | None,
        primary: str,
        fallback: str,
        timeout: float = 20.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self.client = httpx.AsyncClient(
            base_url=base_url, headers=headers, timeout=timeout, transport=transport
        )
        self.models = [primary, fallback]

    async def complete(
        self, system: str, user: str, *, tokens_left: int, max_tokens: int = 600
    ) -> Completion:
        if tokens_left < max_tokens:
            raise BudgetExceeded("daily token budget reached")
        last_error: Exception | None = None
        for model in self.models:
            try:
                resp = await self.client.post(
                    "/v1/chat/completions",
                    json={
                        "model": model,
                        "temperature": 0,
                        "max_tokens": max_tokens,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                    },
                )
                resp.raise_for_status()
                body = resp.json()
                usage = body.get("usage") or {}
                return Completion(
                    text=body["choices"][0]["message"]["content"],
                    model=model,
                    tokens=int(usage.get("total_tokens", max_tokens)),
                )
            except (httpx.HTTPError, KeyError, ValueError) as exc:
                log.warning("model %s failed: %s", model, exc)
                last_error = exc
        raise GatewayUnavailable(str(last_error))

    async def embed(self, text: str) -> list[float]:
        resp = await self.client.post("/v1/embeddings", json={"model": "embedding", "input": text})
        resp.raise_for_status()
        return list(resp.json()["data"][0]["embedding"])

    async def close(self) -> None:
        await self.client.aclose()

from __future__ import annotations

import asyncio
import json

import httpx


class ApiError(Exception):
    """Raised when an HTTP request fails after retries."""


class HttpJsonClient:
    """Small async JSON client with retries and optional caching."""

    def __init__(self, timeout: float = 15.0, retries: int = 2) -> None:
        self.timeout = timeout
        self.retries = retries

    async def get(self, url: str, params=None, cache=None, cache_key: str | None = None):
        if cache is not None and cache_key is not None:
            cached = cache.get(cache_key)
            if cached is not None:
                return cached

        payload = None
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.get(url, params=params)
                    response.raise_for_status()
                    payload = response.json()
                    break
            except httpx.HTTPError as exc:
                last_error = exc
                await asyncio.sleep(0.4 * (attempt + 1))

        if payload is None:
            raise ApiError(f"Request failed: {last_error}")

        if cache is not None and cache_key is not None:
            cache.set(cache_key, payload)
        return payload

    @staticmethod
    def cache_key(url: str, params: dict | None) -> str:
        return f"{url}|{json.dumps(params or {}, sort_keys=True, default=str)}"

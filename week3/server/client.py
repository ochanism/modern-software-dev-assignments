"""NELO API client with HTTP Basic auth, retry, timeout, and whitelist guard."""

import asyncio
import json
import logging
import os
import sys
from typing import Any

import httpx

from .whitelist import is_allowed

logger = logging.getLogger("nelo-mcp")

DEFAULT_BASE_URL = "https://nelo.navercorp.com"
REQUEST_TIMEOUT = 30.0
MAX_RETRIES = 3
INITIAL_BACKOFF = 1.0

_RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


class NeloClientError(Exception):
    """Base error for NELO client operations."""

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


class NeloClient:
    """Async HTTP client for the NELO Open API."""

    def __init__(
        self,
        access_key_id: str,
        secret_access_key: str,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._auth = httpx.BasicAuth(access_key_id, secret_access_key)
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self._base_url,
                auth=self._auth,
                timeout=REQUEST_TIMEOUT,
                headers={"Accept": "application/json"},
            )
        return self._client

    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> dict[str, Any] | list[Any]:
        """Make an API request with whitelist guard, retry, and error handling."""
        if not is_allowed(method, path):
            raise NeloClientError("보안 정책에 의해 허용되지 않는 작업입니다.")

        client = await self._get_client()
        last_error: NeloClientError | None = None

        for attempt in range(MAX_RETRIES):
            try:
                response = await client.request(
                    method,
                    path,
                    params=params,
                    json=json_body,
                )
                return self._handle_response(response)

            except httpx.TimeoutException:
                raise NeloClientError(
                    f"요청 시간이 {REQUEST_TIMEOUT:.0f}초를 초과했습니다. NELO 상태를 확인하세요."
                )

            except NeloClientError as e:
                if e.retryable and attempt < MAX_RETRIES - 1:
                    backoff = INITIAL_BACKOFF * (2 ** attempt)
                    logger.warning(
                        "Retryable error (attempt %d/%d), retrying in %.1fs: %s",
                        attempt + 1,
                        MAX_RETRIES,
                        backoff,
                        e,
                    )
                    await asyncio.sleep(backoff)
                    last_error = e
                    continue
                raise

            except httpx.HTTPError as e:
                raise NeloClientError(f"HTTP 요청 실패: {e}")

        assert last_error is not None
        raise last_error

    def _handle_response(
        self, response: httpx.Response
    ) -> dict[str, Any] | list[Any]:
        """Process HTTP response, raising NeloClientError for error statuses."""
        status = response.status_code

        if status == 204:
            return {"status": "success"}

        if status in (401, 403):
            raise NeloClientError(
                "인증 실패. NELO 액세스 키를 확인하세요."
            )

        if status == 404:
            raise NeloClientError(
                "리소스를 찾을 수 없습니다."
            )

        if status == 429:
            raise NeloClientError(
                "Rate limit에 도달했습니다. 잠시 후 다시 시도하세요.",
                retryable=True,
            )

        if status >= 500:
            raise NeloClientError(
                f"NELO API 서버 오류 ({status})",
                retryable=status in _RETRYABLE_STATUS_CODES,
            )

        if status >= 400:
            raise NeloClientError(
                f"요청 오류 ({status}): {response.text[:200]}"
            )

        try:
            return response.json()
        except json.JSONDecodeError:
            raise NeloClientError(
                f"응답을 JSON으로 파싱할 수 없습니다: {response.text[:200]}"
            )


def create_client_from_env() -> NeloClient:
    """Create a NeloClient from environment variables.

    Required:
        NELO_ACCESS_KEY_ID
        NELO_SECRET_ACCESS_KEY
    Optional:
        NELO_BASE_URL (default: https://nelo.navercorp.com)
    """
    access_key_id = os.environ.get("NELO_ACCESS_KEY_ID", "")
    secret_access_key = os.environ.get("NELO_SECRET_ACCESS_KEY", "")

    if not access_key_id or not secret_access_key:
        logger.error(
            "NELO_ACCESS_KEY_ID and NELO_SECRET_ACCESS_KEY environment variables are required."
        )
        sys.exit(1)

    base_url = os.environ.get("NELO_BASE_URL", DEFAULT_BASE_URL)

    return NeloClient(access_key_id, secret_access_key, base_url)

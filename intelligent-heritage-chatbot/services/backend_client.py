"""
HTTP client for communicating with the existing Dharohar Setu / Humsafar FastAPI backend.

No AI logic, database access, or LLM credentials live here — all heritage data
and SHREE AI responses come directly from the FastAPI backend.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

DEFAULT_BACKEND_URL = "https://humsafar-backend-5u74.onrender.com"


class BackendError(Exception):
    """Base exception for backend communication failures."""


class BackendUnavailableError(BackendError):
    """Raised when the backend cannot be reached or times out (e.g. Render cold start)."""


class BackendAPIError(BackendError):
    """Raised when the backend returns a non-2xx HTTP response."""

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"HTTP {status_code}: {detail}")


def get_configured_backend_url() -> str:
    """Return the configured BACKEND_URL without a trailing slash."""
    raw = os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL).strip()
    return (raw or DEFAULT_BACKEND_URL).rstrip("/")


class HeritageBackendClient:
    """Thin, stateless HTTP client for the existing FastAPI heritage backend."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: float = 45.0,
        chat_timeout: float = 60.0,
    ) -> None:
        self.base_url = (base_url or get_configured_backend_url()).rstrip("/")
        self.timeout = timeout
        self.chat_timeout = chat_timeout
        self._session = requests.Session()
        self._session.headers.update({"Accept": "application/json"})

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        effective_timeout = timeout if timeout is not None else self.timeout

        try:
            response = self._session.request(
                method=method,
                url=url,
                params=params,
                json=json_body,
                timeout=effective_timeout,
            )
        except requests.exceptions.Timeout as exc:
            raise BackendUnavailableError(
                f"Request to {url} timed out after {effective_timeout:.0f}s. "
                "If the backend is hosted on Render free tier, it may be waking from a cold start — please retry."
            ) from exc
        except requests.exceptions.ConnectionError as exc:
            raise BackendUnavailableError(
                f"Could not connect to backend at {self.base_url}. "
                "Verify BACKEND_URL and your network connection."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise BackendUnavailableError(f"Network error contacting {url}: {exc}") from exc

        if not response.ok:
            detail = self._extract_error_detail(response)
            raise BackendAPIError(response.status_code, detail)

        try:
            return response.json()
        except ValueError as exc:
            raise BackendAPIError(
                response.status_code,
                f"Backend returned non-JSON response from {path}.",
            ) from exc

    @staticmethod
    def _extract_error_detail(response: requests.Response) -> str:
        try:
            payload = response.json()
            if isinstance(payload, dict) and "detail" in payload:
                return str(payload["detail"])
            return str(payload)
        except ValueError:
            text = response.text.strip()
            return text[:300] if text else response.reason or "Unknown backend error"

    def check_health(self) -> Dict[str, Any]:
        """Verify backend reachability via GET / and GET /health."""
        root_info = self._request("GET", "/", timeout=30.0)
        health_info = self._request("GET", "/health", timeout=15.0)
        return {
            "service": root_info.get("service", "FastAPI Backend"),
            "version": root_info.get("version", "unknown"),
            "assistant": root_info.get("assistant", "SHREE"),
            "status": health_info.get("status", root_info.get("status", "ok")),
        }

    def get_sites(self, all_sites: bool = True) -> List[Dict[str, Any]]:
        """
        Fetch heritage sites from GET /sites.

        Passes all_sites=true so sites outside Haryana (e.g. Delhi) are included.
        """
        params = {"all_sites": "true"} if all_sites else None
        data = self._request("GET", "/sites", params=params)
        if not isinstance(data, list):
            raise BackendAPIError(500, "Expected a list of heritage sites from /sites.")
        return data

    def get_site_detail(self, site_id: int) -> Dict[str, Any]:
        """
        Fetch full site details and associated nodes from GET /sites/{site_id}.

        Returns SiteDetailResponse including full `nodes` (description, images,
        qr_code_value, sequence_order, is_king, avg_rating, rating_count).
        """
        data = self._request("GET", f"/sites/{site_id}")
        if not isinstance(data, dict):
            raise BackendAPIError(500, f"Expected site object from /sites/{site_id}.")
        return data

    def send_chat_message(
        self,
        *,
        site_id: int,
        node_id: Optional[int],
        message: str,
        history: List[Dict[str, str]],
        qr_value: Optional[str] = None,
    ) -> str:
        """
        Send a chat turn to POST /chat/ using the backend's ChatRequest schema.

        Conversation memory is stateless on the server for anonymous sessions, so
        the full node-specific `history` list is sent on every turn.
        """
        payload: Dict[str, Any] = {
            "site_id": site_id,
            "message": message,
            "history": [
                {"role": turn["role"], "content": turn["content"]}
                for turn in history
                if turn.get("role") and turn.get("content")
            ],
        }
        if node_id is not None:
            payload["node_id"] = node_id
        if qr_value:
            payload["qr_value"] = qr_value

        data = self._request(
            "POST",
            "/chat/",
            json_body=payload,
            timeout=self.chat_timeout,
        )
        if not isinstance(data, dict) or "reply" not in data:
            raise BackendAPIError(500, "Backend /chat/ response missing 'reply' field.")
        return str(data["reply"])

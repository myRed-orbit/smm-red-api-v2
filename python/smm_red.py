"""Official-style lightweight Python client for the SMM RED API v2.

Zero external dependencies (Python 3.9+ standard library only).
Docs: https://smm.red/api
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Iterable, Optional, Union


class SmmRedApiError(RuntimeError):
    """Raised when the SMM RED API returns an error payload or HTTP failure."""


class SmmRedClient:
    """Client for https://smm.red/api/v2 (Perfect Panel API v2 compatible)."""

    def __init__(
        self,
        api_key: str,
        endpoint: str = "https://smm.red/api/v2",
        timeout: int = 20,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("api_key must be a non-empty string")
        self.api_key = api_key.strip()
        self.endpoint = endpoint
        self.timeout = timeout

    def request(self, action: str, params: Optional[dict[str, Any]] = None) -> Any:
        payload: dict[str, Any] = {"key": self.api_key, "action": action}
        if params:
            for k, v in params.items():
                if v is not None:
                    payload[k] = v

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.endpoint,
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "smm-red-api-v2-python/1.0",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise SmmRedApiError(f"HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise SmmRedApiError(f"Network error: {exc.reason}") from exc

        parsed = json.loads(raw)
        if isinstance(parsed, dict) and "error" in parsed:
            raise SmmRedApiError(str(parsed["error"]))
        return parsed

    def balance(self) -> dict[str, Any]:
        """Return account balance and currency (USD)."""
        return self.request("balance")

    def services(self) -> list[dict[str, Any]]:
        """Return active services with rates, limits, refill and cancel flags."""
        return self.request("services")

    def stats(
        self,
        service: Optional[int] = None,
        services: Optional[Iterable[int]] = None,
    ) -> list[dict[str, Any]]:
        """Return live start-time, throughput and queue statistics (up to 100 IDs).

        Pass neither argument (both None) to fetch stats for all active services.
        Passing an explicit empty `services=[]` returns [] without calling the API.
        """
        params: dict[str, Any] = {}
        if services is not None:
            ids = [str(int(s)) for s in services]
            if not ids:
                return []
            params["services"] = ",".join(ids)
        elif service is not None:
            params["service"] = int(service)
        return self.request("stats", params)

    def add(
        self,
        service: int,
        link: str,
        quantity: Optional[int] = None,
        *,
        comments: Optional[Union[str, Iterable[str]]] = None,
        answer_number: Optional[int] = None,
        delay: Optional[int] = None,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any]:
        """Create an order (Default, Custom Comments, Poll, or Delayed).

        Pass a unique `idempotency_key` (1-128 chars: A-Za-z0-9._:-) so retries
        never create duplicate orders.
        """
        params: dict[str, Any] = {
            "service": int(service),
            "link": link,
            "quantity": int(quantity) if quantity is not None else None,
            "answer_number": int(answer_number) if answer_number is not None else None,
            "delay": int(delay) if delay is not None else None,
            "idempotency_key": idempotency_key,
        }
        if comments is not None:
            if isinstance(comments, str):
                params["comments"] = comments
            else:
                params["comments"] = "\n".join(str(line) for line in comments)
        return self.request("add", params)

    def status(
        self,
        order: Optional[int] = None,
        orders: Optional[Iterable[int]] = None,
    ) -> dict[str, Any]:
        """Check status for one order or up to 100 comma-separated order IDs."""
        if orders is not None:
            return self.request("status", {"orders": ",".join(str(int(o)) for o in orders)})
        if order is None:
            raise ValueError("Provide either order or orders")
        return self.request("status", {"order": int(order)})

    def refill(
        self,
        order: Optional[int] = None,
        orders: Optional[Iterable[int]] = None,
    ) -> Any:
        """Request refill for one order or up to 100 order IDs."""
        if orders is not None:
            return self.request("refill", {"orders": ",".join(str(int(o)) for o in orders)})
        if order is None:
            raise ValueError("Provide either order or orders")
        return self.request("refill", {"order": int(order)})

    def cancel(
        self,
        order: Optional[int] = None,
        orders: Optional[Iterable[int]] = None,
    ) -> Any:
        """Request cancellation for one order or up to 100 order IDs."""
        if orders is not None:
            return self.request("cancel", {"orders": ",".join(str(int(o)) for o in orders)})
        if order is None:
            raise ValueError("Provide either order or orders")
        return self.request("cancel", {"order": int(order)})

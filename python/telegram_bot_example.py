"""Minimal SMM Reseller Order Processor Pattern (for Telegram bots & panels).

Shows how a Telegram storefront bot safely forwards orders to SMM RED API v2:
- Syncs retail prices from action=services with a configurable markup
- Uses deterministic idempotency_key values so double-taps never duplicate orders
- Polls up to 100 active order IDs in one batch action=status call

Full guide: https://smm.red/guides/telegram-smm-reseller-bot-api
"""

from __future__ import annotations

import os
from decimal import Decimal, ROUND_UP
from typing import Any

from smm_red import SmmRedClient, SmmRedApiError


MARKUP_PERCENT = Decimal("40")  # Example 40% retail markup


def retail_price_per_1000(wholesale_rate: str, markup_percent: Decimal = MARKUP_PERCENT) -> Decimal:
    rate = Decimal(str(wholesale_rate))
    multiplier = Decimal("1") + (markup_percent / Decimal("100"))
    return (rate * multiplier).quantize(Decimal("0.0001"), rounding=ROUND_UP)


def place_bot_order(
    client: SmmRedClient,
    *,
    bot_order_id: str,
    service_id: int,
    link: str,
    quantity: int,
) -> int:
    """Create a provider order safely with an idempotency key tied to your bot order ID."""
    response = client.add(
        service=service_id,
        link=link,
        quantity=quantity,
        idempotency_key=f"tgbot-{bot_order_id}",
    )
    return int(response["order"])


def poll_active_orders(client: SmmRedClient, order_ids: list[int]) -> dict[str, Any]:
    """Check up to 100 orders in a single request and merge results."""
    results: dict[str, Any] = {}
    for start in range(0, len(order_ids), 100):
        batch = order_ids[start : start + 100]
        batch_result = client.status(orders=batch)
        if isinstance(batch_result, dict):
            results.update(batch_result)
    return results


def main() -> None:
    api_key = os.environ.get("SMM_RED_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Set SMM_RED_API_KEY in your environment first.")

    client = SmmRedClient(api_key)
    catalog = client.services()

    print(f"Synced {len(catalog)} active services (sample with +{MARKUP_PERCENT}% markup):")
    for svc in catalog[:5]:
        retail = retail_price_per_1000(svc["rate"])
        print(f"  #{svc['service']} | {svc['name']} | wholesale ${svc['rate']} -> retail ${retail}/1000")


if __name__ == "__main__":
    try:
        main()
    except SmmRedApiError as exc:
        raise SystemExit(f"SMM RED API error: {exc}")

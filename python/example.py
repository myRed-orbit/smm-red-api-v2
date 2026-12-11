"""Quickstart example for the SMM RED API v2 Python client."""

import os
from smm_red import SmmRedClient, SmmRedApiError


def main() -> None:
    api_key = os.environ.get("SMM_RED_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Set SMM_RED_API_KEY in your environment first.")

    client = SmmRedClient(api_key)

    # 1. Check account balance
    bal = client.balance()
    print(f"Balance: {bal['balance']} {bal['currency']}")

    # 2. Fetch active services
    services = client.services()
    print(f"Active services available: {len(services)}")
    for svc in services[:5]:
        print(f"  #{svc['service']} | {svc['name']} | ${svc['rate']}/1000 (min {svc['min']}, max {svc['max']})")

    # 3. Fetch live speed & start-time stats for the first 3 services
    sample_ids = [svc["service"] for svc in services[:3]]
    stats = client.stats(services=sample_ids)
    print(f"Live stats returned for {len(stats)} service(s)")

    # 4. Example: create an idempotent order (commented out to avoid accidental spend)
    # Persist a stable key per business order BEFORE sending so timeout retries
    # reuse the exact same idempotency_key and parameters without double-charging:
    # my_order_id = "2026-0001"
    # idempotency_key = f"order-{my_order_id}"
    # order = client.add(
    #     service=2,
    #     link="https://t.me/example_channel/123",
    #     quantity=100,
    #     idempotency_key=idempotency_key,
    # )
    # print("Created order:", order)
    # print("Status:", client.status(order=order["order"]))


if __name__ == "__main__":
    try:
        main()
    except SmmRedApiError as err:
        raise SystemExit(f"API error: {err}")

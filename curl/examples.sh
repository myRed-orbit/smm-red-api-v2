#!/usr/bin/env bash
# SMM RED API v2 cURL cheat sheet (https://smm.red/api)
# Usage: export SMM_RED_API_KEY="your_api_key_here"

set -euo pipefail
ENDPOINT="https://smm.red/api/v2"
KEY="${SMM_RED_API_KEY:?Set SMM_RED_API_KEY first}"

# 1. Check balance
curl -sS -X POST "$ENDPOINT" \
  -H "Content-Type: application/json" \
  -d "{\"key\":\"$KEY\",\"action\":\"balance\"}"
echo ""

# 2. List active services (capture into a variable to avoid SIGPIPE with pipefail)
SERVICES_JSON="$(curl -sS -X POST "$ENDPOINT" \
  -H "Content-Type: application/json" \
  -d "{\"key\":\"$KEY\",\"action\":\"services\"}")"
printf '%s\n' "${SERVICES_JSON:0:400}"

# 3. Fetch live speed & start-time stats for specific services (up to 100 IDs)
curl -sS -X POST "$ENDPOINT" \
  -H "Content-Type: application/json" \
  -d "{\"key\":\"$KEY\",\"action\":\"stats\",\"services\":\"2,4,23\"}"
echo ""

# 4. Create an idempotent order (uncomment to run)
# curl -sS -X POST "$ENDPOINT" \
#   -H "Content-Type: application/json" \
#   -d "{\"key\":\"$KEY\",\"action\":\"add\",\"service\":2,\"link\":\"https://t.me/example/123\",\"quantity\":100,\"idempotency_key\":\"cli-demo-001\"}"

# 5. Bulk order status (up to 100 order IDs)
# curl -sS -X POST "$ENDPOINT" \
#   -H "Content-Type: application/json" \
#   -d "{\"key\":\"$KEY\",\"action\":\"status\",\"orders\":\"1001,1002\"}"

# 6. Request refill or cancellation
# curl -sS -X POST "$ENDPOINT" \
#   -H "Content-Type: application/json" \
#   -d "{\"key\":\"$KEY\",\"action\":\"refill\",\"order\":1001}"
# curl -sS -X POST "$ENDPOINT" \
#   -H "Content-Type: application/json" \
#   -d "{\"key\":\"$KEY\",\"action\":\"cancel\",\"order\":1001}"

# SMM RED API v2 — SDKs & Integration Examples

Lightweight, zero-dependency client examples for connecting websites, reseller panels, and Telegram bots to the **[SMM RED API v2](https://smm.red/api)** (`POST https://smm.red/api/v2`).

- **API Documentation:** https://smm.red/api
- **Public Service Catalog & Live Start Times:** https://smm.red/services
- **Reseller API Integration Guide:** https://smm.red/guides/smm-panel-api-for-resellers
- **Telegram Reseller Bot Blueprint:** https://smm.red/guides/telegram-smm-reseller-bot-api
- **Partner Program (5%–10% lifetime):** https://smm.red/partners
- **Документация на русском:** https://smm.red/ru/api

## Highlights

- Standard **SMM Panel API v2** JSON/form format (`POST https://smm.red/api/v2`, GET also supported for legacy scripts)
- Built-in **idempotency protection** (`idempotency_key`) so network retries or double-taps never create duplicate orders
- **Live service statistics** (`action=stats`) with real measured start times, throughput, and active queue flags
- **Scheduled start delay** (`delay` in minutes) on `action=add`
- **Bulk requests** up to 100 IDs per call for `status`, `stats`, `refill`, and `cancel`
- Zero third-party dependencies in Python, PHP, and Node.js examples

## Supported Actions

| Action | Required Params | Optional Params | Description |
| --- | --- | --- | --- |
| `balance` | `key` | | Returns account balance and currency (`USD`) |
| `services` | `key` | | Returns active services with rates, min/max, `refill` and `cancel` flags |
| `stats` | `key` | `service` or `services` (up to 100) | Returns live start-time and speed statistics (omit to fetch all active services; passing `[]` in SDK clients returns `[]`) |
| `add` | `key`, `service`, `link`, `quantity` (or `comments`; plus 0-based `answer_number` for `Poll`) | `delay`, `idempotency_key` | Creates an order (`Default`, `Custom Comments`, or `Poll`) |
| `status` | `key`, `order` or `orders` (up to 100) | | Checks order status, net `charge`, `start_count`, and `remains` |
| `refill` | `key`, `order` or `orders` (up to 100) | | Requests refill for eligible orders |
| `cancel` | `key`, `order` or `orders` (up to 100) | | Requests cancellation for eligible orders |

## Repository Layout

```text
python/
  smm_red.py                 # Zero-dependency Python 3.9+ client
  example.py                 # Quickstart script
  telegram_bot_example.py    # Reseller bot markup, idempotency & batch polling pattern
php/
  SmmRedClient.php           # Zero-dependency PHP 8.1+ cURL client
  example.php                # Quickstart script
node/
  smmRedClient.mjs           # Zero-dependency Node.js 18+ ESM client (native fetch)
  example.mjs                # Quickstart script
curl/
  examples.sh                # Copy-paste cURL commands
postman/
  smm-red-api-v2.postman_collection.json
```

## Quick Start

Generate your API key in your [SMM RED account](https://smm.red/api) and export it as an environment variable (never hardcode keys in source code):

```bash
export SMM_RED_API_KEY="your_api_key_here"
```

### Python (3.9+)

```bash
python3 python/example.py
```

```python
import os
from python.smm_red import SmmRedClient

client = SmmRedClient(os.environ["SMM_RED_API_KEY"])
print(client.balance())

# Save a stable key per order so timeout retries never double-charge
order = client.add(
    service=2,
    link="https://t.me/example_channel/123",
    quantity=100,
    idempotency_key="order-2026-0001",
)
print(client.status(order=order["order"]))
```

### PHP (8.1+)

```bash
php php/example.php
```

```php
require 'php/SmmRedClient.php';

$client = new SmmRedClient('YOUR_API_KEY');
$order = $client->add(2, 'https://t.me/example_channel/123', [
    'quantity' => 100,
    'idempotency_key' => 'order-2026-0001',
]);
print_r($client->status((int) $order['order']));
```

### Node.js (18+)

```bash
node node/example.mjs
```

```js
import { SmmRedClient } from './node/smmRedClient.mjs';

const client = new SmmRedClient(process.env.SMM_RED_API_KEY);
const order = await client.add({
  service: 2,
  link: 'https://t.me/example_channel/123',
  quantity: 100,
  idempotencyKey: 'order-2026-0001',
});
console.log(await client.status(order.order));
```

### cURL & Postman

- Run `bash curl/examples.sh` after setting `SMM_RED_API_KEY`.
- Or import `postman/smm-red-api-v2.postman_collection.json` directly into Postman or Insomnia and set the `api_key` collection variable.

## Idempotency Best Practice

Always pass a unique `idempotency_key` (`[A-Za-z0-9._:-]`, 1 to 128 characters) generated from your own order ID when calling `action=add`. If a timeout occurs and your worker retries the exact same request with the same key, SMM RED returns the original `order` ID instead of charging twice.

## License

MIT — see [LICENSE](LICENSE).

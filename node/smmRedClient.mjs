/**
 * Zero-dependency Node.js 18+ client for the SMM RED API v2.
 * Docs: https://smm.red/api
 */
export class SmmRedClient {
  constructor(apiKey, { endpoint = 'https://smm.red/api/v2', timeoutMs = 20000 } = {}) {
    if (!apiKey || !String(apiKey).trim()) {
      throw new Error('apiKey must be a non-empty string');
    }
    this.apiKey = String(apiKey).trim();
    this.endpoint = endpoint;
    this.timeoutMs = timeoutMs;
  }

  async request(action, params = {}) {
    const payload = { key: this.apiKey, action };
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null) payload[k] = v;
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);

    try {
      const res = await fetch(this.endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          'User-Agent': 'smm-red-api-v2-node/1.0',
        },
        body: JSON.stringify(payload),
        signal: controller.signal,
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(`HTTP ${res.status}: ${data?.error ?? res.statusText}`);
      }
      if (data && typeof data === 'object' && !Array.isArray(data) && 'error' in data) {
        throw new Error(String(data.error));
      }
      return data;
    } finally {
      clearTimeout(timer);
    }
  }

  balance() {
    return this.request('balance');
  }

  services() {
    return this.request('services');
  }

  stats(services) {
    if (Array.isArray(services)) {
      if (services.length === 0) return Promise.resolve([]);
      return this.request('stats', { services: services.join(',') });
    }
    if (services !== undefined && services !== null) {
      return this.request('stats', { service: Number(services) });
    }
    return this.request('stats');
  }

  add({ service, link, quantity, comments, answerNumber, delay, idempotencyKey }) {
    return this.request('add', {
      service: Number(service),
      link,
      quantity: quantity !== undefined ? Number(quantity) : undefined,
      comments: Array.isArray(comments) ? comments.join('\n') : comments,
      answer_number: answerNumber !== undefined ? Number(answerNumber) : undefined,
      delay: delay !== undefined ? Number(delay) : undefined,
      idempotency_key: idempotencyKey,
    });
  }

  status(orderOrList) {
    return Array.isArray(orderOrList)
      ? this.request('status', { orders: orderOrList.join(',') })
      : this.request('status', { order: Number(orderOrList) });
  }

  refill(orderOrList) {
    return Array.isArray(orderOrList)
      ? this.request('refill', { orders: orderOrList.join(',') })
      : this.request('refill', { order: Number(orderOrList) });
  }

  cancel(orderOrList) {
    return Array.isArray(orderOrList)
      ? this.request('cancel', { orders: orderOrList.join(',') })
      : this.request('cancel', { order: Number(orderOrList) });
  }
}

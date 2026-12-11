<?php

declare(strict_types=1);

/**
 * Lightweight PHP 8.1+ client for the SMM RED API v2.
 * Docs: https://smm.red/api
 */
final class SmmRedClient
{
    public function __construct(
        private readonly string $apiKey,
        private readonly string $endpoint = 'https://smm.red/api/v2',
        private readonly int $timeout = 20,
    ) {
        if (trim($this->apiKey) === '') {
            throw new InvalidArgumentException('API key must not be empty.');
        }
    }

    /** @param array<string, mixed> $params */
    public function request(string $action, array $params = []): array
    {
        $payload = array_filter(
            array_merge(['key' => $this->apiKey, 'action' => $action], $params),
            static fn ($v) => $v !== null,
        );

        $ch = curl_init($this->endpoint);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_HTTPHEADER => [
                'Content-Type: application/json',
                'Accept: application/json',
                'User-Agent: smm-red-api-v2-php/1.0',
            ],
            CURLOPT_POSTFIELDS => json_encode($payload, JSON_THROW_ON_ERROR),
        ]);

        $raw = curl_exec($ch);
        $httpCode = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $curlError = curl_error($ch);
        curl_close($ch);

        if ($raw === false) {
            throw new RuntimeException('cURL error: ' . $curlError);
        }

        $decoded = json_decode($raw, true);
        if ($httpCode < 200 || $httpCode >= 300) {
            $detail = is_array($decoded)
                ? (string) ($decoded['error'] ?? $decoded['message'] ?? $raw)
                : $raw;
            throw new RuntimeException("HTTP {$httpCode}: " . trim($detail));
        }

        if (! is_array($decoded)) {
            throw new RuntimeException('Invalid JSON response from API (HTTP ' . $httpCode . ').');
        }
        if (isset($decoded['error'])) {
            throw new RuntimeException((string) $decoded['error']);
        }

        return $decoded;
    }

    public function balance(): array
    {
        return $this->request('balance');
    }

    public function services(): array
    {
        return $this->request('services');
    }

    /**
     * Pass null to fetch stats for all active services; passing [] returns [] immediately.
     *
     * @param int|list<int>|null $services
     */
    public function stats(int|array|null $services = null): array
    {
        $params = [];
        if (is_array($services)) {
            if ($services === []) {
                return [];
            }
            $params['services'] = implode(',', array_map('intval', $services));
        } elseif (is_int($services)) {
            $params['service'] = $services;
        }

        return $this->request('stats', $params);
    }

    /**
     * @param array{
     *   quantity?: int,
     *   comments?: string|list<string>,
     *   answer_number?: int,
     *   delay?: int,
     *   idempotency_key?: string
     * } $options
     */
    public function add(int $service, string $link, array $options = []): array
    {
        if (isset($options['comments']) && is_array($options['comments'])) {
            $options['comments'] = implode("\n", $options['comments']);
        }

        return $this->request('add', array_merge([
            'service' => $service,
            'link' => $link,
        ], $options));
    }

    /** @param int|list<int> $orders */
    public function status(int|array $orders): array
    {
        return is_array($orders)
            ? $this->request('status', ['orders' => implode(',', array_map('intval', $orders))])
            : $this->request('status', ['order' => $orders]);
    }

    /** @param int|list<int> $orders */
    public function refill(int|array $orders): array
    {
        return is_array($orders)
            ? $this->request('refill', ['orders' => implode(',', array_map('intval', $orders))])
            : $this->request('refill', ['order' => $orders]);
    }

    /** @param int|list<int> $orders */
    public function cancel(int|array $orders): array
    {
        return is_array($orders)
            ? $this->request('cancel', ['orders' => implode(',', array_map('intval', $orders))])
            : $this->request('cancel', ['order' => $orders]);
    }
}

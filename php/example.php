<?php

declare(strict_types=1);

require __DIR__ . '/SmmRedClient.php';

$apiKey = getenv('SMM_RED_API_KEY') ?: '';
if ($apiKey === '') {
    fwrite(STDERR, "Set SMM_RED_API_KEY in your environment first.\n");
    exit(1);
}

$client = new SmmRedClient($apiKey);

$balance = $client->balance();
echo "Balance: {$balance['balance']} {$balance['currency']}\n";

$services = $client->services();
echo 'Active services: ' . count($services) . "\n";

// Example idempotent order creation (uncomment to place a real order):
// Persist a deterministic key per business order BEFORE calling add() so retries
// after a network timeout reuse the exact same idempotency_key and parameters:
// $myOrderId = '2026-0001';
// $idempotencyKey = 'order-' . $myOrderId;
// $order = $client->add(2, 'https://t.me/example_channel/123', [
//     'quantity' => 100,
//     'idempotency_key' => $idempotencyKey,
// ]);
// print_r($client->status((int) $order['order']));

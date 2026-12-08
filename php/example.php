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
// $order = $client->add(1, 'https://t.me/example_channel/123', [
//     'quantity' => 100,
//     'idempotency_key' => 'order-' . bin2hex(random_bytes(8)),
// ]);
// print_r($client->status((int) $order['order']));

<?php
declare(strict_types=1);
function createPayment(string $path, array $body): array {
    if (!in_array($path, ['payment/create', 'payment/create-from-toman', 'card-to-card/invoices'], true)) throw new InvalidArgumentException('Unsupported operation');
    $local = 'http://127.0.0.1:8765/api/v1/';
    $live = getenv('BITPAL_LIVE') === '1';
    $key = $live ? getenv('BITPAL_API_KEY') : 'example-only';
    if (!$key) throw new RuntimeException('BITPAL_API_KEY required');
    $ch = curl_init(($live ? 'https://bitpal.pro/api/v1/' : $local) . $path);
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => json_encode($body, JSON_THROW_ON_ERROR), CURLOPT_HTTPHEADER => ['X-API-KEY: '.$key, 'Content-Type: application/json', 'Accept: application/json'], CURLOPT_FOLLOWLOCATION => false, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 15]);
    $raw = curl_exec($ch);
    $status = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    if ($raw === false || $status < 200 || $status >= 300) throw new RuntimeException('API HTTP '.$status);
    return json_decode($raw, true, flags: JSON_THROW_ON_ERROR);
}
$live = getenv('BITPAL_LIVE') === '1';
$input = $live ? getenv('BITPAL_REQUESTS_FILE') : __DIR__.'/fixtures.json';
if (!$input || !is_readable($input)) throw new RuntimeException('An explicit BITPAL_REQUESTS_FILE is required for live requests');
foreach (json_decode(file_get_contents($input), true, flags: JSON_THROW_ON_ERROR) as $f) {
    $result = createPayment($f['path'], $f['body']);
    echo $f['path'], ': ', isset($result['checkoutPath']) || isset($result['payment_url']) ? "response received\n" : "inspect response structure\n";
}

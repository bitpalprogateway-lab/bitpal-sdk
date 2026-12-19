<?php
declare(strict_types=1);
use Illuminate\Support\Facades\Http;
// Reuse the request bodies in fixtures.json. Configure secrets on the server.
// Call this function inside your checkout flow after persisting the local order.
function bitPalCreate(string $path, array $body): array {
    if (!in_array($path, ['payment/create', 'payment/create-from-toman', 'card-to-card/invoices'], true)) {
        throw new InvalidArgumentException('Unsupported operation');
    }
    $key = config('services.bitpal.key');
    if (!is_string($key) || $key === '') throw new RuntimeException('Missing BitPal key');
    return Http::baseUrl('https://bitpal.pro/api/v1/')
        ->acceptJson()->withHeaders(['X-API-KEY' => $key])
        ->withoutRedirecting()->timeout(15)->post($path, $body)->throw()->json();
}

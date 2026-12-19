<?php
declare(strict_types=1);
namespace BitPal\Sdk;

final class Client
{
    private const BASE = 'https://bitpal.pro/api/v1/';
    private \Closure $transport;

    /** Transport receives method, fixed-origin URL, headers, and JSON body; returns [HTTP status, raw body]. */
    public function __construct(private string $apiKey, ?callable $transport = null)
    {
        if (trim($apiKey) === '' || preg_match('/[\x00-\x20\x7f]/', $apiKey)) {
            throw new \InvalidArgumentException('A valid server-side BitPal API key is required.');
        }
        $this->transport = $transport ? \Closure::fromCallable($transport) : self::curl(...);
    }

    public function createTether(array $payload): array { return $this->request('POST', 'payment/create', $payload); }
    public function createTetherFromToman(array $payload): array { return $this->request('POST', 'payment/create-from-toman', $payload); }
    public function createCardInvoice(array $payload): array { return $this->request('POST', 'card-to-card/invoices', $payload); }

    public function tetherStatus(string $id): array
    {
        if (!preg_match('/\A[A-Za-z0-9_-]{1,64}\z/', $id)) throw new \InvalidArgumentException('Invalid payment ID.');
        return $this->request('GET', 'payments/'.$id);
    }

    public function cardStatus(int|string $id): array
    {
        if (!preg_match('/\A[1-9][0-9]{0,18}\z/', (string)$id)) throw new \InvalidArgumentException('Invalid invoice ID.');
        return $this->request('GET', 'card-to-card/invoices/'.$id);
    }

    private function request(string $method, string $path, ?array $payload = null): array
    {
        [$status, $raw] = ($this->transport)($method, self::BASE.$path, [
            'X-API-KEY' => $this->apiKey, 'Accept' => 'application/json', 'Content-Type' => 'application/json',
        ], $payload === null ? null : json_encode($payload, JSON_THROW_ON_ERROR));
        if ($status < 200 || $status >= 300) throw new \RuntimeException("BitPal HTTP status: $status", $status);
        $result = json_decode($raw, true, 64, JSON_THROW_ON_ERROR | JSON_BIGINT_AS_STRING);
        if (!is_array($result) || !str_starts_with(ltrim($raw), '{')) throw new \UnexpectedValueException('Expected a BitPal JSON object.');
        return $result;
    }

    private static function curl(string $method, string $url, array $headers, ?string $body): array
    {
        $curl = curl_init($url);
        curl_setopt_array($curl, [
            CURLOPT_CUSTOMREQUEST => $method, CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => false,
            CURLOPT_CONNECTTIMEOUT => 5, CURLOPT_TIMEOUT => 15, CURLOPT_PROTOCOLS => CURLPROTO_HTTPS,
            CURLOPT_HTTPHEADER => array_map(static fn ($n, $v) => "$n: $v", array_keys($headers), array_values($headers)),
        ]);
        if ($body !== null) curl_setopt($curl, CURLOPT_POSTFIELDS, $body);
        try {
            $raw = curl_exec($curl);
            if ($raw === false) throw new \RuntimeException('BitPal transport failed; verify status before retrying.');
            return [curl_getinfo($curl, CURLINFO_RESPONSE_CODE), $raw];
        } finally { curl_close($curl); }
    }
}

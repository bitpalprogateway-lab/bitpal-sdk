<?php
declare(strict_types=1);
namespace BitPal\Framework;

use Illuminate\Http\Client\Factory;

final class LaravelTransport
{
    public function __construct(private Factory $http) {}

    public function __invoke(string $method, string $url, array $headers, ?string $body): array
    {
        $request = $this->http->withHeaders($headers)->withoutRedirecting()->connectTimeout(5)->timeout(15);
        if ($body !== null) $request = $request->withBody($body, 'application/json');
        $response = $request->send($method, $url);
        return [$response->status(), $response->body()];
    }
}

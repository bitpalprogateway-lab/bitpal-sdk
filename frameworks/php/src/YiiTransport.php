<?php
declare(strict_types=1);
namespace BitPal\Framework;

use yii\httpclient\Client;
use yii\httpclient\CurlTransport;

final class YiiTransport
{
    private Client $http;

    public function __construct(?Client $http = null)
    {
        $this->http = $http ?? new Client(['transport' => CurlTransport::class]);
    }

    public function __invoke(string $method, string $url, array $headers, ?string $body): array
    {
        $request = $this->http->createRequest()->setMethod($method)->setUrl($url)->setHeaders($headers)->setOptions([
            'timeout' => 15, 'followLocation' => false,
        ]);
        if ($body !== null) $request->setContent($body);
        $response = $request->send();
        return [(int)$response->getStatusCode(), $response->getContent()];
    }
}

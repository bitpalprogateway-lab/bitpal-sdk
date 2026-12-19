<?php
declare(strict_types=1);
require __DIR__.'/../src/Client.php';
use BitPal\Sdk\Client;
$calls = [];
$sdk = new Client('fake-local', function ($m, $u, $h, $b) use (&$calls) {
    $calls[] = [$m, $u, $h['X-API-KEY'], $b];
    return [$m === 'GET' ? 200 : 201, '{"data":{"status":"fixture"}}'];
});
function check(bool $ok): void { if (!$ok) throw new RuntimeException('Assertion failed'); }
$sdk->createTether(['amount' => 12]);
$sdk->createTetherFromToman(['amount_toman' => 123]);
$sdk->createCardInvoice(['amountToman' => 123]);
$sdk->tetherStatus('PAY_abc');
$sdk->cardStatus('42');
$base = 'https://bitpal.pro/api/v1/';
check(array_column($calls, 0) === ['POST','POST','POST','GET','GET']);
check(array_column($calls, 1) === array_map(fn ($p) => $base.$p, ['payment/create','payment/create-from-toman','card-to-card/invoices','payments/PAY_abc','card-to-card/invoices/42']));
check(array_column($calls, 2) === array_fill(0, 5, 'fake-local'));
check($calls[1][3] === '{"amount_toman":123}' && $calls[4][3] === null);
try { $sdk->tetherStatus('../bad'); throw new LogicException('Invalid ID accepted'); } catch (InvalidArgumentException) {}
try { (new Client('fake-local', fn () => [302,''] ))->cardStatus(42); throw new LogicException('Redirect accepted'); } catch (RuntimeException $e) { check($e->getCode() === 302); }
check(count($calls) === 5);
echo "PHP SDK: 5 routes, body, API-key header and rejection paths passed.\n";

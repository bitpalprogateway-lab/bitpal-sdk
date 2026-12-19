# راه‌اندازی BitPal در Laravel و Yii2

> برای پروژهٔ جدید از [بستهٔ مستقل BitPal PHP](https://github.com/bitpalprogateway-lab/bitpal-php) استفاده کنید. این صفحه مرجع نسخهٔ قبلی در مخزن چندزبانه است.

ابتدا [SDK و روش نصب Composer](../../sdk/php/README.md) را ببینید. پیش از ساخت پرداخت، مالکیت سفارش را از کاربر احرازشده بررسی کنید؛ مبلغ و شناسه را از سفارش خودتان بگیرید، نه از درخواست مرورگر.

## Laravel

آداپتور Laravel از HTTP Client خود فریم‌ورک (`Illuminate\Http\Client\Factory`) استفاده می‌کند.

کلید را در بخش `bitpal` در فایل `config/services.php` با `['key' => env('BITPAL_API_KEY')]` تعریف کنید. در `register()` سرویس‌پراوایدر برنامه:

```php
$this->app->singleton(\BitPal\Sdk\Client::class, function ($app) {
    return new \BitPal\Sdk\Client(
        (string) config('services.bitpal.key'),
        new \BitPal\Framework\LaravelTransport($app->make(\Illuminate\Http\Client\Factory::class)),
    );
});
```

برای آزمون برنامه می‌توانید از [Http::fake](https://laravel.com/docs/http-client#testing) و `Http::preventStrayRequests()` استفاده کنید. کلاس SDK را در سرویس پرداخت تزریق کنید. مثال:

```php
$result = $bitpal->createTetherFromToman([
    'order_id' => $orderReference,
    'amount_toman' => $validatedOrderToman,
    'network' => 'BEP20',
]);
```

## Yii2

در پروژهٔ Yii2، `composer require yiisoft/yii2-httpclient` را هم اجرا کنید. در bootstrap برنامهٔ خود، پس از بارگذاری Yii:

```php
Yii::$container->setSingleton(\BitPal\Sdk\Client::class, static function () {
    return new \BitPal\Sdk\Client(
        (string) getenv('BITPAL_API_KEY'),
        new \BitPal\Framework\YiiTransport(),
    );
});
```

SDK را در سرویس سفارش تزریق کنید. برای صدور کارت‌به‌کارت:

```php
$result = $bitpal->createCardInvoice([
    'orderId' => $orderReference,
    'deviceId' => $trustedMerchantDeviceId,
    'amountToman' => $validatedOrderToman,
]);
```

هر دو مثال فاکتور می‌سازند، نه پرداخت موفق. پاسخ را با سفارش ذخیره کنید و پس از دریافت اعلان، [امضا و وضعیت را تطبیق دهید](../../docs/webhooks.md). این فایل‌ها مسیر HTTP عمومی یا تکمیل خودکار سفارش ایجاد نمی‌کنند.

[مرجع گزینه‌های HTTP Client در Yii2](https://www.yiiframework.com/extension/yiisoft/yii2-httpclient/doc/guide/2.0/en/usage-request-options)

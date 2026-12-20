# SDK و اتصال به فریم‌ورک‌ها

[صفحهٔ اصلی](../README.md) · [مرجع API](api.md) · [وب‌هوک و تأیید پرداخت](webhooks.md)

کلاینت‌ها ساخت فاکتور تتر، ساخت تتر از تومان، ساخت فاکتور بانکی و استعلام تکی هر دو سرویس را از بک‌اند در اختیار شما می‌گذارند. اتصال فریم‌ورک برای تزریق کلاینت به کد فروشگاه است، نه یک مسیر عمومی که مبلغ را از مرورگر قبول کند. مبلغ، فروشگاه و شناسهٔ سفارش را از دادهٔ معتبر سمت سرور بخوانید.

| محیط | هسته و نمونه |
| --- | --- |
| PHP 8.1+ | [پکیج مستقل BitPal PHP و راهنمای نصب](https://github.com/bitpalprogateway-lab/bitpal-php) |
| Laravel و Yii2 | [راهنمای DI، تنظیمات و آداپتورها](../frameworks/php/README.md) |
| Python | [کلاینت و آزمون‌های Python](../sdk/python/README.md) |
| FastAPI و Django | [نمونهٔ سرویس سمت سرور](../frameworks/python/README.md) |
| Node.js | [کلاینت قابل نصب از سورس](../sdk/node/client.mjs) |
| Express و Next.js | [گیرندهٔ وب‌هوک Express و اتصال Server-only برای Next.js](../frameworks/node/README.md) |
| Rust و Axum | [کلاینت Rust](../sdk/rust/README.md) · [نمونهٔ Axum](../frameworks/rust/README.md) |
| Go، Java و TypeScript | [نمونه‌های اجرا و تعریف نوع‌ها](../examples/README.md) |
| .NET 8 / ASP.NET Core | [SDK سمت سرور و برنامهٔ آزمون](../examples/dotnet/README.md) |
| Flutter و Android/Kotlin | [نمونهٔ موبایل، بدون کلید API در اپ](../examples/mobile/README.md) |

## نصب PHP از Packagist

برای پروژهٔ جدید، نسخهٔ مستقل PHP را نصب کنید. پیش‌نیاز: PHP 8.1 یا بالاتر، Composer 2 و افزونه‌های PHP `curl` و `json`.

~~~sh
composer require bitpalprogateway-lab/bitpal-php:^1.0
~~~

[صفحهٔ پکیج](https://packagist.org/packages/bitpalprogateway-lab/bitpal-php) · [اتصال Laravel، Symfony، Yii2 و PSR-18](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/frameworks.md)

## فقط برای توسعهٔ نسخهٔ قدیمی در همین هاب (محلی یا GitHub)

اگر مخزن را از قبل کلون کرده‌اید، این دستورها را در **پروژهٔ مصرف‌کننده** اجرا کنید و اولین مسیر را با پوشهٔ کلون‌شدهٔ خودتان جایگزین کنید:

~~~sh
composer config repositories.bitpal path /path/to/bitpal-sdk
composer require bitpalprogateway-lab/bitpal-sdk:dev-main
~~~

برای نصب نسخهٔ شماره‌دار مستقیم از GitHub، می‌توانید به‌جای آن از مخزن VCS استفاده کنید:

~~~sh
composer config repositories.bitpal vcs https://github.com/bitpalprogateway-lab/bitpal-sdk
composer require bitpalprogateway-lab/bitpal-sdk:^0.1
~~~

مسیر محلی بالا به شاخهٔ توسعه اشاره می‌کند؛ برای محیط عملیاتی فایل composer.lock پروژه را ثبت کنید تا همان نسخه نصب شود و ارتقا را جداگانه تست کنید. SDK جاوااسکریپت و TypeScript از [npm](https://www.npmjs.com/package/@dehnavi/bitpal-sdk) با دستور `npm install @dehnavi/bitpal-sdk` قابل نصب است. بستهٔ Python از [PyPI](https://pypi.org/project/bitpal-sdk/) با دستور `pip install bitpal-sdk` در دسترس است. بستهٔ Rust از [crates.io](https://crates.io/crates/bitpal-client) با دستور `cargo add bitpal-client` در دسترس است.

### نمونهٔ استفاده

~~~php
use BitPal\Sdk\Client;

// این ورودی‌ها باید از سفارش احرازشده و ذخیره‌شدهٔ پروژه بیایند.
$bitpal = new Client((string) getenv('BITPAL_API_KEY'));
$result = $bitpal->createTetherFromToman([
    'order_id' => $storedOrderId,
    'amount_toman' => $storedAmountToman,
    'network' => 'BEP20',
]);
~~~

این نتیجه فقط ساخت فاکتور است. برای تحویل کالا یا ثبت مالی، مسیر [تأیید پرداخت](webhooks.md) را اجرا کنید. خطای شبکه را به‌عنوان ناموفق بودن قطعی پرداخت تفسیر نکنید و درخواست ساخت را کورکورانه تکرار نکنید.

## چه چیزی اینجا آزموده شده؟

- **Composer/PHP:** نصب در پروژهٔ خالی، autoload و پنج عملیات با پاسخ ساختگی. اجرای مستقل کل Laravel یا Yii2 به نصب وابستگی‌های فریم‌ورک خودتان نیاز دارد.
- **Python:** آزمون کلاینت و سیم‌کشی FastAPI و Django با transport یا وابستگی ساختگی؛ سرور واقعی این دو فریم‌ورک اجرا نشده است.
- **Node.js:** پنج مسیر و خطاهای کلاینت با fetch ساختگی؛ نمونه‌های Express و Next.js بررسی نحوی شده‌اند.
- **Rust/Axum:** نمونه و آزمون mock موجود است. وضعیت ساخت را در محیط Rust خودتان با cargo test و cargo check تأیید کنید.
- هیچ‌کدام از این آزمون‌ها به ساخت پرداخت واقعی روی بیت‌پل متکی نیستند.

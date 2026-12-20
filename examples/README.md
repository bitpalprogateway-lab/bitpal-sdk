# نمونه‌های اتصال بیت‌پل

## PHP: نصب بستهٔ رسمی با Composer

برای PHP خام، Laravel، Symfony و Yii2 از **BitPal PHP SDK** استفاده کنید. پیش‌نیاز: PHP 8.1 یا بالاتر، Composer 2 و افزونه‌های `curl` و `json`.

~~~bash
composer require bitpalprogateway-lab/bitpal-php:^1.0
~~~

[Packagist](https://packagist.org/packages/bitpalprogateway-lab/bitpal-php) · [اتصال فریم‌ورک‌ها](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/frameworks.md) · [ساخت و استعلام سه نوع پرداخت](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/payments.md) · [اعتبارسنجی وب‌هوک](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/webhooks.md)

## نصب SDKهای رسمی چندزبانه

| زبان | دستور نصب | راهنما |
| --- | --- | --- |
| Node.js و TypeScript | `npm install @dehnavi/bitpal-sdk` | [npm](https://www.npmjs.com/package/@dehnavi/bitpal-sdk) |
| Python | `python -m pip install bitpal-sdk` | [PyPI](https://pypi.org/project/bitpal-sdk/) · [SDK](../sdk/python/README.md) · [FastAPI و Django](../frameworks/python/README.md) |
| Rust | `cargo add bitpal-client` | [crates.io](https://crates.io/crates/bitpal-client) · [SDK](../sdk/rust/README.md) · [Axum](../frameworks/rust/README.md) |
| Go | `go get github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0` | [pkg.go.dev](https://pkg.go.dev/github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0) · [SDK و net/http](../sdk/go/README.md) |
| C# و ASP.NET Core | `dotnet add package BitPal.Sdk --version 1.0.0` | [NuGet](https://www.nuget.org/packages/BitPal.Sdk/1.0.0) · [SDK](../sdk/dotnet/README.md) |
| Dart / Flutter | `dart pub add bitpal_checkout` یا `flutter pub add bitpal_checkout` | [pub.dev](https://pub.dev/packages/bitpal_checkout) · [checkout](../sdk/dart/README.md) |

## نمونه‌های آفلاین (بدون نصب SDK)

از این پوشه، در یک ترمینال `python3 mock.py` را اجرا کنید. در ترمینال دوم یکی از دستورهای زیر را اجرا کنید. نمونه‌ها ساخت فاکتور بانکی، صدور مستقیم تتر و صدور تتر از تومان را روی Mock محلی نشان می‌دهند. این محیط، سندباکس رسمی بیت‌پل یا آزمون پرداخت واقعی نیست.

| زبان یا فریم‌ورک | اجرا یا کاربرد |
| --- | --- |
| PHP 8+ (با cURL) | `php php.php` |
| Laravel | [نمونهٔ HTTP Client](laravel.php) در بک‌اند فروشگاه؛ برای آزمون از `Http::fake()` استفاده کنید. |
| Node.js 18+ | `node node.mjs` |
| TypeScript | [تعریف نوع درخواست و پاسخ](types.ts) برای استفاده کنار نمونهٔ خام Node.js؛ SDK رسمی از npm نصب می‌شود. |
| Python 3 | `python3 python.py` |
| Go | `go run go.go` |
| Java 17+ | `java Example.java` (فقط Mock محلی) |

`laravel.php` نمونهٔ فراخوانی از بک‌اند لاراول است: کلید را از متغیر محیطی در `config/services.php` بخوانید؛ برای تست از `Http::fake()` استفاده کنید. `types.ts` قراردادهای مورد استفاده در نمونه‌ها را همراه دارد.

داده‌های fixtures ساختگی‌اند. برای اتصال واقعی، شناسهٔ سفارش یکتا و دادهٔ واقعی فروشگاه، دستگاه و مبلغ را از بک‌اند خودتان جایگزین کنید. حالت واقعی در اسکریپت‌های خط فرمان تنها با `BITPAL_LIVE=1`، `BITPAL_API_KEY` و مسیر یک فایل خصوصی `BITPAL_REQUESTS_FILE` فعال می‌شود؛ نتایج آزمایشی را با کلید واقعی اجرا نکنید. کلید را در مرورگر، مخزن یا خروجی برنامه قرار ندهید. پاسخ ساخت فاکتور، حتی HTTP 201، اثبات پرداخت نیست. نتیجهٔ نامعلوم را کورکورانه دوباره ارسال نکنید؛ ابتدا وضعیت را بررسی کنید.

[قرارداد کامل API، استعلام و وب‌هوک](https://bitpal.pro/docs)

## نمونه‌های بیشتر

- [ASP.NET Core و .NET 8](dotnet/README.md): کلاینت سمت سرور و آزمون با transport ساختگی.
- [Flutter و Android/Kotlin](mobile/README.md): دریافت لینک فاکتور از سرور فروشگاه و باز کردن checkout؛ بدون کلید پذیرنده در اپ.
- [مرجع فریم‌ورک‌ها و Composer](../docs/frameworks.md): Laravel، Yii2، Python، Rust و یکپارچه‌سازی سمت سرور JavaScript.
- [Mock کامل HTTP](../sandbox/README.md): صدور، استعلام و خروجی وب‌هوک بدون پول. با مثال‌های ثابت این پوشه فرق دارد.

SDKهای اصلی .NET و Dart با دادهٔ ساختگی آزمون شده‌اند؛ اجرای کامل اپ Flutter و نمونهٔ Android/Kotlin در محیط واقعی تأیید نشده است.

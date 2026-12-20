<div dir="rtl">

![بیت‌پل | کیت اتصال پرداخت](assets/bitpal-sdk.svg)

# درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت بیت‌پل

**BitPal SDK · ۷ پکیج منتشرشده · راهنمای فارسی**

از بک‌اند فروشگاه، فاکتور **کارت‌به‌کارت، شبا یا تتر (USDT)** بسازید، مشتری را به صفحهٔ پرداخت بیت‌پل بفرستید و وضعیت سفارش را پس از تأیید پرداخت به‌روز کنید.

**[آزمایش بدون پول](sandbox/README.md)** · **[مستندات API](https://bitpal.pro/docs)** · **[نمونه‌کدها](examples/README.md)** · **[ثبت‌نام پذیرنده](https://bitpal.pro/register)**

## برای بک‌اند نصب کنید

| زبان | دستور نصب | راهنما |
| --- | --- | --- |
| PHP <br> PHP 8.1+ | `composer require bitpalprogateway-lab/bitpal-php:^1.0` | [Packagist](https://packagist.org/packages/bitpalprogateway-lab/bitpal-php) · [Laravel، Symfony و Yii2](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/frameworks.md) |
| Node.js / TypeScript <br> Node.js 22+ | `npm install @dehnavi/bitpal-sdk` | [npm](https://www.npmjs.com/package/@dehnavi/bitpal-sdk) · [نمونهٔ Express و Next.js](frameworks/node/README.md) |
| Python <br> Python 3.9+ | `python -m pip install bitpal-sdk` | [PyPI](https://pypi.org/project/bitpal-sdk/) · [راهنما](sdk/python/README.md) |
| Rust <br> stable | `cargo add bitpal-client` | [crates.io](https://crates.io/crates/bitpal-client) · [راهنما](sdk/rust/README.md) |
| Go <br> Go 1.22+ | `go get github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0` | [pkg.go.dev](https://pkg.go.dev/github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0) · [راهنما](sdk/go/README.md) |
| .NET <br> .NET 8+ | `dotnet add package BitPal.Sdk --version 1.0.0` | [NuGet](https://www.nuget.org/packages/BitPal.Sdk/1.0.0) · [راهنما](sdk/dotnet/README.md) |

[Java / Kotlin](sdk/java/README.md) در مخزن موجود است، اما بستهٔ `pro.bitpal:bitpal-sdk` تا تأیید مالکیت فضای نام روی Maven Central منتشر نشده است.

## برای اپ موبایل

پیش‌نیاز: Dart 3.3 یا بالاتر (کمتر از 4.0). برای **Flutter** از `flutter pub add bitpal_checkout` و برای **Dart** از `dart pub add bitpal_checkout` استفاده کنید. [pub.dev](https://pub.dev/packages/bitpal_checkout) · [راهنمای checkout](sdk/dart/README.md)

این بسته لینک پرداخت را از **بک‌اند خودتان** می‌گیرد. ساخت فاکتور و تأیید پرداخت روی سرور انجام می‌شود؛ کلید API و رمز وب‌هوک را در اپ یا مرورگر قرار ندهید.

## مسیر پرداخت را راه بیندازید

1. **بدون انتقال پول تست کنید:** [شبیه‌ساز آنلاین](https://bitpal.pro/payment-simulator.html) رفتار درخواست، پاسخ و وب‌هوک را نشان می‌دهد. [Mock محلی](sandbox/README.md) برای آزمایش اتصال HTTP برنامهٔ خودتان است.
2. **فاکتور بسازید:** بعد از [ثبت‌نام و احراز هویت](https://bitpal.pro/register)، مرجع یکتای سفارش را ذخیره کنید و طبق راهنمای [کارت‌به‌کارت و شبا](docs/card-to-card.md) یا [تتر و تبدیل تومان به تتر](docs/tether.md)، مشتری را به لینک میزبانی‌شده هدایت کنید.
3. **پرداخت را تأیید کنید:** دامنه را با TXT تأیید کنید و وب‌هوک HTTPS را در پنل ثبت کنید. پاسخ `201` یا بازگشت مرورگر نشانهٔ پرداخت نیست. امضا، شناسه و مبلغ را با سفارش ذخیره‌شده تطبیق دهید و فقط یک بار سفارش را تکمیل کنید. [راهنمای وب‌هوک](docs/webhooks.md)

**بیشتر:** [مرجع API و خطاها](docs/api.md) · [نمونهٔ درخواست و پاسخ](docs/api-examples.md) · [نمونه‌های فریم‌ورک](docs/frameworks.md) · [افزونه‌های ووکامرس، WHMCS و وردپرس](docs/integrations.md) · [پرسش‌های متداول](docs/merchant-faq.md) · [تعرفه‌ها](https://bitpal.pro/fees)

[ورود به پنل](https://bitpal.pro/login) · [پشتیبانی بیت‌پل](https://bitpal.pro/contact). کلیدها، شمارهٔ کارت و متن پیامک را در Issue یا Log منتشر نکنید.

</div>

![BitPal SDK: راهنمای اتصال کارت‌به‌کارت و تتر](assets/bitpal-sdk.svg)

# درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت بیت‌پل

**بیت‌پل** برای فروشگاه‌ها و سامانه‌های اختصاصی لینک پرداخت کارت‌به‌کارت، شبا و تتر (USDT) صادر می‌کند. مشتری از صفحهٔ میزبانی‌شده پرداخت می‌کند و سرور فروشگاه بعد از اعلان امضاشده و تطبیق وضعیت، سفارش را تکمیل می‌کند. این مخزن راهنمای عملی API، کد قابل اجرا، افزونه‌های آماده و ابزار تست بدون انتقال پول را کنار هم قرار می‌دهد.

[وب‌سایت بیت‌پل](https://bitpal.pro/) · [ثبت‌نام پذیرنده](https://bitpal.pro/register) · [ورود به بیت‌پل](https://bitpal.pro/login) · [مستندات رسمی API](https://bitpal.pro/docs) · [تعرفه‌ها](https://bitpal.pro/fees)

## اول بدون پول امتحان کنید

[شبیه‌ساز داخل سایت](https://bitpal.pro/payment-simulator.html) برای دیدن درخواست، پاسخ و وب‌هوک نمونه است. [Mock محلی SDK](sandbox/README.md) برای تست HTTP واقعیِ برنامهٔ خودتان روی 127.0.0.1 است، بدون اتصال به API زنده یا بانک.

## کدام مسیر برای شماست؟

| مسیر | چه زمانی استفاده کنیم؟ | راهنما |
| --- | --- | --- |
| کارت‌به‌کارت و شبا | مبلغ سفارش به تومان است و مشتری از طریق بانک واریز می‌کند. بیت‌پل برای دستگاه جفت‌شده از شواهد بانکی برای تطبیق استفاده می‌کند؛ موارد مبهم نیاز به بررسی دارند. | [ساخت و پیگیری فاکتور بانکی](docs/card-to-card.md) |
| تتر (USDT) | مشتری از کیف پول رمزارزی روی شبکهٔ انتخابی پرداخت می‌کند. سفارش می‌تواند از ابتدا تتر باشد یا از تومان در بیت‌پل نرخ بگیرد. | [پرداخت تتر و صدور از تومان](docs/tether.md) |
| افزونهٔ آماده | می‌خواهید WooCommerce،‏ WHMCS یا فرم حمایت وردپرس را به‌جای اتصال مستقیم استفاده کنید. | [راه‌اندازی و دانلود افزونه‌ها](docs/integrations.md) |

## شروع سریع

۱. حساب پذیرنده را بسازید و احراز هویت کنید. در پنل، برای فروشگاه موردنظر کلید ساخت پرداخت بگیرید. کلید فقط روی سرور بماند.

۲. یکی از دو مسیر را انتخاب کنید. مرجع یکتای سفارش را **پیش از درخواست** ذخیره کنید و شناسه، مبلغ نهایی و شبکه یا روش پرداخت برگشتی را به همان سفارش وصل کنید.

۳. مشتری را به لینک میزبانی‌شده در `bitpal.pro` هدایت کنید. پاسخ `201` یا بازگشت مرورگر نشانهٔ پرداخت نیست.

۴. دامنه را با TXT تأیید کنید و وب‌هوک HTTPS همان سرویس را در پنل ثبت کنید. [راهنمای امضا، تطبیق و پردازش یک‌باره](docs/webhooks.md) را قبل از فعال‌سازی روی فروشگاه بخوانید.

| موضوع | راهنما |
| --- | --- |
| **SDK رسمی PHP** | [نصب با Composer برای PHP، Laravel، Symfony و Yii2](#نصب-sdk-پی‌اچ‌پی) |
| **SDK رسمی Node.js و TypeScript** | [نصب با npm](#نصب-sdk-برای-nodejs-و-typescript) |
| **SDK رسمی Python** | [نصب با pip، FastAPI و Django](#نصب-sdk-برای-python) |
| **SDK رسمی Rust** | [نصب با Cargo و Axum](#نصب-sdk-برای-rust) |
| **SDK رسمی Go** | [نصب با Go Modules](#نصب-sdk-برای-go) |
| **SDK رسمی .NET** | [نصب با NuGet برای C# و ASP.NET Core](#نصب-sdk-برای-net) |
| **SDK رسمی Dart / Flutter** | [نصب با pub.dev برای checkout موبایل](#نصب-sdk-برای-dart-و-flutter) |
| نمونه‌های فریم‌ورک‌های دیگر | [FastAPI، Django، Express، Next.js و Axum](docs/frameworks.md) |
| URL پایه، کلید API، استعلام و خطاها | [مرجع API پذیرنده](docs/api.md) · [نمونهٔ درخواست، پاسخ و وب‌هوک](docs/api-examples.md) |
| سؤال‌های پذیرنده و لینک‌فروشی | [پرسش‌های متداول و رفع خطا](docs/merchant-faq.md) |
| مثال‌های PHP، Laravel، Yii2، Node.js، TypeScript، Python، Go، Java، Rust، .NET، Flutter و Kotlin | [نمونه‌کدها و محیط شبیه‌سازی](examples/README.md) |
| رفتار روش‌ها، کارمزد و شرایط | [راهنمای بیت‌پل](https://bitpal.pro/how-it-works) · [تعرفه‌ها](https://bitpal.pro/fees) |

## نصب SDK پی‌اچ‌پی

برای پروژه‌های جدید PHP، از [مخزن مستقل BitPal PHP](https://github.com/bitpalprogateway-lab/bitpal-php) و [بستهٔ آن در Packagist](https://packagist.org/packages/bitpalprogateway-lab/bitpal-php) استفاده کنید. این مخزن چندزبانه مرجع نمونه‌ها، payloadها و شبیه‌ساز باقی می‌ماند.

**پیش‌نیاز نصب:** PHP 8.1 یا بالاتر، Composer 2 و افزونه‌های PHP `curl` و `json`.

~~~sh
composer require bitpalprogateway-lab/bitpal-php:^1.0
~~~

[راهنمای Laravel، Symfony و Yii2](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/frameworks.md) · [پرداخت و استعلام](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/payments.md) · [راهنمای وب‌هوک PHP](https://github.com/bitpalprogateway-lab/bitpal-php/blob/main/docs/webhooks.md)

## نصب SDK برای Node.js و TypeScript

بستهٔ رسمی [@dehnavi/bitpal-sdk در npm](https://www.npmjs.com/package/@dehnavi/bitpal-sdk) منتشر شده است. پیش‌نیاز: Node.js 22 یا بالاتر. نسخهٔ فعلی 1.0.3 با مجوز MIT، برای استفاده در بک‌اند JavaScript و TypeScript در دسترس است.

~~~sh
npm install @dehnavi/bitpal-sdk
~~~

## نصب SDK برای Python

بستهٔ رسمی [bitpal-sdk در PyPI](https://pypi.org/project/bitpal-sdk/1.0.0/) نسخهٔ **1.0.0** با مجوز MIT منتشر شده است. پیش‌نیاز: Python 3.9 یا بالاتر و pip؛ بدون وابستگی اجرایی اضافه.

~~~sh
python -m pip install bitpal-sdk
~~~

~~~python
from bitpal import BitPal, verify_webhook
~~~

ساخت فاکتور تتر، کارت‌به‌کارت و تومان‌به‌تتر، استعلام وضعیت و اعتبارسنجی امضای وب‌هوک و تطبیق مبلغ سفارش از طریق SDK امکان‌پذیر است.

[راهنمای SDK پایتون و نمونه‌کد](sdk/python/README.md) · [اتصال FastAPI و Django](frameworks/python/README.md) · [PyPI](https://pypi.org/project/bitpal-sdk/)

## نصب SDK برای Rust

بستهٔ رسمی [bitpal-client در crates.io](https://crates.io/crates/bitpal-client) نسخهٔ **1.0.0** با مجوز MIT منتشر شده است. پیش‌نیاز: Rust و Cargo (ابزار پایدار فعلی، ویرایش بسته 2021).

~~~sh
cargo add bitpal-client
~~~

یا در `Cargo.toml`:

~~~toml
[dependencies]
bitpal-client = "1.0.0"
~~~

کلاینت ناهمگام با ورودی‌های نوع‌دار برای سه مسیر پرداخت، دو استعلام وضعیت، اعتبارسنجی امضای وب‌هوک و تطبیق نتیجه با سفارش ذخیره‌شده ارائه شده است.

[راهنمای SDK راست و نمونه‌کد](sdk/rust/README.md) · [نمونهٔ Axum](frameworks/rust/README.md) · [crates.io](https://crates.io/crates/bitpal-client)

## نصب SDK برای Go

بستهٔ رسمی [BitPal Go در pkg.go.dev](https://pkg.go.dev/github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0) نسخهٔ **1.0.0** با مجوز MIT منتشر شده است. پیش‌نیاز: Go 1.22 یا بالاتر؛ بدون وابستگی خارجی اجرایی.

~~~sh
go get github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0
~~~

کلاینت سمت سرور سه روش ایجاد پرداخت و دو استعلام، اعتبارسنجی HMAC وب‌هوک و تطبیق دقیق سفارش و مبلغ را پوشش می‌دهد.

[راهنمای SDK و نمونهٔ net/http](sdk/go/README.md) · [pkg.go.dev](https://pkg.go.dev/github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0)

## نصب SDK برای .NET

بستهٔ رسمی [BitPal.Sdk در NuGet](https://www.nuget.org/packages/BitPal.Sdk/1.0.0) نسخهٔ **1.0.0** با مجوز MIT منتشر شده است. پیش‌نیاز: .NET 8 یا جدیدتر. کلاینت سمت سرور C# بدون وابستگی خارجی اجرایی، شامل سه روش ساخت فاکتور، استعلام، تطبیق دقیق سفارش و اعتبارسنجی وب‌هوک است.

~~~sh
dotnet add package BitPal.Sdk --version 1.0.0
~~~

[راهنمای SDK و نمونهٔ ASP.NET Core](sdk/dotnet/README.md) · [NuGet](https://www.nuget.org/packages/BitPal.Sdk/1.0.0)

## نصب SDK برای Dart و Flutter

بستهٔ [bitpal_checkout در pub.dev](https://pub.dev/packages/bitpal_checkout) نسخهٔ **1.0.0** با مجوز MIT منتشر شده است. پیش‌نیاز: Dart 3.3 یا بالاتر (در Flutter نسخه‌ای با همین Dart یا جدیدتر).

~~~sh
dart pub add bitpal_checkout
# یا در پروژهٔ Flutter:
flutter pub add bitpal_checkout
~~~

این کتابخانهٔ مخصوص checkout، لینک میزبانی‌شده را از بک‌اند احرازشدهٔ پذیرنده می‌گیرد و وضعیت سفارش را نمایش می‌دهد؛ مستقیماً با کلید پذیرنده به API مالی بیت‌پل متصل نمی‌شود.

[راهنمای Dart و Flutter](sdk/dart/README.md) · [pub.dev](https://pub.dev/packages/bitpal_checkout)

## SDK آمادهٔ انتشار بعدی

کد و راهنمای [Java و Kotlin](sdk/java/README.md) برای Maven Central آماده است؛ انتشار نهایی `pro.bitpal:bitpal-sdk` منتظر تأیید مالکیت namespace است.

برای اپ موبایل، ساخت فاکتور و تأیید پرداخت فقط در بک‌اند پذیرنده انجام می‌شود؛ کلید API و رمز وب‌هوک نباید داخل برنامه قرار بگیرند.

## آزمون و امنیت

پیش از استفادهٔ عملی، اجرای نمونه‌ها را با Mock شروع کنید. برای پیگیری اتصال، [با پشتیبانی بیت‌پل تماس بگیرید](https://bitpal.pro/contact). رمز وب‌هوک، کلید، شماره کارت و متن پیامک را در Issue یا Log منتشر نکنید.

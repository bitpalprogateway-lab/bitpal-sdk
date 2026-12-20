# درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت بیت‌پل | BitPal SDK for .NET

بستهٔ رسمی سمت سرور بیت‌پل برای پروژه‌های C# و ASP.NET Core؛ سه مسیر ساخت فاکتور، استعلام هر دو نوع پرداخت، تطبیق دقیق سفارش و اعتبارسنجی وب‌هوک. مجوز MIT، نگه‌دارنده dehnavi.

[وب‌سایت بیت‌پل](https://bitpal.pro/) · [ثبت‌نام پذیرنده](https://bitpal.pro/register) · [مستندات API](https://bitpal.pro/docs) · [راهنمای SDKها](https://github.com/bitpalprogateway-lab/bitpal-sdk)

## نصب

پیش‌نیاز: .NET 8 یا جدیدتر. کتابخانه وابستگی خارجی اجرایی ندارد. نصب نسخهٔ 1.0.0 از NuGet:

```sh
dotnet add package BitPal.Sdk --version 1.0.0
```

[صفحهٔ NuGet](https://www.nuget.org/packages/BitPal.Sdk/1.0.0)

## ساخت و استعلام فاکتور

کلید پذیرنده را از تنظیمات امن سرور بخوانید؛ نه از مرورگر یا اپلیکیشن موبایل. یک نمونهٔ `BitPalClient` در طول عمر سرویس استفاده و در انتها Dispose شود. نمونه‌های زیر در صورت اجرا با کلید واقعی، فاکتور واقعی **صادر** می‌کنند؛ برای تمرین از آزمون‌های mock مخزن استفاده کنید. مقادیر سفارش و دستگاه را از دادهٔ معتبر سرور تهیه کنید.

```csharp
using BitPal.Sdk;

using var client = new BitPalClient(Environment.GetEnvironmentVariable("BITPAL_API_KEY")!);
var tether = await client.CreateTetherAsync(new("order-001", 25.125m, Network.BEP20));
var quote = await client.CreateTetherFromTomanAsync(new("order-002", 1250000, Network.TRC20));
var card = await client.CreateCardInvoiceAsync(new("order-003", deviceId, 1250000)
    { Rail = BankRail.Card, TrackingMode = TrackingMode.Coded });

var payment = await client.TetherStatusAsync(savedPaymentId);
var invoice = await client.CardStatusAsync(savedInvoiceId);
```

`ShopId`، `Rail`، `TrackingMode` (`Exact` یا `Coded`)، `Distribution` و مدت اعتبار (۱۰ تا ۳۰ دقیقه) طبق مستندات API و امکانات حساب پذیرنده تعیین می‌شوند. ارسال `CustomerPhone` اختیاری است؛ فقط با اطلاع مشتری و در صورت نیاز آن را اضافه کنید. پاسخ صدور فاکتور معادل پرداخت موفق نیست. `payment_id` یا `id`، شناسهٔ سفارش، شبکه و مبلغ دقیق برگشتی را قبل از هدایت ذخیره کنید. در کارت‌به‌کارت مبلغ نهایی `amountToman` می‌تواند با مبلغ اولیهٔ `requestedToman` متفاوت باشد. در تومان‌به‌تتر مبلغ USDT دقیق صادرشده را ذخیره کنید؛ نرخ را برای تطبیق دوباره محاسبه نکنید. لینک برگشتی را فقط روی مبدأ ثابت [bitpal.pro](https://bitpal.pro/) بپذیرید.

## تأیید پرداخت

وب‌هوک به معنی تکمیل سفارش نیست؛ بعد از بررسی امضا، نتیجهٔ استعلام را با رکورد معتبر سفارش مقایسه کنید:

```csharp
var crypto = await client.VerifyTetherAsync(savedPaymentId, savedOrderId, "25.12500000", Network.BEP20);
var bank = await client.VerifyCardInvoiceAsync(savedInvoiceId, savedOrderId, savedFinalAmountToman);
```

`VerificationResult.Confirmed` صرفاً در صورت تطبیق شناسهٔ پرداخت/فاکتور، شناسهٔ سفارش، مبلغ دقیق و وضعیت نهایی درست است؛ تتر علاوه بر این، ارز USDT و شبکهٔ یکسان لازم دارد. `Reason` در صورت عدم تأیید، `mismatch` یا `not_confirmed` است. سفارش را در تراکنش پایگاه داده با محدودیت یکتا و پردازش یک‌باره ثبت کنید. اگر نتیجهٔ صدور یا استعلام نامعلوم است، کورکورانه درخواست ایجاد جدید ارسال نکنید؛ SDK retry خودکار ندارد. خطاهای HTTP با `BitPalException.StatusCode` قابل بررسی است.

## وب‌هوک و ASP.NET Core

```csharp
bool valid = Webhook.Verify(rawRequestBodyBytes, xSignatureHeader, webhookSecret);
```

امضای HMAC-SHA256 را روی بایت‌های خام بررسی کنید، نه JSON دوباره serialize‌شده. کلید API و رمز وب‌هوک جدا هستند. اعلان تتر `status: confirmed` و اعلان بانکی `event: card_to_card.invoice.paid` است. پس از تأیید امضا، شناسه‌ها و مقدار ذخیره‌شده را با استعلام سرور بسنجید؛ پرداخت تکراری نباید دوباره اعمال شود. [راهنمای وب‌هوک](https://github.com/bitpalprogateway-lab/bitpal-sdk/blob/main/docs/webhooks.md)

[نمونهٔ ASP.NET Core](https://github.com/bitpalprogateway-lab/bitpal-sdk/tree/main/sdk/dotnet/examples/aspnetcore) نحوهٔ ثبت وابستگی، ساخت فاکتور از رکورد سفارش و بررسی بدنهٔ خام وب‌هوک را نشان می‌دهد. مسیر عمومی بدون احراز هویت یا ثبت مالی شبیه‌سازی‌شده ندارد.

## آزمون آفلاین

از ریشهٔ مخزن، آزمون‌ها با transport ساختگی اجرا می‌شوند؛ به سرور واقعی یا شبکه بانکی متصل نمی‌شوند:

```sh
dotnet run --project sdk/dotnet/tests/BitPal.Sdk.Tests.csproj -c Release
```

**امنیت:** کلاینت فقط به `https://bitpal.pro/api/v1/` متصل می‌شود، ریدایرکت را دنبال نمی‌کند و timeout و محدودیت اندازهٔ پاسخ دارد. کلید، متن پیامک و رمز وب‌هوک را در مخزن یا لاگ چاپ نکنید.

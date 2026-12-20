# درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت بیت‌پل | Go SDK

[بیت‌پل](https://bitpal.pro/) · [ثبت‌نام پذیرنده](https://bitpal.pro/register) · [مستندات API](https://bitpal.pro/docs) · [تعرفه‌ها](https://bitpal.pro/fees) · [مستندات SDK](https://github.com/bitpalprogateway-lab/bitpal-sdk)

کلاینت رسمی سمت سرور برای سه مسیر پرداخت تتر مستقیم، تومان‌به‌تتر و کارت‌به‌کارت/شبا، استعلام هر دو نوع فاکتور، اعتبارسنجی HMAC وب‌هوک و تطبیق دقیق پرداخت با سفارش. بدون وابستگی خارجی و با مجوز MIT. ابزارهای سرور استاندارد `net/http` و فریم‌ورک‌هایی مانند Gin، Echo و Fiber می‌توانند از همین پکیج استفاده کنند.

## نصب

پیش‌نیاز: Go 1.22 یا جدیدتر؛ برای محیط عملیاتی از نسخهٔ پشتیبانی‌شدهٔ Go استفاده کنید.

```sh
go get github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0
```

[Go package documentation](https://pkg.go.dev/github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go@v1.0.0)

```go
import bitpal "github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go"
```

## ساخت و استعلام فاکتور

کلید پذیرنده را از پنل و فقط در محیط خصوصی سرور تنظیم کنید. درخواست‌های زیر در صورت اجرا و داشتن کلید و شناسه‌های معتبر، فاکتور **واقعی** صادر می‌کنند. برای تمرین از آزمون آفلاین استفاده کنید.

```go
client, err := bitpal.NewClient(os.Getenv("BITPAL_API_KEY"))
if err != nil { /* return error */ }

// شناسه و مبلغ را از سفارش تأییدشدهٔ خودتان بگیرید، نه فرم عمومی مشتری.
crypto, err := client.CreateTether(ctx, bitpal.TetherRequest{
    OrderID: "ORDER-1", Amount: "25.00000000", Network: bitpal.BEP20, Language: "fa",
})
if err != nil { /* inspect error, don't create again blindly */ }
quote, err := client.CreateFromToman(ctx, bitpal.TomanRequest{
    OrderID: "ORDER-2", AmountToman: 1250000, Network: bitpal.TRC20,
})
if err != nil { /* inspect error */ }
card, err := client.CreateCardInvoice(ctx, bitpal.CardInvoiceRequest{
    OrderID: "ORDER-3", DeviceID: os.Getenv("BITPAL_DEVICE_ID"),
    AmountToman: 1250000, Rail: bitpal.Card, TrackingMode: "coded",
})
if err != nil { /* inspect error */ }
_ = crypto; _ = quote; _ = card
```

در مورد تتر، `payment_id`، `payment_url` و مبلغ دقیق USDT در شیء `payment` را ذخیره کنید. برای تومان‌به‌تتر نرخ و مبلغ USDT همان پاسخ را نگه دارید؛ مبلغ را مجدداً از نرخ محاسبه نکنید. برای کارت، `id`، `checkoutPath` و **مبلغ نهایی `amountToman`** را ذخیره کنید. مبلغ اولیه `requestedToman` لزوماً با مبلغ قابل پرداخت برابر نیست. پاسخ `Response` از نوع `map[string]json.RawMessage` است و هیچ عددی را به float تبدیل نمی‌کند. برای خواندن اطلاعات، `json.Unmarshal` روی فیلدهای شاخص در struct مورد نظر انجام دهید.

برای هدایت مشتری، URL تتر را با `bitpal.TetherCheckoutURL(paymentURL)` و مسیر کارت را با `bitpal.CardCheckoutURL(checkoutPath)` اعتبارسنجی کنید. مبدأ فقط `https://bitpal.pro` است.

```go
payment, err := client.GetPayment(ctx, savedPaymentID)
invoice, err := client.GetCardInvoice(ctx, savedInvoiceID)
```

دقت کنید پاسخ ۲۰۰ یا ۲۰۱ در **ساخت فاکتور** معادل پرداخت موفق نیست. پاسخ استعلام تکی زیر `data` است؛ وضعیت تتر `confirmed` و وضعیت کارت `PAID` است.

## دریافت وب‌هوک و تأیید نهایی

بدنهٔ خام HTTP را بدون بازآرایی JSON و با محدودیت حجم بخوانید؛ رمز وب‌هوک هر سرویس با کلید API متفاوت است.

```go
if !bitpal.VerifyWebhook(rawBody, signatureHeader, []byte(webhookSecret)) {
    // Reject the request. Do not query or fulfill an order.
}

// expected values must come from the server's previously saved order.
ok, err := client.VerifyTether(ctx, savedPaymentID, savedOrderID, savedUSDTAmount, bitpal.BEP20)
// OR:
ok, err = client.VerifyCardInvoice(ctx, savedInvoiceID, savedOrderID, savedPayableToman)
if err != nil || !ok {
    // Do not finalize the order. Reconcile or investigate.
}
```

اگر از قبل پاسخ استعلام معتبر سرور را دارید، `VerifyTetherStatus` و `VerifyCardInvoiceStatus` همان تطبیق را بدون درخواست جدید انجام می‌دهند. این توابع شناسهٔ پرداخت/فاکتور و سفارش، وضعیت نهایی و مبلغ کاملاً برابر را بررسی می‌کنند؛ در مسیر تتر ارز و شبکه نیز تطبیق می‌خورند. پذیرنده باید پردازش دوباره را با ثبت یکتای شناسهٔ تراکنش و `X-Webhook-ID` در یک تراکنش پایگاه داده کنترل کند. امضای معتبر، به‌تنهایی مجوز تحویل کالا نیست. برای [قرارداد کامل وب‌هوک](https://github.com/bitpalprogateway-lab/bitpal-sdk/blob/main/docs/webhooks.md) به مستندات مراجعه کنید.

## خطاها و امنیت

- `*bitpal.HTTPError` شامل `StatusCode` است؛ خطای ۴۰۹، ۴۲۲، ۴۲۹ و خطاهای شبکه را طبق [مستندات API](https://bitpal.pro/docs) مدیریت کنید. در نتیجهٔ نامعلوم ساخت، فاکتور دوم کورکورانه نسازید.
- `ErrInvalidInput`، `ErrTransport` و `ErrResponse` برای تفکیک خطا استفاده می‌شوند. متن کلید و بدنهٔ پاسخ خطا عمداً در پیام خطا بازگویی نمی‌شود.
- زمان پیش‌فرض درخواست ۱۵ ثانیه و حجم پاسخ محدود به ۱ مگابایت است. می‌توانید `NewClientWithTimeout` را تا سقف ۶۰ ثانیه استفاده کنید. URL API ثابت، HTTPS و تغییرمسیر ممنوع است.
- [نمونهٔ سرویس net/http](examples/server/service.go) نحوهٔ خواندن امن بدنهٔ وب‌هوک و تطبیق با سفارش ذخیره‌شده را نشان می‌دهد. آن را پشت route احراز هویت‌شدهٔ فروشگاه یا مسیر وب‌هوک HTTPS همان دامنه قرار دهید؛ نمونه عمداً ثبت مالی یا route عمومی ساخت سفارش ندارد.

## آزمون آفلاین

```sh
cd sdk/go
go test ./...
go vet ./...
```

آزمون‌ها از سرور HTTP ساختگی محلی استفاده می‌کنند و فاکتور یا تراکنش واقعی ایجاد نمی‌کنند. [شبیه‌ساز مرورگری](https://bitpal.pro/payment-simulator.html) و [Mock توسعه‌دهندگان](https://github.com/bitpalprogateway-lab/bitpal-sdk/tree/main/sandbox) نیز برای تمرین بدون انتقال پول موجودند.

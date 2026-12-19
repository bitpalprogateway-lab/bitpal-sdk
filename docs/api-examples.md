# نمونهٔ درخواست، پاسخ و وب‌هوک

[مرجع API](api.md) · [شبیه‌ساز محلی](../sandbox/README.md) · [تأیید وب‌هوک](webhooks.md)

نمونه‌ها ساختگی‌اند و مقادیر مالی، لینک‌ها و شناسه‌ها قابل استفاده برای پرداخت نیستند. پاسخ‌های زیر **فیلدهای شاخص** را نشان می‌دهند؛ کلاینت باید فیلدهای جدید را نادیده بگیرد. درخواست زنده به `https://bitpal.pro/api/v1` می‌رود؛ برای تمرین، فقط ابزار محلی را اجرا کنید. `X-API-KEY` را روی سرور بگذارید و در مثال عمومی فقط مقدار ساختگی وارد کنید.

## ۱. تتر مستقیم

`POST /api/v1/payment/create`

```json
{
  "order_id": "DEMO-TETHER-001",
  "amount": 25,
  "currency": "USDT",
  "network": "BEP20",
  "language": "fa",
  "description": "Demo order"
}
```

مبلغ به USDT است. `order_id`، `amount`، `currency` و `network` لازم‌اند. `shop_id`، `description`، `language` و `customer_phone` اختیاری‌اند. شمارهٔ تلفن را فقط در صورت نیاز و با اطلاع مشتری ارسال کنید. برای ERC20 حداقل مستند ۵۰۰ USDT را رعایت کنید. `network` مشخص می‌کند مشتری در کدام شبکه باید پرداخت کند.

**نمونهٔ پاسخ ۲۰۱**

```json
{
  "payment_id": "PAY_DEMO_0001",
  "payment_url": "https://checkout.invalid/pay/PAY_DEMO_0001",
  "payment": {
    "payment_id": "PAY_DEMO_0001",
    "order_id": "DEMO-TETHER-001",
    "amount": "25.00000000",
    "currency": "USDT",
    "network": "BEP20",
    "status": "pending",
    "address": "DEMO_NOT_A_WALLET",
    "expires_at": "2026-01-15T10:30:00Z",
    "tx_hash": null
  }
}
```

در محیط واقعی لینک برگشتی باید HTTPS و روی دامنهٔ ثابت `bitpal.pro` باشد. ۲۰۱ یعنی فاکتور صادر شد، نه اینکه پرداخت یا ثبت مالی انجام شد.

## ۲. صدور تتر از تومان

`POST /api/v1/payment/create-from-toman`

```json
{
  "order_id": "DEMO-TOMAN-001",
  "amount_toman": 1250000,
  "network": "BEP20",
  "language": "fa"
}
```

`amount_toman` عدد صحیح **تومان** است. `currency`، `amount`، نرخ، مبلغ ریالی و `callback_url` را برای این مسیر نفرستید. در پاسخ، ساختار پرداخت مانند تتر مستقیم است و ۲۰۱ علاوه بر آن `quote` دارد:

```json
{
  "amount_toman": "1250000",
  "rate_toman_per_usdt": "100000.00000000",
  "amount_usdt": "12.500000",
  "rate_updated_at": "2026-01-15T10:00:00Z"
}
```

این فقط نمونهٔ شیء `quote` با نرخ ساختگی است. نرخ و مبلغ واقعی همان پاسخی‌اند که برای سفارش شما صادر می‌شوند. اگر شرایط سفارش ثابت باشد، درخواست دوباره می‌تواند همان پرداخت را با ۲۰۰ برگرداند؛ تغییر شرایط برای همان مرجع می‌تواند ۴۰۹ بدهد.

## ۳. کارت‌به‌کارت یا شبا

`POST /api/v1/card-to-card/invoices`

```json
{
  "orderId": "DEMO-CARD-001",
  "deviceId": "0123456789abcdef0123456789abcdef",
  "amountToman": 1250000,
  "rail": "card",
  "trackingMode": "coded",
  "distribution": "same",
  "expiresInMinutes": 30
}
```

`orderId`، `deviceId` و `amountToman` لازم‌اند. `shopId` عمومی، روش پرداخت، حالت رهگیری، نوع توزیع و مدت اعتبار اختیاری‌اند. فقط برای حساب دارای شبای تأییدشده `rail: "shaba"` ارسال کنید. روش کارت، شبا و تنظیم چند مقصد به شرایط حساب وابسته‌اند. `deviceId` نمونه را با دستگاه جفت‌شدهٔ خودتان جایگزین کنید.

**نمونهٔ پاسخ ساخت**

```json
{
  "id": 481,
  "orderId": "DEMO-CARD-001",
  "requestedToman": 1250000,
  "amountToman": 1250723,
  "rail": "card",
  "trackingMode": "coded",
  "state": "OPEN",
  "platform": "CARD_TO_CARD",
  "remainingToman": 1250723,
  "expiresAt": "2026-01-15T10:30:00+00:00",
  "paidAt": null,
  "parts": [],
  "checkoutPath": "/card-pay/demo-not-payable"
}
```

`requestedToman` مبلغ سفارش است، `amountToman` مبلغ نهایی قابل پرداخت. برای هدایت مشتری، `checkoutPath` نسبی واقعی را فقط به `https://bitpal.pro` وصل کنید؛ نمونهٔ بالا قابل پرداخت نیست. در حالت پرداخت چندبخشی، `parts` و `remainingToman` به تفکیک و پیگیری کمک می‌کنند؛ قبل از تأیید نهایی فاکتور اصلی کالا تحویل ندهید.

## ۴. استعلام تأیید شده

`GET /api/v1/payments/{paymentId}`:

```json
{
  "data": {
    "payment_id": "PAY_DEMO_0001",
    "order_id": "DEMO-TETHER-001",
    "status": "confirmed",
    "amount": "25.00000000",
    "currency": "USDT",
    "network": "BEP20",
    "created_at": "2026-01-15T10:00:00Z",
    "expires_at": "2026-01-15T10:30:00Z",
    "confirmed_at": "2026-01-15T10:12:00Z"
  }
}
```

`GET /api/v1/card-to-card/invoices/{invoiceId}`: دقت کنید که **استعلام** از `status` و نام‌های snake_case استفاده می‌کند، نه `state` و camelCase پاسخ ساخت.

```json
{
  "data": {
    "id": 481,
    "order_id": "DEMO-CARD-001",
    "status": "PAID",
    "amount_toman": 1250723,
    "created_at": "2026-01-15T10:00:00Z",
    "expires_at": "2026-01-15T10:30:00Z",
    "paid_at": "2026-01-15T10:12:00Z"
  }
}
```

## ۵. بدنهٔ خام وب‌هوک

هر دو سرویس `X-Signature` و `X-Webhook-ID` می‌فرستند. اول امضای HMAC-SHA256 را روی **بایت‌های همان بدنه** بررسی کنید؛ بازآرایی JSON قبل از بررسی امضا نتیجه را عوض می‌کند. در استعلام فقط به موفقیت HTTP اکتفا نکنید؛ شناسه و مبلغ را هم با رکورد خودتان تطبیق دهید.

**تتر**: در این مسیر کلید `event` را شرط نگذارید؛ علامت تأیید `status: "confirmed"` است.

```json
{
  "payment_id": "PAY_DEMO_0001",
  "order_id": "DEMO-TETHER-001",
  "status": "confirmed",
  "amount": "25.00000000",
  "currency": "USDT",
  "tx_hash": "DEMO_NOT_A_TRANSACTION",
  "network": "BEP20",
  "address": "DEMO_NOT_A_WALLET"
}
```

**کارت‌به‌کارت**: رویداد `card_to_card.invoice.paid` و فیلدهای زیر را بررسی کنید.

```json
{
  "event": "card_to_card.invoice.paid",
  "invoiceId": 481,
  "orderId": "DEMO-CARD-001",
  "amountToman": 1250723,
  "confirmationMethod": "sms",
  "paidAt": "2026-01-15T10:12:00+00:00"
}
```

`confirmationMethod` را دلیل مستقلی برای ثبت سفارش ندانید. برای اعلان تکراری، پس از تطبیق شناسهٔ پرداخت/فاکتور و شناسهٔ وب‌هوک، عملیات مالی را تکرار نکنید. پاسخ `2xx` را بعد از ذخیرهٔ پایدار بدهید. [جزئیات پردازش و تست امضا](webhooks.md) را ببینید.

## ۶. خطای اعتبارسنجی

پاسخ ۴۲۲ ممکن است `message` و `errors` برگرداند. متن خطا برای نمایش یا عیب‌یابی است، نه یک شناسهٔ پایدار برای منطق برنامه.

```json
{
  "message": "The given data was invalid.",
  "errors": {
    "amountToman": ["The amount toman field must be an integer."]
  }
}
```

خطای مجوز یا نبودن شناسه را با تکرار صدور فاکتور حل نکنید. برای علت و اقدام مناسب هر وضعیت، [جدول خطاهای API](api.md) و [عیب‌یابی پذیرنده](merchant-faq.md) را ببینید.

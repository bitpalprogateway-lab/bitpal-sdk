# پرداخت تتر (USDT)

[صفحهٔ اصلی](../README.md) · [مرجع API](api.md) · [وب‌هوک](webhooks.md)

![گردش تتر: انتخاب شبکه، صدور فاکتور، انتقال در همان شبکه، تأیید و تطبیق سفارش.](../assets/tether-flow.svg)

## اگر قیمت از قبل تتر است

`POST /api/v1/payment/create`

```json
{
  "order_id": "ORDER-USDT-1042",
  "amount": 25,
  "currency": "USDT",
  "network": "BEP20",
  "language": "fa"
}
```

شبکه‌های `BEP20` (BNB Smart Chain)، `TRC20` (Tron) و `ERC20` (Ethereum) پشتیبانی می‌شوند. مشتری باید از **همان شبکهٔ انتخابی** بفرستد. برای ERC20 حداقل ۵۰۰ USDT طبق [مستندات بیت‌پل](https://bitpal.pro/docs) اعمال می‌شود. `language` اختیاری و یکی از `fa`، `ar` و `en` است.

## اگر قیمت فروشگاه تومان است

`POST /api/v1/payment/create-from-toman`

```json
{
  "order_id": "ORDER-USDT-TOMAN-1043",
  "amount_toman": 1250000,
  "network": "BEP20",
  "language": "fa"
}
```

`amount_toman` عدد صحیح مثبت، به تومان است. نرخ را خودتان نفرستید؛ بیت‌پل نرخ و مبلغ USDT را هنگام صدور تعیین می‌کند. در پاسخ، `quote.amount_toman`، `quote.rate_toman_per_usdt` و `quote.amount_usdt` همگی رشته‌های عددی‌اند. نرخ را با همان تلاش پرداخت ذخیره کنید. نمونه‌ها قیمت واقعی یا پیشنهاد مالی نیستند.

## از صدور تا تأیید

- `payment_id` و `payment_url` را از پاسخ ساخت بخوانید. لینک معتبر روی `https://bitpal.pro` را به مشتری بدهید. `payment` جزئیات ذخیره‌شدنی مانند مبلغ، ارز، شبکه و انقضا را دارد.
- مبلغ USDT برگشتی را به‌صورت رشتهٔ ده‌دهی ذخیره و با محاسبهٔ اعشاری دقیق مقایسه کنید. تراکنشی که روی شبکه‌ای دیگر ثبت شده یا برای آدرس، مبلغ یا سفارش دیگری است مبنای تأیید نیست.
- پس از دریافت وب‌هوک با `status: "confirmed"` و بررسی امضا، با `GET /api/v1/payments/{paymentId}` تطبیق دهید. `data.status` باید `confirmed` باشد و شناسه، سفارش، مقدار، ارز و شبکه مطابق فاکتور شما باشند.
- `pending` یا `awaiting_confirmations` یعنی باید صبر کنید. صرف دیدن TXID، بازگشت مشتری، یا پاسخ موفق ساخت برای تحویل سفارش کافی نیست.

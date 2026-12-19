# شبیه‌ساز محلی بیت‌پل

از ریشهٔ مخزن `python3 sandbox/server.py` را اجرا کنید. تنها روی `http://127.0.0.1:8766/api/v1/` گوش می‌دهد و فقط کلید ساختگی `bitpal-sandbox-demo-key` را در `X-API-KEY` قبول می‌کند. هیچ کلید یا مشخصات واقعی وارد نکنید. داده‌ها فقط در حافظه‌اند و با بستن برنامه پاک می‌شوند.

```sh
curl -sS http://127.0.0.1:8766/api/v1/payment/create-from-toman \
  -H 'X-API-KEY: bitpal-sandbox-demo-key' -H 'Content-Type: application/json' \
  -d '{"order_id":"order-demo","amount_toman":300000,"network":"BEP20"}'
```

برای تتر مستقیم از `POST /api/v1/payment/create` با `amount` و `currency: USDT` استفاده کنید. برای کارت از `POST /api/v1/card-to-card/invoices` با `orderId`، `deviceId` ساختگی و `amountToman`. استعلام: `GET /api/v1/payments/{paymentId}` و `GET /api/v1/card-to-card/invoices/{invoiceId}`. مبالغ، تاریخ، مهلت و نرخ تبدیل نمونه‌اند؛ حدها، وضعیت‌ها و قواعد تکرار، شبیه‌سازی ساده برای تست محلی‌اند. لینک‌های checkout برای پرداخت نیستند.

برای تمرین دریافت وب‌هوک، با همان هدر و نوع JSON، `POST /api/v1/sandbox/emit-webhook` را با `{"type":"tether","id":"PAY_DEMO_0001"}` یا شناسهٔ واقعی همان فاکتور ساختگی فراخوانی کنید. برای کارت `type: card` و شناسهٔ عددی را بفرستید. شبیه‌ساز وضعیت فاکتور محلی را به‌روز می‌کند و متن خام `body` و `headers.X-Signature` را برمی‌گرداند. همان رشتهٔ خام، نه JSON دوباره سریال‌شده، را با رازِ فقط‌خواندنیِ نمونه `bitpal-sandbox-demo-secret` بررسی کنید. این نقطهٔ پایانی در API واقعی وجود ندارد؛ شبیه‌ساز هیچ وب‌هوکی را به اینترنت نمی‌فرستد و هیچ پولی جابه‌جا نمی‌کند. این برنامه را عمومی نکنید.

تست‌ها: `python3 -m unittest discover -s sandbox`. برنامه هیچ اتصال خروجی ندارد؛ تست‌ها فقط از loopback به آن وصل می‌شوند.


اگر بعد از ساخت پرداخت نمونه، مقدار شناسه را از پاسخ بردارید، می‌توانید تحویل ساختگی را مثل زیر دریافت کنید. شمارهٔ ویژهٔ نمونه را با شناسهٔ ساختگی همان اجرای خودتان عوض کنید:

~~~sh
curl -fsS http://127.0.0.1:8766/api/v1/sandbox/emit-webhook \
  -H 'X-API-KEY: bitpal-sandbox-demo-key' -H 'Content-Type: application/json' \
  -d '{"type":"tether","id":"PAY_DEMO_0001"}' > /tmp/bitpal-test-webhook.json
~~~

تنها مقدار رشته‌ای فیلد body، بدنهٔ خام وب‌هوک است. کل فایل JSON بالا ظرف حمل نمونه است، نه چیزی که گیرندهٔ واقعی بیت‌پل دریافت می‌کند. در تست برنامهٔ خودتان بایت‌های UTF-8 همان رشته و هدرهای داخل فیلد headers را به handler محلی بدهید؛ اگر همان ID را دو بار تحویل دادید، فقط یک ثبت آزمایشی باید رخ بدهد. برای ادغام با محیط زنده از این رمز و شناسه‌ها استفاده نکنید.

# Python

نمونه از کتابخانهٔ استاندارد پایتون استفاده می‌کند. مسیر این پوشه را به `PYTHONPATH` اضافه کنید. کلید را فقط از محیط سرور بخوانید؛ مثلاً `BitPal(os.environ["BITPAL_API_KEY"])`.

* `create_tether(body)`: ساخت فاکتور تتر با مبلغ USDT.
* `create_tether_from_toman(body)`: ساخت فاکتور تتر با مبلغ صحیح تومان در `amount_toman`.
* `create_card_invoice(body)`: ساخت فاکتور کارت یا شبا؛ مبلغ صحیح تومان در `amountToman`.
* `get_payment(payment_id)` و `get_card_invoice(invoice_id)`: استعلام.

فیلدهای نمونه و قواعد وضعیت را در [مستندات بیت‌پل](https://bitpal.pro/docs) ببینید. ساخت فاکتور به معنی موفقیت پرداخت نیست. خطای شبکه یا timeout ممکن است بعد از ثبت سمت سرور رخ دهد؛ وضعیت سفارش را قبل از تلاش دوباره بررسی کنید. کلاینت درخواست‌ها را تکرار نمی‌کند و تغییرمسیر را نمی‌پذیرد.

آزمون بدون تماس با API، از ریشهٔ مخزن: `python3 -m unittest discover -s sdk/python`.

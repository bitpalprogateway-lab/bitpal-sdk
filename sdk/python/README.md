# Python

SDK رسمی از کتابخانهٔ استاندارد پایتون استفاده می‌کند؛ با `python -m pip install bitpal-sdk` از [PyPI](https://pypi.org/project/bitpal-sdk/) نصب می‌شود. برای آزمون مستقیم سورس، مسیر این پوشه را به `PYTHONPATH` اضافه کنید. کلید را فقط از محیط سرور بخوانید؛ مثلاً `BitPal(os.environ["BITPAL_API_KEY"])`.

* `create_tether(body)`: ساخت فاکتور تتر با مبلغ USDT.
* `create_tether_from_toman(body)`: ساخت فاکتور تتر با مبلغ صحیح تومان در `amount_toman`.
* `create_card_invoice(body)`: ساخت فاکتور کارت یا شبا؛ مبلغ صحیح تومان در `amountToman`.
* `get_payment(payment_id)` و `get_card_invoice(invoice_id)`: استعلام.

فیلدهای نمونه و قواعد وضعیت را در [مستندات بیت‌پل](https://bitpal.pro/docs) ببینید. ساخت فاکتور به معنی موفقیت پرداخت نیست. خطای شبکه یا timeout ممکن است بعد از ثبت سمت سرور رخ دهد؛ وضعیت سفارش را قبل از تلاش دوباره بررسی کنید. کلاینت درخواست‌ها را تکرار نمی‌کند و تغییرمسیر را نمی‌پذیرد.

آزمون بدون تماس با API، از ریشهٔ مخزن: `python3 -m unittest discover -s sdk/python`.

## نصب

در Python 3.9 یا جدیدتر، برای نصب از سورس مخزن: `python -m pip install ./sdk/python`. برای نصب از [PyPI](https://pypi.org/project/bitpal-sdk/)، دستور نصب `python -m pip install bitpal-sdk==1.0.0` است. نام import برابر `bitpal` است. بسته وابستگی اجرایی ندارد.

```python
import os
from bitpal import BitPal, verify_webhook

client = BitPal(os.environ["BITPAL_API_KEY"])
# مبلغ و شناسه را از سفارش تأییدشدهٔ خود بسازید:
# client.create_tether({"amount": 100, "currency": "USDT", "network": "BEP20", "order_id": "order-1"})
# client.create_tether_from_toman({"amount_toman": 300000, "network": "BEP20", "order_id": "order-2"})
# client.create_card_invoice({"orderId": "order-3", "deviceId": "...", "amountToman": 1250000})
# inquiry = client.get_payment(saved_payment_id)["data"]
# inquiry = client.get_card_invoice(saved_invoice_id)["data"]
# verify_webhook(raw_body_bytes, signature_header, os.environ["BITPAL_WEBHOOK_SECRET"])
```

کدهای ساخت فاکتور، در صورت فعال کردن، به API واقعی می‌روند. برای آزمون بدون درخواست واقعی، از تست‌های mock استفاده کنید. در پردازش وب‌هوک، ابتدا امضا و بعد وضعیت نهایی، شناسه و مبلغ پاسخ استعلام را با سفارش ذخیره‌شده تطبیق دهید؛ برای تتر ارز و شبکه را هم بررسی کنید. ایجاد فاکتور یا امضای معتبر به‌تنهایی مجوز تکمیل سفارش نیست.

برای تطبیق نتیجهٔ استعلام با دادهٔ ذخیره‌شدهٔ سفارش:

```python
# مبلغ تتر را به صورت رشتهٔ اعشاری یا Decimal بدهید، نه float.
# result = client.verify_tether(payment_id=saved_id, order_id=saved_order,
#                               amount="2.05000000", network="BEP20")
# مبلغ کارت، مبلغ نهایی قابل پرداخت است، نه مبلغ اولیهٔ درخواستی.
# result = client.verify_card_invoice(invoice_id=saved_invoice_id,
#                                     order_id=saved_order, amount_toman=1250723)
```

این دو تابع `confirmed` و جزئیات استعلام را برمی‌گردانند. در صورت عدم تأیید، `reason` برابر `mismatch` (عدم تطبیق) یا `not_confirmed` (وضعیت غیرفینال) است. پاسخ نامعتبر خطا می‌دهد. ثبت مالی همچنان باید در برنامهٔ پذیرنده و به‌شکل تکرارناپذیر انجام شود.

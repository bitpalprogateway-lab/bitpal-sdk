# FastAPI و Django

این دو فایل نمونهٔ لایهٔ سرویس‌اند و مسیر عمومی ساخت فاکتور باز نمی‌کنند. بستهٔ رسمی را با `python -m pip install bitpal-sdk` نصب کنید ([PyPI](https://pypi.org/project/bitpal-sdk/)). برای آزمون محلی سورس، از ریشهٔ مخزن `PYTHONPATH=sdk/python:frameworks/python` را تنظیم کنید.

* FastAPI: `get_bitpal` را با `Depends(get_bitpal)` در مسیر احرازشده استفاده کنید؛ تابع مسیر از نوع همگام `def` باشد یا اجرای HTTP همگام را به threadpool بسپارید.
* Django: در settings مقدار `BITPAL_API_KEY` را از محیط سرور بخوانید و از `get_bitpal()` در سرویس checkout استفاده کنید. اگر مسیر پرداخت با POST تعریف می‌کنید، کنترل دسترسی و CSRF برنامه را حفظ کنید.

قبل از فراخوانی، مالکیت سفارش و وضعیت پرداخت را بررسی کنید و مبلغ و شناسهٔ مرجع را از رکورد معتبر سرور بسازید؛ دادهٔ فرم مشتری را مستقیم به API نفرستید. نمونهٔ FastAPI ساخت تتر و نمونهٔ Django ساخت کارت را نشان می‌دهد؛ هر دو به همان پنج عملیات کلاینت دسترسی دارند.

آزمون mock لایهٔ سرویس از ریشه: `PYTHONPATH=sdk/python python3 -m unittest discover -s frameworks/python`. این آزمون، اجرای HTTP با خود فریم‌ورک یا پرداخت واقعی نیست.

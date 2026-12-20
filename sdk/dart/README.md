<div align="center">

# بیت‌پل | درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت
### BitPal Checkout SDK for Dart & Flutter

[وب‌سایت بیت‌پل](https://bitpal.pro/) · [مستندات API](https://bitpal.pro/docs) · [ثبت‌نام پذیرنده](https://bitpal.pro/register) · [مخزن SDK](https://github.com/bitpalprogateway-lab/bitpal-sdk)

</div>

A small, platform-independent Dart library for opening trusted BitPal hosted checkout sessions from Flutter or Dart applications. It validates URLs, delegates issuance and status lookup to the merchant's authenticated backend, and does not store a BitPal merchant API key or webhook secret.

## نصب و پیش‌نیاز

نسخهٔ Dart باید حداقل 3.3 باشد (در Flutter از نسخه‌ای استفاده کنید که Dart 3.3 یا بالاتر دارد).

```bash
flutter pub add bitpal_checkout
# یا در پروژهٔ Dart:
dart pub add bitpal_checkout
```

[صفحهٔ بسته در pub.dev](https://pub.dev/packages/bitpal_checkout) · نسخهٔ 1.0.0 با مجوز MIT.

این بسته در زمان اجرا وابستگی خارجی ندارد. برای باز کردن مرورگر سیستم در Flutter می‌توانید از [url_launcher](https://pub.dev/packages/url_launcher) استفاده کنید.

## سه مسیر پرداخت

- پرداخت مستقیم USDT (تتر)
- پرداخت USDT با فاکتور تومانی
- پرداخت کارت‌به‌کارت

در هر سه حالت، برنامهٔ مشتری صرفاً شناسهٔ سفارش و روش انتخابی را به **بک‌اند احرازشدهٔ پذیرنده** می‌فرستد؛ مبلغ و ارز، شبکه، حساب مقصد، شناسهٔ دستگاه و کلید API از اطلاعات ثبت‌شدهٔ سفارش و تنظیمات امن سرور خوانده می‌شوند. هیچ کلید API یا راز وب‌هوکی داخل اپلیکیشن، کد جاوااسکریپت یا فایل APK قرار نمی‌گیرد.

```text
Dart / Flutter
   │  ایجاد checkout برای سفارش کاربر
   ▼
بک‌اند پذیرنده (احراز هویت، مالکیت سفارش و مبلغ)
   │  درخواست API با کلید محفوظ روی سرور
   ▼
BitPal ───► لینک HTTPS فاکتور
   ▲                 │
   │                 ▼
وب‌هوک امضاشده      مرورگر کاربر
   │
   ▼
بک‌اند پذیرنده (استعلام مستقل و تطبیق مبلغ و شناسه)
   │  نمایش وضعیت سفارش
   ▼
Dart / Flutter
```

باز شدن مرورگر و برگشت مشتری از صفحهٔ درگاه، تأیید پرداخت محسوب نمی‌شود.

## قرارداد پیشنهادی میان اپ و بک‌اند پذیرنده

این قرارداد نمونه مربوط به **بک‌اند خود فروشگاه** است و نام endpoint یا فیلد API بیت‌پل نیست.

تابع ایجاد checkout با شناسهٔ سفارش و `BitPalPaymentMethod` فراخوانی می‌شود. بک‌اند ابتدا هویت کاربر، مالکیت سفارش و اعتبار مبلغ را بررسی کند، سپس یکی از سه مسیر واقعی API [بیت‌پل](https://bitpal.pro/docs) را فراخوانی کند. این SDK به صورت مستقیم به API بیت‌پل درخواست نمی‌زند.

نمونهٔ پاسخ بک‌اند پذیرنده:

```json
{
  "orderId": "order-42",
  "checkoutUrl": "https://bitpal.pro/card-pay/mock_token"
}
```

برای تتر، URL میزبانی‌شده مسیر `/pay/PAY_…` و برای کارت‌به‌کارت مسیر `/card-pay/…` دارد. لینک بالا ساختگی است.

تابع استعلام اپ، وضعیت ذخیره‌شدهٔ همان سفارش را از بک‌اند می‌خواند:

```json
{
  "orderId": "order-42",
  "status": "pending"
}
```

وضعیت‌های قراردادی این نمونه: `pending`، `paid`، `failed`، `canceled` و `expired`. وضعیت ناشناخته به `unknown` نگاشت می‌شود و پرداخت موفق تلقی نمی‌شود. این‌ها وضعیت‌های **اپلیکیشن پذیرنده** هستند؛ ممکن است نام وضعیت‌های API اصلی بیت‌پل متفاوت باشد.

## نمونهٔ استفاده در Flutter

در مثال زیر `backend` سرویس HTTP احرازشدهٔ پروژهٔ شما است؛ متدهای آن را مطابق API بک‌اند خودتان پیاده‌سازی کنید. تمام درخواست‌ها باید HTTPS، احرازشده، دارای مهلت زمانی و با کنترل مالکیت سفارش باشند. وابستگی `url_launcher` را در پروژهٔ Flutter نصب کنید: `flutter pub add url_launcher`.

```dart
import 'package:bitpal_checkout/bitpal_checkout.dart';
import 'package:url_launcher/url_launcher.dart';

// داخل برنامهٔ Flutter، با سرویس احرازشدهٔ بک‌اند خودتان:
final client = BitPalCheckoutClient(
  createCheckout: (orderId, method) =>
      backend.createCheckout(orderId: orderId, method: method.name),
  readOrderState: (orderId) => backend.readOrderStatus(orderId),
);

final session = await client.startCheckout(
  orderId: 'order-42',
  method: BitPalPaymentMethod.cardToCard,
);

final opened = await client.openCheckout(
  session,
  (url) => launchUrl(url, mode: LaunchMode.externalApplication),
);
// opened فقط نشان می‌دهد مرورگر لینک را دریافت کرده است.

// هنگام بازگشت کاربر یا انتخاب «بررسی وضعیت»، از سرور فروشگاه بخوانید:
final status = await client.readStatus(session.orderId);
// نمایش وضعیت UI؛ تکمیل سفارش و تحویل محصول فقط در بک‌اند.
```

برای انتخاب مسیر تتر مستقیم یا تتر با مبلغ تومان از `BitPalPaymentMethod.tether` یا `BitPalPaymentMethod.tomanToTether` استفاده کنید.

### اعتبارسنجی مستقل لینک

```dart
final safeUrl = parseBitPalCheckoutUrl(
  'https://bitpal.pro/pay/PAY_mock',
);
```

تنها مبدأ دقیق HTTPS بیت‌پل با دو مسیر پرداخت میزبانی‌شده پذیرفته می‌شود. پورت صریح، اطلاعات کاربری داخل URL، مبدأ دیگر، query، fragment و مسیر کدگذاری‌شده یا نامعتبر رد می‌شوند. کنترل لینک جای بررسی سرور و امنیت API نیست. از تغییر مسیرهای خارج از کنترل و باز کردن checkout در WebView دارای داده‌های حساس خودداری کنید و URL فاکتور را در Log یا Analytics قرار ندهید.

## وب‌هوک و تأیید پرداخت

پرداخت در بک‌اند ثبت می‌شود، نه در موبایل. بک‌اند باید [امضای وب‌هوک](https://github.com/bitpalprogateway-lab/bitpal-sdk/blob/main/docs/webhooks.md) را روی بدنهٔ خام اعتبارسنجی کند، سپس از API استعلام مستقل بگیرد، شناسه‌ها و مبلغ دقیق را با سفارش تطبیق دهد و وضعیت را یک‌بار ثبت کند. برای کارت‌به‌کارت مبلغ نهایی پاسخ صدور را ذخیره کند؛ برای تتر مبلغ اعشاری دقیق و شبکه را تطبیق دهد. ساخت فاکتور یا دریافت HTTP 201 نشانهٔ پرداخت موفق نیست. این پکیج فقط نتیجهٔ بک‌اند را برای UI می‌خواند و هیچ نقشی در تحویل سفارش، استعلام مالی مستقیم، یا مدیریت رازهای پذیرنده ندارد.

در خطای صدور یا timeout، درخواست‌ها خودکار تکرار نمی‌شوند؛ ابتدا وضعیت سفارش را در بک‌اند استعلام کنید. نمونهٔ این بسته هیچ‌گونه پرداخت واقعی انجام نمی‌دهد.

## تست بدون تراکنش واقعی

```bash
dart pub get
dart test
dart run example/bitpal_checkout_example.dart
```

آزمون‌ها از callbackهای ساختگی برای هر سه مسیر و وضعیت سفارش استفاده می‌کنند و اعتبارسنجی URLهای نامعتبر را بررسی می‌کنند.

[شبیه‌ساز بیت‌پل](https://bitpal.pro/payment-simulator.html) · [راهنمای SDKها](https://github.com/bitpalprogateway-lab/bitpal-sdk) · [تماس با پشتیبانی](https://bitpal.pro/contact)

مجوز: MIT — dehnavi.

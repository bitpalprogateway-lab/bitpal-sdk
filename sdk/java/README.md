# درگاه پرداخت ارز دیجیتال و کارت‌به‌کارت بیت‌پل | Java & Kotlin SDK

کلاینت رسمی سمت سرور برای سه روش ساخت فاکتور، استعلام هر سرویس و تطبیق دقیق پرداخت. نسخهٔ 1.0.0 (MIT)، Java 17+، قابل استفاده در برنامه‌های Java و Kotlin روی JVM، از جمله Spring Boot و Ktor. [سایت بیت‌پل](https://bitpal.pro/) · [مستندات API](https://bitpal.pro/docs) · [ثبت‌نام پذیرنده](https://bitpal.pro/register) · [پشتیبانی](https://bitpal.pro/contact).

## نصب

مختصات Maven Central پس از تأیید namespace و انتشار اولین نسخه: `pro.bitpal:bitpal-sdk:1.0.0`. تا زمان تأیید انتشار، برای آزمایش از سورس همین مخزن استفاده کنید: از ریشهٔ مخزن `mvn -f sdk/java/pom.xml clean install`.

Maven:

```xml
<dependency>
  <groupId>pro.bitpal</groupId>
  <artifactId>bitpal-sdk</artifactId>
  <version>1.0.0</version>
</dependency>
```

Gradle (Kotlin DSL):

```kotlin
repositories { mavenCentral() }
dependencies { implementation("pro.bitpal:bitpal-sdk:1.0.0") }
```

## نمونهٔ سروری (Java)

```java
import pro.bitpal.sdk.BitPalClient;
import pro.bitpal.sdk.PaymentRequests.*;

var client = new BitPalClient(System.getenv("BITPAL_API_KEY"));
// مبلغ و شناسهٔ واقعی را از سفارش تأییدشدهٔ خود بخوانید؛ اجرای زیر فاکتور واقعی صادر می‌کند.
// var tether = client.createTether(new Tether("order-1", "25.125", Network.BEP20));
// var quote = client.createTetherFromToman(new TomanQuote("order-2", 1250000, Network.BEP20));
// var bank = client.createBankInvoice(new BankInvoice("order-3", "device-id", 1250000, Rail.card));
// var status = client.getPayment(savedPaymentId);
// var bankStatus = client.getBankInvoice(savedBankId);
```

مبلغ تتر را از **رشتهٔ ده‌دهی دقیق** بسازید، نه float/double. تومان عدد صحیح است. برای کارت‌به‌کارت مبلغ نهایی پاسخ `amountToman` را ذخیره کنید و در تومان‌به‌تتر مقدار دقیق USDT پاسخ را ملاک قرار دهید. لینک پرداخت فقط باید بر مبدأ ثابت `https://bitpal.pro` محدود باشد. ساخت فاکتور (`HTTP 201`) به معنی تأیید نیست.

### وب‌هوک و تأیید سمت سرور

```java
import pro.bitpal.sdk.PaymentVerification;
import java.nio.charset.StandardCharsets;
// متغیرهای زیر را از HTTP ورودی و رکورد معتبر سفارش بخوانید:
// boolean authentic = PaymentVerification.verifyWebhook(rawBodyBytes, signature,
//      System.getenv("BITPAL_WEBHOOK_SECRET").getBytes(StandardCharsets.UTF_8));
// if (authentic) {
//     boolean confirmed = client.verifyTether(savedPaymentId, savedOrderId, savedAmount, savedNetwork);
//     // یا client.verifyBank(savedBankId, savedOrderId, savedFinalPayableToman)
//     // ثبت اتمیک و تکرارناپذیر سفارش فقط در صورت تأیید و تطبیق همهٔ شناسه‌ها
// }
```

امضای معتبر فقط اصالت پیام را بررسی می‌کند. ابتدا HMAC-SHA256 را روی بایت‌های خام بررسی کنید، سپس شناسهٔ اعلان را ذخیره کنید، استعلام بگیرید و فقط در صورت تطبیق شناسهٔ فاکتور، سفارش، مبلغ دقیق، وضعیت نهایی (و شبکه و ارز برای تتر) پرداخت را یک‌بار ثبت کنید. رمز وب‌هوک با کلید API متفاوت است. هیچ‌یک را در اپ موبایل، مرورگر یا گزارش‌ها منتشر نکنید.

[نمونهٔ Kotlin](examples/ServerExample.kt) · [راهنمای Spring Boot و Ktor](examples/README.md) · [جزئیات API و نمونهٔ payload](https://github.com/bitpalprogateway-lab/bitpal-sdk/blob/main/docs/api-examples.md)

## آزمون بدون پول

`mvn -f sdk/java/pom.xml clean verify` آزمون‌های HTTP روی سرور loopback ساختگی، امضا، تطبیق مبلغ و رد redirect/شناسه‌های نامعتبر را اجرا و JAR، sources و javadoc را می‌سازد. هیچ درخواست پرداخت زنده انجام نمی‌شود. [شبیه‌ساز محلی](https://github.com/bitpalprogateway-lab/bitpal-sdk/tree/main/sandbox) برای تمرین مستقل API نیز در دسترس است.

در خطای شبکه یا timeout نتیجهٔ صدور ممکن است نامعلوم باشد. این SDK تلاش مجدد خودکار ندارد؛ قبل از صدور دوباره از وضعیت و سوابق سفارش مطمئن شوید. کلاینت به مبدأ HTTPS ثابت محدود است، redirect را نمی‌پذیرد، timeout دارد و پاسخ بیش از 1MiB را رد می‌کند؛ پیام خطا شامل بدنهٔ خام یا کلید نیست.

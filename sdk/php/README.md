# SDK بیت‌پل برای PHP

> برای پروژهٔ جدید از [بستهٔ مستقل BitPal PHP](https://github.com/bitpalprogateway-lab/bitpal-php) استفاده کنید. این صفحه مرجع نسخهٔ قبلی در مخزن چندزبانه است.

**پیش‌نیاز:** PHP 8.1 یا بالاتر، Composer 2 و افزونه‌های PHP `curl` و `json`. از ریشهٔ پروژه بسته را مستقیم از [Packagist](https://packagist.org/packages/bitpalprogateway-lab/bitpal-sdk) نصب کنید:

```bash
composer require bitpalprogateway-lab/bitpal-sdk:^0.1
```

```php
require 'vendor/autoload.php';

use BitPal\Sdk\Client;

$sdk = new Client((string) getenv('BITPAL_API_KEY'));
// $sdk->createTether($tetherPayload);
// $sdk->createTetherFromToman($tomanPayload);
// $sdk->createCardInvoice($cardPayload);
// $sdk->tetherStatus($confirmedPaymentId);
// $sdk->cardStatus($invoiceId);
```

فراخوانی‌ها را فقط در بک‌اند، بعد از احراز دسترسی کاربر به سفارش و محاسبهٔ مبلغ از اطلاعات ذخیره‌شده انجام دهید. SDK آدرس تولید را ثابت نگه می‌دارد، redirect و retry خودکار ندارد و پاسخ خام سرویس را در خطاها چاپ نمی‌کند. برای قرارداد ورودی، پاسخ و وب‌هوک [مرجع عمومی بیت‌پل](https://bitpal.pro/docs) را ببینید.

آزمون بدون اتصال زنده: `php sdk/php/tests/offline.php`.

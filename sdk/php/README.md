# SDK بیت‌پل برای PHP

PHP 8.1+ و افزونهٔ cURL. بعد از تعریف مخزن GitHub به‌عنوان منبع VCS در Composer، بستهٔ `bitpalprogateway-lab/bitpal-sdk` را نصب کنید. تا پیش از نخستین برچسب انتشار، از `dev-main` استفاده کنید.

```bash
composer config repositories.bitpal-sdk vcs https://github.com/bitpalprogateway-lab/bitpal-sdk
composer require bitpalprogateway-lab/bitpal-sdk:dev-main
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

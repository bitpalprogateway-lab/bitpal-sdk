# Maven Central — فرایند انتشار

این راهنما به صاحب حساب ناشر و کلید اختصاصی امضا مربوط است. کلید خصوصی GPG و رمز عبور را نه در مخزن، نه در چت و نه در فایل ZIP قرار دهید.

۱. در [Central Publisher Portal](https://central.sonatype.com/) وارد شوید و namespace `pro.bitpal` را طبق [راهنمای مالکیت DNS](https://central.sonatype.org/register/namespace/) تأیید کنید. رکورد TXT را فقط طبق مقدار دقیق ارائه‌شدهٔ Portal ثبت کنید.
۲. `mvn -f sdk/java/pom.xml clean verify` را اجرا کنید. JAR، source JAR و Javadoc JAR باید ساخته شوند و تست‌ها موفق باشند.
۳. یک کلید GPG اختصاصی که خودتان مجاز به استفاده از آن هستید انتخاب کنید؛ اگر کلید جدید لازم است، آن را در محیط محلی امن و با رمز محافظت کنید. fingerprint کامل کلید اصلی را با `gpg --list-secret-keys --with-fingerprint` مشاهده و فقط کلید عمومی آن را طبق [راهنمای امضا](https://central.sonatype.org/publish/requirements/gpg/) روی keyserver قابل دسترسی برای Sonatype منتشر کنید. کلید خصوصی هرگز منتشر نشود.
۴. از ریشهٔ مخزن اجرا کنید:

```sh
python3 sdk/java/scripts/central-bundle.py --fingerprint YOUR_PRIMARY_FINGERPRINT --output /tmp/bitpal-java-1.0.0.zip
```

اسکریپت فقط محلی است و هر artifact را امضا و بعد بررسی می‌کند. فایل ZIP شامل ساختار Maven، چهار artifact، امضا و checksum است و هیچ کلید یا رمز خصوصی ندارد. بعد از ساخت، محتوا و هش آن را بررسی کنید.
۵. برای انتشار دستی، در [Portal](https://central.sonatype.com/publishing) گزینه Publish Component و فایل ZIP را انتخاب کنید. وضعیت VALIDATED باید قبل از اقدام Publish بررسی شود. [راهنمای رسمی بارگذاری](https://central.sonatype.org/publish/publish-portal-upload/). انتشار Maven Central برگشت‌ناپذیر است؛ نسخهٔ منتشرشده را تغییر ندهید و برای اصلاح نسخهٔ جدید بدهید.
۶. بعد از انتشار، از `https://repo.maven.apache.org/maven2/pro/bitpal/bitpal-sdk/1.0.0/` صحت دریافت JAR و metadata را بررسی و در پروژهٔ تمیز `mvn` یا Gradle نصب را آزمون کنید. سپس تگ نسخه و مستندات عمومی را با همان commit هماهنگ کنید.

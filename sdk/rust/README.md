# SDK بیت‌پل برای Rust

بستهٔ رسمی [bitpal-client](https://crates.io/crates/bitpal-client) نسخهٔ 1.0.0 با مجوز MIT منتشر شده و سه عملیات ایجاد پرداخت و دو استعلام تکی را دارد. ورودی‌ها نوع‌دار و پاسخ‌ها JSON هستند.

کلید را در سرور نگه دارید. Client فقط به مبدأ ثابت HTTPS بیت‌پل درخواست می‌فرستد، Redirect را دنبال نمی‌کند و timeout دارد. خطای مبهم صدور را با ارسال مجدد خودکار دنبال نکنید. برای تطبیق USDT از محاسبه اعشاری دقیق استفاده کنید.

دستور آزمون: cargo test --manifest-path sdk/rust/Cargo.toml. درخواست‌ها فقط به mock محلی می‌روند؛ بارگیری اولیه وابستگی‌ها ممکن است اینترنت بخواهد.

[نمونهٔ Axum](../../frameworks/rust/README.md)

## نصب و نمونهٔ استفاده

نصب از crates.io در پروژهٔ Rust با Cargo و ویرایش 2021 یا بالاتر:

~~~sh
cargo add bitpal-client
~~~

یا در فایل `Cargo.toml`:

~~~toml
[dependencies]
bitpal-client = "1.0.0"
~~~

~~~rust
use bitpal_client::{Client, Network, TomanQuote};

async fn quote(
    key: &str, order_id: &str, toman: u64
) -> Result<serde_json::Value, bitpal_client::Error> {
    let client = Client::new(key)?;
    client.create_from_toman(&TomanQuote {
        order_id, amount_toman: toman, network: Network::BEP20
    }).await
}
~~~

تابع نمونهٔ بالا در صورت فراخوانی، روی حساب پذیرندهٔ واقعی فاکتور می‌سازد. کلید را فقط در سمت سرور و مبلغ را از سفارش تأییدشدهٔ خودتان بگیرید. برای دو مسیر دیگر از create_tether و create_bank_invoice استفاده کنید. نتیجهٔ صدور را به سفارش وصل کنید؛ موفقیت درخواست ساخت به معنی پرداخت نیست.

۱. امضای X-Signature را با verify_webhook روی بدنهٔ خام و رمز مستقل وب‌هوک مقایسه کنید.
۲. شناسهٔ اعلان را برای جلوگیری از پردازش دوباره ذخیره کنید و با tether_status یا bank_status همان فاکتور را مجدداً از سمت سرور استعلام بگیرید.
۳. با verify_tether_status یا verify_bank_status نتیجه را با شناسه‌ها و مبلغ ذخیره‌شده تطبیق دهید و ثبت سفارش را یک‌بار و اتمیک انجام دهید. این توابع جای ذخیرهٔ سفارش و کنترل تکرار برنامهٔ شما نیستند.

راهنمای API: https://bitpal.pro/docs

//! Server-side SDK for the public BitPal merchant API.

mod verify;
pub use verify::{verify_bank_status, verify_tether_status, verify_webhook};

use reqwest::{header::HeaderValue, redirect, Client as Http, Method};
use serde::Serialize;
use serde_json::Value;
use std::time::Duration;

#[derive(Debug)]
pub enum Error { InvalidKey, InvalidId, HttpStatus(u16), Transport, Response }
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result { write!(f, "BitPal: {self:?}") }
}
impl std::error::Error for Error {}

#[derive(Clone, Copy, Serialize)]
pub enum Network { BEP20, TRC20, ERC20 }
#[derive(Serialize)]
pub struct Tether<'a> {
    pub order_id: &'a str,
    pub amount: &'a str,
    pub network: Network,
    pub currency: Currency,
}
#[derive(Clone, Copy, Serialize)]
pub enum Currency { USDT }
#[derive(Serialize)]
pub struct TomanQuote<'a> {
    pub order_id: &'a str,
    pub amount_toman: u64,
    pub network: Network,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BankInvoice<'a> {
    pub order_id: &'a str,
    pub device_id: &'a str,
    pub amount_toman: u64,
    pub rail: Rail,
}
#[derive(Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Rail { Card, Shaba }

#[derive(Clone)]
pub struct Client { http: Http, key: HeaderValue, base: String }
impl Client {
    pub fn new(key: &str) -> Result<Self, Error> {
        Self::build(key, "https://bitpal.pro/api/v1".into())
    }
    fn build(key: &str, base: String) -> Result<Self, Error> {
        if key.is_empty() || key.bytes().any(|b| !b.is_ascii_graphic()) {
            return Err(Error::InvalidKey);
        }
        let mut key = HeaderValue::from_str(key).map_err(|_| Error::InvalidKey)?;
        key.set_sensitive(true);
        let http = Http::builder().redirect(redirect::Policy::none())
            .timeout(Duration::from_secs(15)).build().map_err(|_| Error::Transport)?;
        Ok(Self { http, key, base })
    }
    async fn request<B: Serialize + ?Sized>(
        &self, method: Method, path: &str, body: Option<&B>,
    ) -> Result<Value, Error> {
        let request = self.http.request(method, format!("{}{path}", self.base))
            .header("X-API-KEY", self.key.clone()).header("Accept", "application/json");
        let request = if let Some(body) = body { request.json(body) } else { request };
        let response = request.send().await.map_err(|_| Error::Transport)?;
        if !response.status().is_success() {
            return Err(Error::HttpStatus(response.status().as_u16()));
        }
        response.json().await.map_err(|_| Error::Response)
    }
    pub async fn create_tether(&self, body: &Tether<'_>) -> Result<Value, Error> {
        self.request(Method::POST, "/payment/create", Some(body)).await
    }
    pub async fn create_from_toman(&self, body: &TomanQuote<'_>) -> Result<Value, Error> {
        self.request(Method::POST, "/payment/create-from-toman", Some(body)).await
    }
    pub async fn create_bank_invoice(&self, body: &BankInvoice<'_>) -> Result<Value, Error> {
        self.request(Method::POST, "/card-to-card/invoices", Some(body)).await
    }
    pub async fn tether_status(&self, id: &str) -> Result<Value, Error> {
        if id.is_empty() || id.len() > 64 || !id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_') {
            return Err(Error::InvalidId);
        }
        self.request::<()>(Method::GET, &format!("/payments/{id}"), None).await
    }
    pub async fn bank_status(&self, id: u64) -> Result<Value, Error> {
        if id == 0 { return Err(Error::InvalidId); }
        self.request::<()>(Method::GET, &format!("/card-to-card/invoices/{id}"), None).await
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    use wiremock::{matchers::{body_json, header, method, path}, Mock, MockServer, ResponseTemplate};

    #[tokio::test]
    async fn verifies_all_five_operations_against_mock() {
        let server = MockServer::start().await;
        for (verb, endpoint, body) in [
            ("POST", "/payment/create", Some(json!({"order_id":"order","amount":"25","currency":"USDT","network":"BEP20"}))),
            ("POST", "/payment/create-from-toman", Some(json!({"order_id":"order","amount_toman":1250000,"network":"BEP20"}))),
            ("POST", "/card-to-card/invoices", Some(json!({"orderId":"order","deviceId":"0123456789abcdef0123456789abcdef","amountToman":1250000,"rail":"card"}))),
            ("GET", "/payments/PAY_1", None),
            ("GET", "/card-to-card/invoices/481", None),
        ] {
            let rule = Mock::given(method(verb)).and(path(format!("/api/v1{endpoint}")))
                .and(header("X-API-KEY", "example-only"));
            let rule = if let Some(body) = body { rule.and(body_json(body)) } else { rule };
            rule.respond_with(ResponseTemplate::new(if verb == "POST" { 201 } else { 200 }).set_body_json(json!({"sample":true}))).expect(1).mount(&server).await;
        }
        let c = Client::build("example-only", format!("{}/api/v1", server.uri())).unwrap();
        c.create_tether(&Tether { order_id:"order", amount:"25", network:Network::BEP20, currency:Currency::USDT }).await.unwrap();
        c.create_from_toman(&TomanQuote { order_id:"order",amount_toman:1250000,network:Network::BEP20 }).await.unwrap();
        c.create_bank_invoice(&BankInvoice { order_id:"order",device_id:"0123456789abcdef0123456789abcdef",amount_toman:1250000,rail:Rail::Card }).await.unwrap();
        c.tether_status("PAY_1").await.unwrap();
        c.bank_status(481).await.unwrap();
        assert!(matches!(c.tether_status("../PAY_1").await, Err(Error::InvalidId)));
    }

    #[tokio::test]
    async fn refuses_redirects() {
        let server = MockServer::start().await;
        let other = MockServer::start().await;
        Mock::given(method("GET")).respond_with(ResponseTemplate::new(200))
            .expect(0).mount(&other).await;
        Mock::given(method("GET")).and(path("/api/v1/payments/PAY_1"))
            .respond_with(ResponseTemplate::new(302).insert_header("Location", other.uri()))
            .expect(1).mount(&server).await;
        let c = Client::build("example-only", format!("{}/api/v1", server.uri())).unwrap();
        assert!(matches!(c.tether_status("PAY_1").await, Err(Error::HttpStatus(302))));
    }
}

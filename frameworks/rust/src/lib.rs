use axum::{routing::get, Router};
use bitpal_client::{BankInvoice, Client, Error, Rail};
use serde_json::Value;

#[derive(Clone)]
pub struct AppState { bitpal: Client }

impl AppState {
    pub fn new(merchant_key: &str) -> Result<Self, Error> {
        Ok(Self { bitpal: Client::new(merchant_key)? })
    }
}

/// Values come from a persisted, authorized and unpaid order, never directly from a public form.
pub struct AuthorizedOrder<'a> {
    pub reference: &'a str,
    pub amount_toman: u64,
}
pub async fn issue_bank_invoice(
    state: &AppState, order: &AuthorizedOrder<'_>, paired_device: &str,
) -> Result<Value, Error> {
    state.bitpal.create_bank_invoice(&BankInvoice {
        order_id: order.reference,
        device_id: paired_device,
        amount_toman: order.amount_toman,
        rail: Rail::Card,
    }).await
}

/// Public health response contains no configuration; no public payment route is registered.
pub fn router(state: AppState) -> Router {
    Router::<AppState>::new().route("/health", get(|| async { "ok" })).with_state(state)
}

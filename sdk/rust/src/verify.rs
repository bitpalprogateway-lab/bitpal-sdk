use hmac::{Hmac, Mac};
use serde_json::Value;
use sha2::Sha256;

/// Check the hexadecimal X-Signature against the exact, unparsed request bytes.
/// This does not establish an order match or prevent replay.
pub fn verify_webhook(body: &[u8], signature: &str, secret: &[u8]) -> bool {
    if secret.is_empty() || signature.len() != 64 { return false; }
    let Ok(tag) = hex::decode(signature) else { return false; };
    let Ok(mut mac) = Hmac::<Sha256>::new_from_slice(secret) else { return false; };
    mac.update(body);
    mac.verify_slice(&tag).is_ok()
}

/// Check a merchant-side inquiry against a saved, server-owned order.
pub fn verify_bank_status(response: &Value, id: u64, order_id: &str, payable_toman: u64) -> bool {
    let v = &response["data"];
    id > 0 && !order_id.is_empty() && payable_toman > 0
        && v["id"].as_u64() == Some(id)
        && v["order_id"].as_str() == Some(order_id)
        && v["status"].as_str() == Some("PAID")
        && v["amount_toman"].as_u64() == Some(payable_toman)
}

fn decimal(s: &str) -> Option<(&str, &str)> {
    let (a, b) = s.split_once('.').unwrap_or((s, ""));
    if a.is_empty() || (s.contains('.') && b.is_empty())
        || !a.bytes().chain(b.bytes()).all(|c| c.is_ascii_digit()) { return None; }
    Some((a.trim_start_matches('0'), b.trim_end_matches('0')))
}

/// Check confirmed USDT inquiry against the exact saved decimal amount,
/// payment and order identifiers, and merchant-selected network.
pub fn verify_tether_status(response: &Value, id: &str, order_id: &str, amount: &str, network: &str) -> bool {
    let v = &response["data"];
    let Some(expected) = decimal(amount) else { return false; };
    !id.is_empty() && !order_id.is_empty() && expected != ("", "")
        && matches!(network, "BEP20" | "ERC20" | "TRC20")
        && v["payment_id"].as_str() == Some(id)
        && v["order_id"].as_str() == Some(order_id)
        && v["status"].as_str() == Some("confirmed")
        && v["currency"].as_str() == Some("USDT")
        && v["network"].as_str() == Some(network)
        && v["amount"].as_str().and_then(decimal) == Some(expected)
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn exact_order_amount_network_and_terminal_state() {
        let payment = json!({"data":{"payment_id":"PAY_example","order_id":"order","status":"confirmed","amount":"25.00000000","currency":"USDT","network":"BEP20"}});
        assert!(verify_tether_status(&payment,"PAY_example","order","25","BEP20"));
        assert!(!verify_tether_status(&payment,"PAY_example","other","25","BEP20"));
        assert!(!verify_tether_status(&payment,"PAY_example","order","25.00000001","BEP20"));
        assert!(!verify_tether_status(&payment,"PAY_example","order","25","TRC20"));
        let card = json!({"data":{"id":481,"order_id":"order","status":"PAID","amount_toman":1250723}});
        assert!(verify_bank_status(&card,481,"order",1250723));
        assert!(!verify_bank_status(&card,481,"order",1250000));
    }

    #[test]
    fn webhook_standard_fixture() {
        let tag = "f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8";
        let body = b"The quick brown fox jumps over the lazy dog";
        assert!(verify_webhook(body,tag,b"key"));
        assert!(!verify_webhook(body,tag,b"other"));
        assert!(!verify_webhook(b"changed",tag,b"key"));
        assert!(!verify_webhook(body,"",b"key"));
    }
}

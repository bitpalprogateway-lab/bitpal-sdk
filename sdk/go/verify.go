package bitpal

import (
	"context"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"regexp"
	"strconv"
	"strings"
)

var decimalPattern = regexp.MustCompile(`^[0-9]{1,24}(\.[0-9]{1,24})?$`)
var integerPattern = regexp.MustCompile(`^[1-9][0-9]{0,19}$`)

// VerifyWebhook checks the hex X-Signature HMAC-SHA256 against the unchanged raw
// HTTP body in constant time. This does not establish payment or prevent replay.
func VerifyWebhook(body []byte, signature string, secret []byte) bool {
	if len(body) > maxBodyBytes || len(signature) != 64 || len(secret) == 0 {
		return false
	}
	tag, err := hex.DecodeString(signature)
	if err != nil {
		return false
	}
	mac := hmac.New(sha256.New, secret)
	mac.Write(body)
	return hmac.Equal(tag, mac.Sum(nil))
}

// Normalize equal decimal amounts without float parsing, exponent notation, or rounding.
// The result is deliberately strict and fail-closed on malformed or zero values.
func canonicalDecimal(s string) (string, bool) {
	if !decimalPattern.MatchString(s) {
		return "", false
	}
	parts := strings.SplitN(s, ".", 2)
	whole := strings.TrimLeft(parts[0], "0")
	if whole == "" {
		whole = "0"
	}
	if len(parts) == 1 {
		return whole, true
	}
	fraction := strings.TrimRight(parts[1], "0")
	if fraction == "" {
		return whole, true
	}
	return whole + "." + fraction, true
}
func positiveDecimal(s string) bool { d, ok := canonicalDecimal(s); return ok && d != "0" }

func inquiry(response Response) (Response, bool) {
	var fields Response
	if err := json.Unmarshal(response["data"], &fields); err != nil || fields == nil {
		return nil, false
	}
	if _, ok := stringField(fields["status"]); !ok {
		return nil, false
	}
	return fields, true
}
func stringField(raw json.RawMessage) (string, bool) {
	var s *string
	if json.Unmarshal(raw, &s) != nil || s == nil {
		return "", false
	}
	return *s, true
}
func sameString(fields Response, key, want string) bool {
	s, ok := stringField(fields[key])
	return ok && s == want
}
func integerField(raw json.RawMessage) (uint64, bool) {
	s := string(raw)
	if v, ok := stringField(raw); ok {
		s = v
	}
	if !integerPattern.MatchString(s) {
		return 0, false
	}
	n, err := strconv.ParseUint(s, 10, 64)
	return n, err == nil
}

// VerifyTetherStatus compares a merchant-owned saved order with the authenticated
// inquiry response. Only exact decimal amount, currency, network, identifiers and
// final status pass. Never pass webhook fields as the expected order values.
func VerifyTetherStatus(response Response, paymentID, orderID, amount string, network Network) bool {
	d, ok := canonicalDecimal(amount)
	if !ok || d == "0" || !paymentIDPattern.MatchString(paymentID) || !validOrder(orderID) || !network.valid() {
		return false
	}
	p, ok := inquiry(response)
	if !ok {
		return false
	}
	s, ok := stringField(p["amount"])
	if !ok {
		return false
	}
	got, ok := canonicalDecimal(s)
	return ok && got == d && sameString(p, "payment_id", paymentID) && sameString(p, "order_id", orderID) && sameString(p, "status", "confirmed") && sameString(p, "currency", "USDT") && sameString(p, "network", string(network))
}

// VerifyCardInvoiceStatus compares saved order, invoice and final payable Toman
// (not requestedToman) and requires the authenticated inquiry status PAID.
func VerifyCardInvoiceStatus(response Response, invoiceID uint64, orderID string, payableToman uint64) bool {
	if invoiceID == 0 || !validOrder(orderID) || payableToman == 0 {
		return false
	}
	p, ok := inquiry(response)
	if !ok {
		return false
	}
	id, idOK := integerField(p["id"])
	amount, amountOK := integerField(p["amount_toman"])
	return idOK && amountOK && id == invoiceID && amount == payableToman && sameString(p, "order_id", orderID) && sameString(p, "status", "PAID")
}

// VerifyTether makes an authenticated inquiry and compares it with a saved order.
// Return false without completing the order for pending, mismatched or malformed data.
func (c *Client) VerifyTether(ctx context.Context, paymentID, orderID, amount string, network Network) (bool, error) {
	if !validOrder(orderID) || !positiveDecimal(amount) || !network.valid() {
		return false, ErrInvalidInput
	}
	res, err := c.GetPayment(ctx, paymentID)
	if err != nil {
		return false, err
	}
	return VerifyTetherStatus(res, paymentID, orderID, amount, network), nil
}

// VerifyCardInvoice makes an authenticated inquiry and checks the exact saved payable amount.
func (c *Client) VerifyCardInvoice(ctx context.Context, invoiceID uint64, orderID string, payableToman uint64) (bool, error) {
	if !validOrder(orderID) || payableToman == 0 {
		return false, ErrInvalidInput
	}
	res, err := c.GetCardInvoice(ctx, invoiceID)
	if err != nil {
		return false, err
	}
	return VerifyCardInvoiceStatus(res, invoiceID, orderID, payableToman), nil
}

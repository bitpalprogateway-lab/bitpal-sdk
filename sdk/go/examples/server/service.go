// Package server demonstrates safe service integration using net/http without
// creating public routes or a real order. Use the same service in Gin, Echo or Fiber.
package server

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"net/http"

	bitpal "github.com/bitpalprogateway-lab/bitpal-sdk/sdk/go"
)

// SavedCardOrder must be loaded from a server-owned order record.
type SavedCardOrder struct {
	OrderID        string
	DeviceID       string
	InvoiceID      uint64
	RequestedToman uint64
	PayableToman   uint64
}

// IssueCardCheckout must be called only after authentication, authorization and
// checks that the saved order actually needs a new invoice. Persist response ID
// and final payable amount before exposing a checkout URL to the customer.
func IssueCardCheckout(ctx context.Context, client *bitpal.Client, order SavedCardOrder) (bitpal.Response, error) {
	return client.CreateCardInvoice(ctx, bitpal.CardInvoiceRequest{OrderID: order.OrderID, DeviceID: order.DeviceID, AmountToman: order.RequestedToman, Rail: bitpal.Card, TrackingMode: "coded"})
}

// VerifySavedCardNotice accepts the raw signed webhook body for the correct service,
// then checks its event and saved identifiers and re-queries that invoice. The host
// must load the matching saved order and atomically deduplicate/apply the payment.
// This helper does not record receipt or complete an order.
func VerifySavedCardNotice(r *http.Request, client *bitpal.Client, order SavedCardOrder, secret []byte) (bool, error) {
	const limit = 1 << 20
	body, err := io.ReadAll(io.LimitReader(r.Body, limit+1))
	if err != nil || len(body) > limit {
		return false, errors.New("invalid webhook body")
	}
	if !bitpal.VerifyWebhook(body, r.Header.Get("X-Signature"), secret) {
		return false, errors.New("invalid webhook signature")
	}
	var event struct {
		Event       string `json:"event"`
		InvoiceID   uint64 `json:"invoiceId"`
		OrderID     string `json:"orderId"`
		AmountToman uint64 `json:"amountToman"`
	}
	if json.Unmarshal(body, &event) != nil || event.Event != "card_to_card.invoice.paid" || event.InvoiceID == 0 || event.InvoiceID != order.InvoiceID || event.OrderID == "" || event.OrderID != order.OrderID || event.AmountToman == 0 || event.AmountToman != order.PayableToman {
		return false, errors.New("webhook does not match saved order")
	}
	return client.VerifyCardInvoice(r.Context(), order.InvoiceID, order.OrderID, order.PayableToman)
}

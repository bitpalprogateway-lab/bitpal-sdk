package server

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestSignedUnrelatedEventRejectedBeforeInquiry(t *testing.T) {
	secret := []byte("test-key")
	raw := `{"event":"card_to_card.invoice.paid","invoiceId":99,"orderId":"other","amountToman":1250723}`
	mac := hmac.New(sha256.New, secret)
	mac.Write([]byte(raw))
	req := httptest.NewRequest("POST", "https://merchant.invalid/webhook", strings.NewReader(raw))
	req.Header.Set("X-Signature", hex.EncodeToString(mac.Sum(nil)))
	// No real client, because unrelated signed notices must fail before any inquiry.
	ok, err := VerifySavedCardNotice(req, nil, SavedCardOrder{OrderID: "order", InvoiceID: 481, PayableToman: 1250723}, secret)
	if ok || err == nil || err.Error() != "webhook does not match saved order" {
		t.Fatalf("unexpected result %v %v", ok, err)
	}
}

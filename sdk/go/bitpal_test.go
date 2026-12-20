package bitpal

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
	"time"
)

func mockClient(t *testing.T, handler http.HandlerFunc) *Client {
	t.Helper()
	server := httptest.NewServer(handler)
	t.Cleanup(server.Close)
	c, err := newClient("demo-key", server.URL+"/api/v1", time.Second, nil)
	if err != nil {
		t.Fatal(err)
	}
	return c
}

func TestFiveMerchantOperations(t *testing.T) {
	expected := []struct{ method, path, body, response string }{
		{"POST", "/api/v1/payment/create", `{"order_id":"order-1","amount":"25.12345678","network":"BEP20","currency":"USDT","language":"fa"}`, `{"payment_id":"PAY_1","payment":{"amount":"25.12345678"}}`},
		{"POST", "/api/v1/payment/create-from-toman", `{"order_id":"order-2","amount_toman":1250000,"network":"TRC20"}`, `{"payment_id":"PAY_2","quote":{"amount_usdt":"12.500000"}}`},
		{"POST", "/api/v1/card-to-card/invoices", `{"orderId":"order-3","deviceId":"demo-device","amountToman":1250000,"rail":"card","trackingMode":"coded","expiresInMinutes":30}`, `{"id":481,"amountToman":1250723,"checkoutPath":"/card-pay/demo"}`},
		{"GET", "/api/v1/payments/PAY_1", "", `{"data":{"payment_id":"PAY_1","order_id":"order-1","status":"confirmed","amount":"25.12345678","currency":"USDT","network":"BEP20"}}`},
		{"GET", "/api/v1/card-to-card/invoices/481", "", `{"data":{"id":481,"order_id":"order-3","status":"PAID","amount_toman":1250723}}`},
	}
	n := 0
	c := mockClient(t, func(w http.ResponseWriter, r *http.Request) {
		if n >= len(expected) {
			t.Error("unexpected request")
			http.Error(w, "unexpected", 400)
			return
		}
		e := expected[n]
		n++
		if r.Method != e.method || r.URL.Path != e.path || r.Header.Get("X-API-KEY") != "demo-key" || r.Header.Get("Accept") != "application/json" {
			t.Errorf("bad request method or endpoint or header: %s %s", r.Method, r.URL.Path)
		}
		if e.body != "" {
			var got, want map[string]any
			d := json.NewDecoder(r.Body)
			d.UseNumber()
			if d.Decode(&got) != nil {
				t.Error("malformed request")
			}
			d = json.NewDecoder(strings.NewReader(e.body))
			d.UseNumber()
			_ = d.Decode(&want)
			if !reflect.DeepEqual(got, want) {
				t.Errorf("wrong body: %#v", got)
			}
			if r.Header.Get("Content-Type") != "application/json" {
				t.Error("content type")
			}
			w.WriteHeader(201)
		}
		fmt.Fprint(w, e.response)
	})
	ctx := context.Background()
	if _, err := c.CreateTether(ctx, TetherRequest{OrderID: "order-1", Amount: "25.12345678", Network: BEP20, Language: "fa"}); err != nil {
		t.Fatal(err)
	}
	if _, err := c.CreateFromToman(ctx, TomanRequest{OrderID: "order-2", AmountToman: 1250000, Network: TRC20}); err != nil {
		t.Fatal(err)
	}
	if _, err := c.CreateCardInvoice(ctx, CardInvoiceRequest{OrderID: "order-3", DeviceID: "demo-device", AmountToman: 1250000, Rail: Card, TrackingMode: "coded", ExpiresInMinutes: 30}); err != nil {
		t.Fatal(err)
	}
	if ok, err := c.VerifyTether(ctx, "PAY_1", "order-1", "25.12345678", BEP20); err != nil || !ok {
		t.Fatalf("verify tether %v %v", ok, err)
	}
	if ok, err := c.VerifyCardInvoice(ctx, 481, "order-3", 1250723); err != nil || !ok {
		t.Fatalf("verify card %v %v", ok, err)
	}
	if n != len(expected) {
		t.Fatalf("got %d requests", n)
	}
}

func TestInvalidInputNeverSent(t *testing.T) {
	c := mockClient(t, func(w http.ResponseWriter, r *http.Request) { t.Error("invalid input reached API"); w.WriteHeader(400) })
	ctx := context.Background()
	for _, id := range []string{"", "../PAY_1", "PAY_1?leak=yes", strings.Repeat("a", 65), "a/b", "a%2fb"} {
		if _, err := c.GetPayment(ctx, id); !errors.Is(err, ErrInvalidInput) {
			t.Errorf("invalid ID %q: %v", id, err)
		}
	}
	if _, err := c.GetCardInvoice(ctx, 0); !errors.Is(err, ErrInvalidInput) {
		t.Error(err)
	}
	for _, amount := range []string{"", "-1", "0.000", "0", "1e3", "NaN", "1.", "+1", "1.2.3", "1,000"} {
		if _, err := c.CreateTether(ctx, TetherRequest{OrderID: "order", Amount: amount, Network: BEP20}); !errors.Is(err, ErrInvalidInput) {
			t.Errorf("invalid amount %q: %v", amount, err)
		}
	}
	if _, err := c.CreateTether(ctx, TetherRequest{OrderID: "order", Amount: "1", Network: "other"}); !errors.Is(err, ErrInvalidInput) {
		t.Error(err)
	}
	if _, err := c.CreateFromToman(ctx, TomanRequest{OrderID: "", AmountToman: 1, Network: BEP20}); !errors.Is(err, ErrInvalidInput) {
		t.Error(err)
	}
	if _, err := c.CreateCardInvoice(ctx, CardInvoiceRequest{OrderID: "order", AmountToman: 1, DeviceID: "dev", ExpiresInMinutes: 31}); !errors.Is(err, ErrInvalidInput) {
		t.Error(err)
	}
	for _, key := range []string{"", "foo\r\nX-Leak: true", "space key"} {
		if _, err := NewClient(key); !errors.Is(err, ErrInvalidInput) {
			t.Errorf("invalid key accepted")
		}
	}
	if _, err := NewClientWithTimeout("example", 0); !errors.Is(err, ErrInvalidInput) {
		t.Error(err)
	}
	if c, err := NewClient("never-log-secret"); err != nil || strings.Contains(fmt.Sprintf("%v %#v %+v", c, c, c), "never-log-secret") {
		t.Fatal("key in formatted client")
	}
}

func TestNoRedirectAndNoErrorBodyLeak(t *testing.T) {
	destination := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) { t.Error("redirect followed") }))
	defer destination.Close()
	c := mockClient(t, func(w http.ResponseWriter, r *http.Request) {
		http.Redirect(w, r, destination.URL+"/?secret=never-log", 302)
	})
	_, err := c.GetPayment(context.Background(), "PAY_1")
	var status *HTTPError
	if !errors.As(err, &status) || status.StatusCode != 302 || strings.Contains(err.Error(), "never-log") {
		t.Fatalf("bad redirect result %v", err)
	}
	c = mockClient(t, func(w http.ResponseWriter, r *http.Request) { w.WriteHeader(422); fmt.Fprint(w, "never-log-secret") })
	_, err = c.CreateTether(context.Background(), TetherRequest{OrderID: "order", Amount: "1", Network: TRC20})
	if !errors.As(err, &status) || status.StatusCode != 422 || strings.Contains(err.Error(), "never-log") {
		t.Fatalf("bad error result %v", err)
	}
}

func TestResponseSizeAndShape(t *testing.T) {
	for _, body := range []string{"null", "[1,2]", "{} garbage", `{"secret":"` + strings.Repeat("x", maxBodyBytes) + `"}`} {
		c := mockClient(t, func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, body) })
		if _, err := c.GetPayment(context.Background(), "PAY_1"); !errors.Is(err, ErrResponse) {
			t.Errorf("expected invalid response, got %v", err)
		}
	}
	// RawMessage preserves integer exactness even beyond the JavaScript safe integer range.
	c := mockClient(t, func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, `{"amountToman":9007199254740993}`) })
	r, err := c.GetPayment(context.Background(), "PAY_1")
	if err != nil || string(r["amountToman"]) != "9007199254740993" {
		t.Fatalf("unexpected exact data %v %v", r, err)
	}
}

func TestCheckoutURLFixedOrigin(t *testing.T) {
	for _, raw := range []string{"https://bitpal.pro.evil.org/pay/a", "http://bitpal.pro/pay/a", "https://bitpal.pro@evil.org/pay/a", "//evil.org/pay/a", "https://bitpal.pro:123/pay/a"} {
		if _, err := TetherCheckoutURL(raw); !errors.Is(err, ErrInvalidInput) {
			t.Errorf("unsafe tether URL %s", raw)
		}
	}
	for _, raw := range []string{"//evil.org/card-pay/a", "https://evil.org/card-pay/a", "/card-pay/../admin", "/card-pay/%2e%2e/admin", "/card-pay/%5cevil", "/card-pay/"} {
		if _, err := CardCheckoutURL(raw); !errors.Is(err, ErrInvalidInput) {
			t.Errorf("unsafe card URL %s", raw)
		}
	}
	if got, err := TetherCheckoutURL("https://bitpal.pro/pay/PAY_1"); err != nil || got != "https://bitpal.pro/pay/PAY_1" {
		t.Fatalf("%q %v", got, err)
	}
	if got, err := CardCheckoutURL("/card-pay/demo"); err != nil || got != "https://bitpal.pro/card-pay/demo" {
		t.Fatalf("%q %v", got, err)
	}
}

func decode(t *testing.T, s string) Response {
	t.Helper()
	var v Response
	if err := json.Unmarshal([]byte(s), &v); err != nil {
		t.Fatal(err)
	}
	return v
}
func TestReconciliationFailsClosed(t *testing.T) {
	r := decode(t, `{"data":{"payment_id":"PAY_1","order_id":"order","status":"confirmed","amount":"25.00000000","currency":"USDT","network":"BEP20"}}`)
	if !VerifyTetherStatus(r, "PAY_1", "order", "025.0", BEP20) {
		t.Fatal("exact decimal mismatch")
	}
	for _, pair := range [][2]string{{"PAY_1", "PAY_2"}, {"order", "wrong"}, {"confirmed", "pending"}, {"25.00000000", "25.00000001"}, {"USDT", "USDC"}, {"BEP20", "TRC20"}} {
		outer := decode(t, `{"data":`+strings.Replace(string(r["data"]), pair[0], pair[1], 1)+`}`)
		if VerifyTetherStatus(outer, "PAY_1", "order", "25", BEP20) {
			t.Errorf("tether mismatch accepted: %s", pair[0])
		}
	}
	if VerifyTetherStatus(r, "PAY_1", "order", "25e0", BEP20) || VerifyTetherStatus(nil, "PAY_1", "order", "25", BEP20) {
		t.Error("malformed/invalid decimal accepted")
	}
	for _, body := range []string{`{"data":{"id":481,"order_id":"order","status":"PAID","amount_toman":1250723}}`, `{"data":{"id":"481","order_id":"order","status":"PAID","amount_toman":"1250723"}}`} {
		p := decode(t, body)
		if !VerifyCardInvoiceStatus(p, 481, "order", 1250723) || VerifyCardInvoiceStatus(p, 481, "order", 1250000) || VerifyCardInvoiceStatus(p, 482, "order", 1250723) || VerifyCardInvoiceStatus(p, 481, "wrong", 1250723) {
			t.Error("bank amount/identity mismatch")
		}
	}
	for _, body := range []string{`{"data":{"id":481,"order_id":"order","status":"OPEN","amount_toman":1250723}}`, `{"data":{"id":481,"order_id":"order","status":"PAID","amount_toman":1250723.0}}`, `{"data":{"id":481,"order_id":"order","state":"PAID","amount_toman":1250723}}`, `{"data":{"id":481,"order_id":"order","status":"PAID","amount_toman":true}}`} {
		if VerifyCardInvoiceStatus(decode(t, body), 481, "order", 1250723) {
			t.Errorf("non-final/invalid invoice accepted: %s", body)
		}
	}
}

func TestVerifyWebhookRawBytes(t *testing.T) {
	body := []byte("The quick brown fox jumps over the lazy dog")
	sig := "f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8"
	if !VerifyWebhook(body, sig, []byte("key")) || !VerifyWebhook(body, strings.ToUpper(sig), []byte("key")) {
		t.Fatal("valid HMAC failed")
	}
	if VerifyWebhook(append(body, ' '), sig, []byte("key")) || VerifyWebhook(body, sig, []byte("wrong")) || VerifyWebhook(body, sig, nil) || VerifyWebhook(body, "invalid", []byte("key")) || VerifyWebhook(make([]byte, maxBodyBytes+1), sig, []byte("key")) {
		t.Fatal("invalid HMAC accepted")
	}
}

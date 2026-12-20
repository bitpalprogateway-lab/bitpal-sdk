// Package bitpal provides a server-side client for the BitPal merchant API.
// Keep merchant keys on the server; a successful invoice creation is not a payment confirmation.
package bitpal

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"regexp"
	"strconv"
	"strings"
	"time"
)

const (
	apiBase        = "https://bitpal.pro/api/v1"
	checkoutOrigin = "https://bitpal.pro"
	maxBodyBytes   = 1 << 20
	defaultTimeout = 15 * time.Second
)

var (
	ErrInvalidInput  = errors.New("bitpal: invalid input")
	ErrTransport     = errors.New("bitpal: request unavailable")
	ErrResponse      = errors.New("bitpal: invalid response")
	keyPattern       = regexp.MustCompile(`^[!-~]{1,512}$`)
	paymentIDPattern = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)
)

// HTTPError exposes only the status code, never the secret API key or response body.
type HTTPError struct{ StatusCode int }

func (e *HTTPError) Error() string { return fmt.Sprintf("bitpal: HTTP %d", e.StatusCode) }

// Network identifies a supported USDT blockchain network.
type Network string

const (
	BEP20 Network = "BEP20"
	TRC20 Network = "TRC20"
	ERC20 Network = "ERC20"
)

func (n Network) valid() bool { return n == BEP20 || n == TRC20 || n == ERC20 }

// TetherRequest creates an invoice priced in USDT. Amount is exact decimal text,
// never a floating-point calculation. Currency is always USDT.
type TetherRequest struct {
	OrderID       string  `json:"order_id"`
	Amount        string  `json:"amount"`
	Network       Network `json:"network"`
	ShopID        string  `json:"shop_id,omitempty"`
	Description   string  `json:"description,omitempty"`
	Language      string  `json:"language,omitempty"`
	CustomerPhone string  `json:"customer_phone,omitempty"`
}

// TomanRequest creates a USDT invoice for an integer number of Toman (not Rial).
// BitPal calculates the exact exchange quote; the merchant must save the returned amount.
type TomanRequest struct {
	OrderID     string  `json:"order_id"`
	AmountToman uint64  `json:"amount_toman"`
	Network     Network `json:"network"`
	Language    string  `json:"language,omitempty"`
}

// Rail controls the banking method. An empty value leaves the choice to the API.
type Rail string

const (
	Card  Rail = "card"
	Shaba Rail = "shaba"
)

// CardInvoiceRequest issues a banking invoice. The returned payable AmountToman
// can differ from the requested amount; save it for exact reconciliation.
type CardInvoiceRequest struct {
	OrderID          string `json:"orderId"`
	DeviceID         string `json:"deviceId"`
	ShopID           string `json:"shopId,omitempty"`
	AmountToman      uint64 `json:"amountToman"`
	Rail             Rail   `json:"rail,omitempty"`
	TrackingMode     string `json:"trackingMode,omitempty"`
	Distribution     string `json:"distribution,omitempty"`
	ExpiresInMinutes int    `json:"expiresInMinutes,omitempty"`
}

// Response keeps every JSON field without rounding numbers. Decode the fields you
// need into typed structs with json.Unmarshal. Unrecognized fields are retained.
type Response map[string]json.RawMessage

// Client is safe for concurrent use. NewClient always uses the fixed BitPal HTTPS origin.
// Requests have a finite timeout, never follow redirects, and never retry POSTs automatically.
type Client struct {
	key  string
	base string
	http *http.Client
}

func NewClient(key string) (*Client, error) { return newClient(key, apiBase, defaultTimeout, nil) }

// NewClientWithTimeout creates a client with a custom timeout between 1 ms and 60 s.
func NewClientWithTimeout(key string, timeout time.Duration) (*Client, error) {
	return newClient(key, apiBase, timeout, nil)
}

// The private constructor permits isolated local HTTP mocks; callers cannot redirect API traffic.
func newClient(key, base string, timeout time.Duration, transport http.RoundTripper) (*Client, error) {
	if !keyPattern.MatchString(key) || timeout < time.Millisecond || timeout > 60*time.Second {
		return nil, ErrInvalidInput
	}
	if transport == nil {
		transport = http.DefaultTransport
	}
	return &Client{key: key, base: base, http: &http.Client{
		Transport: transport, Timeout: timeout,
		CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse },
	}}, nil
}

// String and GoString deliberately omit the API key from ordinary formatted logs.
func (*Client) String() string   { return "BitPal client" }
func (*Client) GoString() string { return "BitPal client" }

func (c *Client) request(ctx context.Context, method, path string, body any) (Response, error) {
	if c == nil || c.http == nil || c.key == "" || ctx == nil {
		return nil, ErrInvalidInput
	}
	var reader io.Reader
	if body != nil {
		encoded, err := json.Marshal(body)
		if err != nil {
			return nil, ErrInvalidInput
		}
		if len(encoded) > maxBodyBytes {
			return nil, ErrInvalidInput
		}
		reader = bytes.NewReader(encoded)
	}
	req, err := http.NewRequestWithContext(ctx, method, c.base+path, reader)
	if err != nil {
		return nil, ErrInvalidInput
	}
	req.Header.Set("Accept", "application/json")
	req.Header.Set("X-API-KEY", c.key)
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
	}
	res, err := c.http.Do(req)
	if err != nil {
		return nil, ErrTransport
	}
	defer res.Body.Close()
	if res.StatusCode < 200 || res.StatusCode >= 300 {
		return nil, &HTTPError{StatusCode: res.StatusCode}
	}
	raw, err := io.ReadAll(io.LimitReader(res.Body, maxBodyBytes+1))
	if err != nil || len(raw) > maxBodyBytes || !json.Valid(raw) {
		return nil, ErrResponse
	}
	var value Response
	if err := json.Unmarshal(raw, &value); err != nil || value == nil {
		return nil, ErrResponse
	}
	return value, nil
}

func validOrder(id string) bool   { return strings.TrimSpace(id) != "" }
func validLanguage(s string) bool { return s == "" || s == "fa" || s == "ar" || s == "en" }

// CreateTether creates a USDT payment directly. It does not confirm payment.
func (c *Client) CreateTether(ctx context.Context, body TetherRequest) (Response, error) {
	if !validOrder(body.OrderID) || !positiveDecimal(body.Amount) || !body.Network.valid() || !validLanguage(body.Language) {
		return nil, ErrInvalidInput
	}
	payload := struct {
		TetherRequest
		Currency string `json:"currency"`
	}{body, "USDT"}
	return c.request(ctx, http.MethodPost, "/payment/create", payload)
}

// CreateFromToman creates a USDT payment based on an integer Toman amount.
func (c *Client) CreateFromToman(ctx context.Context, body TomanRequest) (Response, error) {
	if !validOrder(body.OrderID) || body.AmountToman == 0 || !body.Network.valid() || !validLanguage(body.Language) {
		return nil, ErrInvalidInput
	}
	return c.request(ctx, http.MethodPost, "/payment/create-from-toman", body)
}

// CreateCardInvoice creates a card-to-card or Shaba invoice.
func (c *Client) CreateCardInvoice(ctx context.Context, body CardInvoiceRequest) (Response, error) {
	if !validOrder(body.OrderID) || strings.TrimSpace(body.DeviceID) == "" || body.AmountToman == 0 ||
		(body.Rail != "" && body.Rail != Card && body.Rail != Shaba) ||
		(body.TrackingMode != "" && body.TrackingMode != "exact" && body.TrackingMode != "coded") ||
		(body.Distribution != "" && body.Distribution != "same" && body.Distribution != "multiple") ||
		(body.ExpiresInMinutes != 0 && (body.ExpiresInMinutes < 10 || body.ExpiresInMinutes > 30)) {
		return nil, ErrInvalidInput
	}
	return c.request(ctx, http.MethodPost, "/card-to-card/invoices", body)
}

// GetPayment retrieves a single USDT payment by its original payment ID.
func (c *Client) GetPayment(ctx context.Context, id string) (Response, error) {
	if !paymentIDPattern.MatchString(id) {
		return nil, ErrInvalidInput
	}
	return c.request(ctx, http.MethodGet, "/payments/"+id, nil)
}

// GetCardInvoice retrieves a single banking invoice by its numeric ID.
func (c *Client) GetCardInvoice(ctx context.Context, id uint64) (Response, error) {
	if id == 0 {
		return nil, ErrInvalidInput
	}
	return c.request(ctx, http.MethodGet, "/card-to-card/invoices/"+strconv.FormatUint(id, 10), nil)
}

// TetherCheckoutURL accepts only an HTTPS payment URL on the official BitPal host.
func TetherCheckoutURL(raw string) (string, error) {
	u, err := url.Parse(raw)
	if err != nil || u.Scheme != "https" || u.Host != "bitpal.pro" || u.User != nil || u.Opaque != "" || u.Fragment != "" || u.Path == "" || strings.Contains(u.Path, "\\") {
		return "", ErrInvalidInput
	}
	return u.String(), nil
}

// CardCheckoutURL converts the relative checkoutPath to the fixed BitPal HTTPS host.
func CardCheckoutURL(raw string) (string, error) {
	u, err := url.Parse(raw)
	if err != nil || u.IsAbs() || u.Host != "" || u.User != nil || u.Opaque != "" || u.Fragment != "" || !strings.HasPrefix(u.Path, "/card-pay/") || len(u.Path) <= len("/card-pay/") || strings.Contains(u.Path, "\\") {
		return "", ErrInvalidInput
	}
	for _, part := range strings.Split(u.Path, "/") {
		if part == ".." || part == "." {
			return "", ErrInvalidInput
		}
	}
	return checkoutOrigin + u.String(), nil
}

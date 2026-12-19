package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"time"
)

func run() error {
	base, key := "http://127.0.0.1:8765/api/v1/", "example-only"
	if os.Getenv("BITPAL_LIVE") == "1" {
		base, key = "https://bitpal.pro/api/v1/", os.Getenv("BITPAL_API_KEY")
		if key == "" {
			return fmt.Errorf("BITPAL_API_KEY required")
		}
	}
	fixtureFile := "fixtures.json"
	if os.Getenv("BITPAL_LIVE") == "1" {
		fixtureFile = os.Getenv("BITPAL_REQUESTS_FILE")
		if fixtureFile == "" { return fmt.Errorf("an explicit BITPAL_REQUESTS_FILE is required for live requests") }
	}
	raw, err := os.ReadFile(fixtureFile)
	if err != nil {
		return err
	}
	var fixtures []struct {
		Path string
		Body json.RawMessage
	}
	if err := json.Unmarshal(raw, &fixtures); err != nil {
		return err
	}
	client := &http.Client{Timeout: 15 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	for _, f := range fixtures {
		if f.Path != "payment/create" && f.Path != "payment/create-from-toman" && f.Path != "card-to-card/invoices" {
			return fmt.Errorf("unsupported operation: %s", f.Path)
		}
		req, err := http.NewRequest(http.MethodPost, base+f.Path, bytes.NewReader(f.Body))
		if err != nil {
			return err
		}
		req.Header.Set("X-API-KEY", key)
		req.Header.Set("Accept", "application/json")
		req.Header.Set("Content-Type", "application/json")
		res, err := client.Do(req)
		if err != nil {
			return err
		}
		if res.StatusCode < 200 || res.StatusCode >= 300 {
			res.Body.Close()
			return fmt.Errorf("API HTTP %d", res.StatusCode)
		}
		var payload map[string]any
		err = json.NewDecoder(res.Body).Decode(&payload)
		res.Body.Close()
		if err != nil {
			return err
		}
		fmt.Println(f.Path + ": response received")
	}
	return nil
}

func main() {
	if err := run(); err != nil {
		log.Fatal(err)
	}
}

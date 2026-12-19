"""BitPal v1 merchant client; stdlib only. No automatic retries."""
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

__all__ = ["BitPal", "BitPalError"]
_BASE = "https://bitpal.pro/api/v1/"


class BitPalError(RuntimeError):
    def __init__(self, status=None):
        self.status = status
        super().__init__(f"BitPal HTTP {status}" if status else "BitPal response unavailable or invalid")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class BitPal:
    def __init__(self, api_key, timeout=15):
        if not isinstance(api_key, str) or not re.fullmatch(r"[!-~]{1,512}", api_key):
            raise ValueError("Invalid BitPal API key")
        if not 0 < timeout <= 60:
            raise ValueError("timeout must be between 0 and 60 seconds")
        self._key = api_key
        self._timeout = timeout
        self._opener = build_opener(_NoRedirect())

    def _request(self, method, path, body=None):
        headers = {"Accept": "application/json", "X-API-KEY": self._key}
        raw = None
        if body is not None:
            raw = json.dumps(body, allow_nan=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = Request(_BASE + path, data=raw, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=self._timeout) as response:
                raw = response.read(1_048_577)
            if len(raw) > 1_048_576:
                raise BitPalError()
            value = json.loads(raw)
        except HTTPError as exc:
            code = exc.code
            exc.close()
            raise BitPalError(code) from None
        except (URLError, OSError, UnicodeError, ValueError):
            raise BitPalError() from None
        if not isinstance(value, dict):
            raise BitPalError()
        return value

    def create_tether(self, body):
        return self._request("POST", "payment/create", body)

    def create_tether_from_toman(self, body):
        return self._request("POST", "payment/create-from-toman", body)

    def create_card_invoice(self, body):
        return self._request("POST", "card-to-card/invoices", body)

    def get_payment(self, payment_id):
        if not isinstance(payment_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", payment_id):
            raise ValueError("Invalid payment ID")
        return self._request("GET", "payments/" + payment_id)

    def get_card_invoice(self, invoice_id):
        if type(invoice_id) is not int or invoice_id <= 0:
            raise ValueError("Invalid invoice ID")
        return self._request("GET", f"card-to-card/invoices/{invoice_id}")

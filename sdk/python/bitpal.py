"""BitPal v1 merchant client; stdlib only. No automatic retries."""
import hashlib
import hmac
import json
import re
from decimal import Decimal
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

__all__ = ["BitPal", "BitPalError", "verify_webhook"]
__version__ = "1.0.0"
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

    @staticmethod
    def _inquiry(response):
        data = response.get("data") if isinstance(response, dict) else None
        if not isinstance(data, dict) or not isinstance(data.get("status"), str):
            raise BitPalError()
        return data

    @staticmethod
    def _verification(payment, matches, final_status):
        if not matches:
            return {"confirmed": False, "reason": "mismatch", "payment": payment}
        if payment["status"] != final_status:
            return {"confirmed": False, "reason": "not_confirmed", "payment": payment}
        return {"confirmed": True, "payment": payment}

    def verify_tether(self, *, payment_id, order_id, amount, network):
        """Check exact USDT amount (decimal string or Decimal) and final state."""
        amount = _decimal(amount)
        if not isinstance(order_id, str) or not order_id.strip() or amount is None or amount <= 0 or network not in ("BEP20", "TRC20", "ERC20"):
            raise ValueError("Expected order, positive USDT amount and network are required")
        p = self._inquiry(self.get_payment(payment_id))
        return self._verification(p, p.get("payment_id") == payment_id and p.get("order_id") == order_id
                                  and p.get("currency") == "USDT" and p.get("network") == network
                                  and isinstance(p.get("amount"), str) and _decimal(p["amount"]) == amount, "confirmed")

    def verify_card_invoice(self, *, invoice_id, order_id, amount_toman):
        """Check the final payable Toman amount, not the original requested sum."""
        invoice_id = _card_id(invoice_id)
        if invoice_id is None or not isinstance(order_id, str) or not order_id.strip() or type(amount_toman) is not int or not 1 <= amount_toman <= 2**53-1:
            raise ValueError("Expected order, invoice and positive integer Toman amount are required")
        p = self._inquiry(self.get_card_invoice(int(invoice_id)))
        paid = p.get("amount_toman")
        amount_matches = (type(paid) is int and paid == amount_toman) or (isinstance(paid, str) and paid == str(amount_toman))
        return self._verification(p, _card_id(p.get("id")) == invoice_id and p.get("order_id") == order_id
                                  and amount_matches, "PAID")


def _decimal(value):
    if isinstance(value, Decimal):
        if not value.is_finite() or not -24 <= value.adjusted() <= 23 or value.as_tuple().exponent < -24:
            return None
        value = format(value, "f")
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,24}(?:\.[0-9]{1,24})?", value):
        return None
    return Decimal(value)


def _card_id(value):
    if type(value) is int:
        if not 1 <= value <= 2**53-1:
            return None
        value = str(value)
    return value if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,18}", value) else None


def verify_webhook(raw_body, signature, secret):
    """Check BitPal X-Signature against the unchanged HTTP request bytes.

    Authentication alone is not proof of settlement: compare the order and
    amount with your own database and apply payment once.
    """
    if not isinstance(raw_body, bytes) or len(raw_body) > 1_048_576:
        return False
    if not isinstance(signature, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", signature):
        return False
    if isinstance(secret, str):
        secret = secret.encode("utf-8")
    if not isinstance(secret, bytes) or not secret:
        return False
    expected = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature.lower())

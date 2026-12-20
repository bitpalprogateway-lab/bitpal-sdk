import hashlib
import hmac
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from bitpal import BitPal, BitPalError, _NoRedirect, verify_webhook


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.client = BitPal("example-key", timeout=3)

    def test_all_operations(self):
        operations = [
            (lambda: self.client.create_tether({"amount": 100}), "POST", "payment/create"),
            (lambda: self.client.create_tether_from_toman({"amount_toman": 300000}), "POST", "payment/create-from-toman"),
            (lambda: self.client.create_card_invoice({"amountToman": 1250000}), "POST", "card-to-card/invoices"),
            (lambda: self.client.get_payment("PAY_1"), "GET", "payments/PAY_1"),
            (lambda: self.client.get_card_invoice(481), "GET", "card-to-card/invoices/481"),
        ]
        for operation, method, path in operations:
            with self.subTest(path=path), patch.object(self.client._opener, "open", return_value=BytesIO(b'{"id": 481}')) as open_:
                self.assertEqual(operation(), {"id": 481})
                request = open_.call_args.args[0]
                self.assertEqual(request.full_url, "https://bitpal.pro/api/v1/" + path)
                self.assertEqual(request.get_method(), method)
                self.assertEqual(request.get_header("X-api-key"), "example-key")
                self.assertEqual(open_.call_args.kwargs, {"timeout": 3})
                self.assertEqual(request.data is None, method == "GET")

    def test_invalid_ids_and_redirect(self):
        for value in ("../test", "https://evil.test/", "", 481):
            with self.assertRaises(ValueError):
                self.client.get_payment(value)
        with self.assertRaises(ValueError):
            self.client.get_card_invoice(True)
        self.assertIsNone(_NoRedirect().redirect_request(None, None, 307, None, {}, "https://evil.test"))

    def test_redacted_errors_and_no_retry(self):
        with patch.object(self.client._opener, "open", side_effect=HTTPError("", 429, "private", None, BytesIO())) as open_:
            with self.assertRaises(BitPalError) as raised:
                self.client.get_payment("PAY_1")
            self.assertEqual(raised.exception.status, 429)
            self.assertNotIn("private", str(raised.exception))
            open_.assert_called_once()
        with patch.object(self.client._opener, "open", side_effect=URLError("internal detail")):
            with self.assertRaises(BitPalError) as raised:
                self.client.get_payment("PAY_1")
            self.assertNotIn("internal detail", str(raised.exception))


    def test_webhook_signs_exact_bytes(self):
        raw = b'{"state": "demo"}'
        signature = hmac.new(b"demo", raw, hashlib.sha256).hexdigest()
        self.assertTrue(verify_webhook(raw, signature, "demo"))
        self.assertTrue(verify_webhook(raw, signature.upper(), b"demo"))
        self.assertFalse(verify_webhook(raw.replace(b" ", b""), signature, "demo"))
        self.assertFalse(verify_webhook(raw, signature, ""))
        self.assertFalse(verify_webhook(raw, "not-a-signature", "demo"))
        self.assertFalse(verify_webhook(raw, signature, "wrong"))

    def test_verify_tether_exact(self):
        expected = dict(payment_id="PAY_1", order_id="order-1", amount="2.05", network="BEP20")
        payment = {"payment_id":"PAY_1", "order_id":"order-1", "amount":"2.05000000", "network":"BEP20", "currency":"USDT", "status":"confirmed"}
        for changes, answer in (({}, None), ({"status":"pending"}, "not_confirmed"), ({"amount":"2.05000001"}, "mismatch"), ({"amount":2.05}, "mismatch"), ({"order_id":"other"}, "mismatch"), ({"network":"TRC20"}, "mismatch"), ({"currency":"TRX"}, "mismatch"), ({"payment_id":"other"}, "mismatch")):
            with patch.object(self.client, "get_payment", return_value={"data": {**payment, **changes}}) as get:
                result = self.client.verify_tether(**expected)
                self.assertEqual(result["confirmed"], answer is None)
                self.assertEqual(result.get("reason"), answer)
                get.assert_called_once_with("PAY_1")
        with self.assertRaises(ValueError):
            self.client.verify_tether(**{**expected, "amount": 2.05})

    def test_verify_card_against_payable_total(self):
        expected = dict(invoice_id="481", order_id="order-2", amount_toman=1250723)
        card = {"id":481, "order_id":"order-2", "amount_toman":1250723, "status":"PAID"}
        for changes, answer in (({}, None), ({"amount_toman":"1250723"}, None), ({"amount_toman":1250723.0}, "mismatch"), ({"id":482}, "mismatch"), ({"order_id":"other"}, "mismatch"), ({"amount_toman":1250000}, "mismatch"), ({"status":"OPEN"}, "not_confirmed")):
            with patch.object(self.client, "get_card_invoice", return_value={"data": {**card, **changes}}) as get:
                result = self.client.verify_card_invoice(**expected)
                self.assertEqual(result["confirmed"], answer is None)
                self.assertEqual(result.get("reason"), answer)
                get.assert_called_once_with(481)
        with patch.object(self.client, "get_card_invoice", return_value={"data": {}}):
            with self.assertRaises(BitPalError):
                self.client.verify_card_invoice(**expected)


if __name__ == "__main__":
    unittest.main()

import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from bitpal import BitPal, BitPalError, _NoRedirect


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


if __name__ == "__main__":
    unittest.main()

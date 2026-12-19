import unittest
from unittest.mock import Mock, patch
from bitpal import BitPal
import fastapi_adapter
import django_adapter


class AdaptersTest(unittest.TestCase):
    def test_fastapi_provider_and_service(self):
        with patch.dict("os.environ", {"BITPAL_API_KEY": "example-key"}):
            self.assertIsInstance(fastapi_adapter.get_bitpal(), BitPal)
        client = Mock(spec=BitPal)
        fastapi_adapter.begin_checkout(client, {"amount": 100})
        client.create_tether.assert_called_once_with({"amount": 100})

    def test_django_service(self):
        client = Mock(spec=BitPal)
        django_adapter.begin_checkout(client, {"amountToman": 1250000})
        client.create_card_invoice.assert_called_once_with({"amountToman": 1250000})


if __name__ == "__main__":
    unittest.main()

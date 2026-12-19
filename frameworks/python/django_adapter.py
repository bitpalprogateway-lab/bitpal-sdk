"""Call from your authenticated Django checkout service, not a public route."""
from bitpal import BitPal


def get_bitpal() -> BitPal:
    from django.conf import settings
    return BitPal(settings.BITPAL_API_KEY)


def begin_checkout(client: BitPal, verified_payload: dict) -> dict:
    """Use an amount/reference from the server-validated stored order."""
    return client.create_card_invoice(verified_payload)

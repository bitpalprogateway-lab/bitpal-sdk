"""Register in your own existing authenticated FastAPI checkout flow."""
import os
from bitpal import BitPal


def get_bitpal() -> BitPal:
    """Use Depends(get_bitpal) in your application's authorized endpoint."""
    return BitPal(os.environ["BITPAL_API_KEY"])


def begin_checkout(client: BitPal, verified_payload: dict) -> dict:
    """Call from a synchronous (def) handler, after server-side order checks."""
    return client.create_tether(verified_payload)

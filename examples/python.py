import json, os
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

live = os.getenv("BITPAL_LIVE") == "1"
base = "https://bitpal.pro/api/v1/" if live else "http://127.0.0.1:8765/api/v1/"
key = os.environ["BITPAL_API_KEY"] if live else "example-only"
opener = build_opener(NoRedirect())
inputs = Path(os.environ["BITPAL_REQUESTS_FILE"]) if live else Path(__file__).with_name("fixtures.json")
for f in json.loads(inputs.read_text()):
    if f["path"] not in {"payment/create", "payment/create-from-toman", "card-to-card/invoices"}:
        raise ValueError("Unsupported operation")
    req = Request(base + f["path"], json.dumps(f["body"]).encode(), {"X-API-KEY": key, "Content-Type": "application/json", "Accept": "application/json"}, method="POST")
    with opener.open(req, timeout=15) as result:
        json.load(result)
        print(f["path"], ": response received")

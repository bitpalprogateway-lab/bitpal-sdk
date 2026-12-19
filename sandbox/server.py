"""Synthetic BitPal API. No upstream or callback transport is implemented."""
import argparse
import hashlib
import hmac
import json
import re
from decimal import Decimal, ROUND_CEILING
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

KEY = "bitpal-sandbox-demo-key"
SECRET = b"bitpal-sandbox-demo-secret"
BASE = "/api/v1/"
CREATES = {"payment/create": "tether", "payment/create-from-toman": "toman",
           "card-to-card/invoices": "card"}
SAFE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
DEMO_TIME = "2026-01-01T10:00:00+00:00"


class BadRequest(Exception):
    pass


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode()


def positive_integer(value):
    if type(value) is not int or not 1 <= value <= 10**12:
        raise BadRequest()
    return value


class Sandbox(HTTPServer):
    def __init__(self, port=8766):
        super().__init__(("127.0.0.1", port), Handler)
        self.records = {}
        self.orders = {}
        self.timeout = 3

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(4)
        return sock, addr


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, status, value, headers=None):
        raw = encode(value)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-BitPal-Sandbox", "synthetic")
        self.send_header("Content-Length", str(len(raw)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(raw)

    def authenticated_path(self):
        if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}",
                                            f"localhost:{self.server.server_port}"} or self.headers.get("Origin"):
            self.reply(403, {"error": "loopback_cli_only"})
            return
        if not hmac.compare_digest(self.headers.get("X-API-KEY", "").encode(), KEY.encode()):
            self.reply(401, {"error": "demo_key_required"})
            return
        url = urlsplit(self.path)
        if url.scheme or url.netloc or not url.path.startswith(BASE):
            self.reply(404, {"error": "not_found"})
            return
        return url.path[len(BASE):]

    def read_body(self):
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            raise BadRequest()
        n = int(self.headers.get("Content-Length", 0))
        if not 1 <= n <= 8192:
            raise BadRequest()
        body = json.loads(self.rfile.read(n))
        if not isinstance(body, dict):
            raise BadRequest()
        return body

    def do_GET(self):
        path = self.authenticated_path()
        if path is None:
            return
        for route, group in (("payments/", "tether"), ("card-to-card/invoices/", "card")):
            if path.startswith(route):
                record = self.server.records.get((group, path[len(route):]))
                if record:
                    self.reply(200, {"data": record})
                    return
        self.reply(404, {"error": "not_found"})

    def do_POST(self):
        path = self.authenticated_path()
        if path is None:
            return
        try:
            if path in CREATES:
                self.create(CREATES[path], self.read_body())
            elif path == "sandbox/emit-webhook":
                self.emit_webhook(self.read_body())
            else:
                self.reply(404, {"error": "not_found"})
        except (BadRequest, ValueError, ArithmeticError, TimeoutError):
            self.reply(422, {"error": "invalid_demo_input"})

    def create(self, operation, body):
        card = operation == "card"
        group = "card" if card else "tether"
        order = body.get("orderId" if card else "order_id")
        if not isinstance(order, str) or not SAFE_ID.fullmatch(order):
            raise BadRequest()
        if card:
            amount = positive_integer(body.get("amountToman"))
            device = body.get("deviceId")
            shop = body.get("shopId", "shop_demo")
            rail, tracking = body.get("rail", "card"), body.get("trackingMode", "coded")
            if not isinstance(device,str) or not SAFE_ID.fullmatch(device) or not isinstance(shop,str) or not SAFE_ID.fullmatch(shop) or rail not in ("card","shaba") or tracking not in ("coded","exact"):
                raise BadRequest()
            amount_due = amount + 17 if tracking == "coded" else amount
            fingerprint = ("card", amount, device, shop, rail, tracking, body.get("distribution", "same"),
                           positive_integer(body.get("expiresInMinutes", 30)))
        else:
            network = body.get("network")
            language = body.get("language","fa")
            if network not in ("BEP20","TRC20","ERC20") or language not in ("fa","en","ar"):
                raise BadRequest()
            quote = None
            if operation == "toman":
                toman = positive_integer(body.get("amount_toman"))
                amount = (Decimal(toman)/Decimal(150000)).quantize(Decimal("0.000001"), rounding=ROUND_CEILING)
                quote = {"amount_toman": toman, "rate_toman_per_usdt":"150000", "amount_usdt":str(amount)}
            else:
                if body.get("currency") != "USDT" or type(body.get("amount")) not in (str,int,float):
                    raise BadRequest()
                amount = Decimal(str(body["amount"]))
                if not amount.is_finite() or not Decimal("0.0001") <= amount <= 10**8 or amount.as_tuple().exponent < -8:
                    raise BadRequest()
            if amount < (500 if network == "ERC20" else Decimal("0.0001")):
                raise BadRequest()
            fingerprint = (operation, network, language, toman if quote else amount)
        index = (group, order)
        previous = self.server.orders.get(index)
        if previous is not None and previous[0] != fingerprint:
            self.reply(409, {"error": "order_conflict"})
            return
        status = 200 if previous else 201
        if previous:
            _, identifier = previous
            record = self.server.records[(group, identifier)]
        else:
            if len(self.server.records) >= 500:
                self.reply(503, {"error":"demo_capacity_restart_server"})
                return
            seq = len(self.server.records)+1
            identifier = str(seq) if card else f"PAY_DEMO_{seq:04d}"
            if card:
                record = {"id":seq, "orderId":order, "requestedToman":amount, "amountToman":amount_due,
                          "rail":rail, "trackingMode":tracking, "platform":"CARD_TO_CARD","state":"OPEN",
                          "checkoutPath":f"/card-pay/demo-{seq}","expiresAt":"2026-01-01T10:30:00+00:00"}
            else:
                record = {"payment_id":identifier, "order_id":order, "amount":str(amount), "currency":"USDT",
                          "network":network, "status":"pending","language":language,"address":"DEMO-NOT-A-WALLET"}
                if quote:
                    record["quote"] = quote
            self.server.records[(group, identifier)] = record
            self.server.orders[index] = (fingerprint, identifier)
        if card:
            self.reply(status, record)
        else:
            response = {"payment_id":identifier,"payment_url":f"https://bitpal-sandbox.invalid/pay/{identifier}", "payment": record}
            if "quote" in record:
                response["quote"] = record["quote"]
            self.reply(status, response)

    def emit_webhook(self, body):
        group = body.get("type")
        identifier = body.get("id")
        if group not in ("tether","card") or type(identifier) not in (str,int) or not SAFE_ID.fullmatch(str(identifier)):
            raise BadRequest()
        record = self.server.records.get((group, str(identifier)))
        if not record:
            self.reply(404, {"error":"not_found"})
            return
        if group == "card":
            record["state"] = "PAID"
            webhook = {"event":"card_to_card.invoice.paid","invoiceId":record["id"],"orderId":record["orderId"],
                       "amountToman":record["amountToman"],"confirmationMethod":"sms","paidAt":DEMO_TIME}
        else:
            record["status"] = "confirmed"
            webhook = {k:record[k] for k in ("payment_id","order_id","amount","currency","network","address","status")}
            webhook["tx_hash"] = "DEMO-NOT-A-TRANSACTION"
        raw = encode(webhook).decode()
        signature = hmac.new(SECRET, raw.encode(), hashlib.sha256).hexdigest()
        self.reply(200, {"body":raw,"headers":{"Content-Type":"application/json","X-Signature":signature}})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--port", type=int, default=8766)
    with Sandbox(cli.parse_args().port) as server:
        print(f"Synthetic API at http://127.0.0.1:{server.server_port}/api/v1/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass

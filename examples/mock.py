import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

fixtures = {"/api/v1/" + f["path"]:f["body"] for f in json.loads(Path(__file__).with_name("fixtures.json").read_text())}
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.headers.get("X-API-KEY") != "example-only" or body != fixtures.get(self.path):
            self.send_error(422); return
        response = {"id": 481, "state":"OPEN", "amountToman": 1250723, "checkoutPath":"/card-pay/example"} if "/card-to-card/" in self.path else {"payment_url":"https://bitpal.pro/pay/PAY_example", "status":"pending"}
        raw = json.dumps(response).encode()
        self.send_response(201); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
HTTPServer(("127.0.0.1",8765),Handler).serve_forever()

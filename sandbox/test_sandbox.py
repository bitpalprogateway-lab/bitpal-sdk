import hashlib, hmac, http.client, json, threading, unittest
from server import Sandbox, KEY, SECRET


class SandboxTest(unittest.TestCase):
    def setUp(self):
        self.server = Sandbox(0)
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def request(self, method, path, body=None, key=KEY, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=4)
        try:
            c.request(method, "/api/v1/" + path, json.dumps(body) if body is not None else None,
                      {"Content-Type":"application/json","X-API-KEY":key, **(headers or {})})
            r = c.getresponse()
            self.assertEqual(r.getheader("X-BitPal-Sandbox"), "synthetic")
            return r.status, json.loads(r.read())
        finally:
            c.close()

    def test_create_lookup_and_signed_transitions(self):
        card = {"orderId":"card-demo","deviceId":"device-demo","amountToman":10000}
        cases = [
            ("payment/create",{"order_id":"usdt-demo","amount":"2","currency":"USDT","network":"BEP20"},"tether","payment_id","payments/","status","confirmed"),
            ("payment/create-from-toman",{"order_id":"toman-demo","amount_toman":300000,"network":"BEP20"},"tether","payment_id","payments/","status","confirmed"),
            ("card-to-card/invoices",card,"card","id","card-to-card/invoices/","state","PAID"),
        ]
        for route, body, kind, key, lookup, field, paid in cases:
            with self.subTest(route=route):
                code, created = self.request("POST",route,body)
                self.assertEqual(code,201)
                identifier = created[key]
                self.assertEqual(self.request("POST",route,body)[0],200)
                code, status = self.request("GET",lookup+str(identifier))
                self.assertEqual(code,200)
                self.assertNotEqual(status["data"][field],paid)
                code, webhook = self.request("POST","sandbox/emit-webhook",{"type":kind,"id":identifier,"callback":"https://must-not-be-called.invalid"})
                self.assertEqual(code,200)
                self.assertEqual(webhook["headers"]["X-Signature"],hmac.new(SECRET,webhook["body"].encode(),hashlib.sha256).hexdigest())
                self.assertEqual(self.request("GET",lookup+str(identifier))[1]["data"][field],paid)

    def test_authentication_conflict_and_validation(self):
        self.assertEqual(self.server.server_address[0],"127.0.0.1")
        self.assertEqual(self.request("GET","payments/PAY_DEMO_0001",key="not-demo")[0],401)
        self.assertEqual(self.request("GET","payments/PAY_DEMO_0001",headers={"Origin":"https://example.invalid"})[0],403)
        self.assertEqual(self.request("GET","payments/PAY_DEMO_0001",headers={"Host":"example.invalid"})[0],403)
        self.assertEqual(self.request("GET","payments/PAY_DEMO_0001")[0],404)
        payload={"order_id":"same","amount_toman":300000,"network":"BEP20"}
        self.assertEqual(self.request("POST","payment/create-from-toman",payload)[0],201)
        self.assertEqual(self.request("POST","payment/create-from-toman",{**payload,"amount_toman":310000})[0],409)
        self.assertEqual(self.request("POST","payment/create-from-toman",{**payload,"amount_toman":-1})[0],422)


if __name__ == "__main__":
    unittest.main()

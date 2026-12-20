using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using BitPal.Sdk;

using var fake = new MockHandler();
using var client = new BitPalClient("example-only", fake);
await client.CreateTetherAsync(new("order", 25.125m, Network.BEP20) { Language = "fa" });
await client.CreateTetherFromTomanAsync(new("order", 1250000, Network.BEP20));
await client.CreateCardInvoiceAsync(new("order", "0123456789abcdef0123456789abcdef", 1250000) { Rail = BankRail.Card, TrackingMode = TrackingMode.Coded });
await client.TetherStatusAsync("PAY_1");
await client.CardStatusAsync(481);
string[] expected = ["POST /api/v1/payment/create", "POST /api/v1/payment/create-from-toman", "POST /api/v1/card-to-card/invoices", "GET /api/v1/payments/PAY_1", "GET /api/v1/card-to-card/invoices/481"];
Check(fake.Calls.SequenceEqual(expected), "five exact routes");
using (var tether = JsonDocument.Parse(fake.Bodies[0]!))
{
    Check(tether.RootElement.GetProperty("amount").GetDecimal() == 25.125m && tether.RootElement.GetProperty("currency").GetString() == "USDT" && tether.RootElement.GetProperty("order_id").GetString() == "order" && tether.RootElement.GetProperty("network").GetString() == "BEP20", "direct USDT request");
}
using (var quote = JsonDocument.Parse(fake.Bodies[1]!))
{
    Check(quote.RootElement.GetProperty("amount_toman").GetInt64() == 1250000 && !quote.RootElement.TryGetProperty("currency", out _) && !quote.RootElement.TryGetProperty("amount", out _), "Toman quote request");
}
using (var card = JsonDocument.Parse(fake.Bodies[2]!))
{
    Check(card.RootElement.GetProperty("amountToman").GetInt64() == 1250000 && card.RootElement.GetProperty("orderId").GetString() == "order" && card.RootElement.GetProperty("rail").GetString() == "card" && card.RootElement.GetProperty("trackingMode").GetString() == "coded", "card body");
}
await Reject<ArgumentException>(() => client.TetherStatusAsync("../PAY_1"));
await Reject<ArgumentException>(() => client.TetherStatusAsync("https://example.invalid"));
await Reject<ArgumentOutOfRangeException>(() => client.CardStatusAsync(0));
await Reject<ArgumentOutOfRangeException>(() => client.CreateTetherAsync(new("order", -1, Network.BEP20)));
await Reject<ArgumentOutOfRangeException>(() => client.CreateTetherFromTomanAsync(new("order", 0, Network.BEP20)));
await Reject<ArgumentException>(() => client.CreateCardInvoiceAsync(new("order", "bad-device", 1250000)));
await Reject<ArgumentOutOfRangeException>(() => client.CreateCardInvoiceAsync(new("order", "0123456789abcdef0123456789abcdef", 1250000) { ExpiresInMinutes = 31 }));
Check(fake.Calls.Count == 5, "invalid input sends nothing");
fake.Status = HttpStatusCode.Found;
try { await client.CardStatusAsync(481); throw new Exception("Redirect accepted"); }
catch (BitPalException e) { Check(e.StatusCode == HttpStatusCode.Found, "redirect rejected"); }
Check(fake.Calls.Count == 6, "no retries after redirect");
fake.Status = HttpStatusCode.OK;
fake.Body = """{"data":{"payment_id":"PAY_1","order_id":"order","currency":"USDT","network":"BEP20","amount":"25.12500000","status":"confirmed"}}""";
Check((await client.VerifyTetherAsync("PAY_1", "order", "025.125", Network.BEP20)).Confirmed, "exact USDT decimal normalization");
Check(!(await client.VerifyTetherAsync("PAY_1", "order", "25.125000000000000000000001", Network.BEP20)).Confirmed, "tiny amount mismatch rejected without rounding");
Check(!(await client.VerifyTetherAsync("PAY_1", "wrong", "25.125", Network.BEP20)).Confirmed, "wrong order rejected");
Check(!(await client.VerifyTetherAsync("PAY_1", "order", "25.125", Network.TRC20)).Confirmed, "wrong network rejected");
fake.Body = fake.Body.Replace("confirmed", "pending");
Check((await client.VerifyTetherAsync("PAY_1", "order", "25.125", Network.BEP20)).Reason == "not_confirmed", "pending USDT rejected");
fake.Body = """{"data":{"id":481,"order_id":"order","amount_toman":1250723,"status":"PAID"}}""";
Check((await client.VerifyCardInvoiceAsync(481, "order", 1250723)).Confirmed, "final card amount matched");
Check((await client.VerifyCardInvoiceAsync(481, "order", 1250000)).Reason == "mismatch", "requested amount is not final amount");
Check((await client.VerifyCardInvoiceAsync(482, "order", 1250723)).Reason == "mismatch", "other invoice rejected");
fake.Body = """{"data":{"id":"481","order_id":"order","amount_toman":"1250723","status":"PAID"}}""";
Check((await client.VerifyCardInvoiceAsync(481, "order", 1250723)).Confirmed, "string integer accepted");
fake.Body = fake.Body.Replace("PAID", "OPEN");
Check((await client.VerifyCardInvoiceAsync(481, "order", 1250723)).Reason == "not_confirmed", "open card rejected");
fake.Body = """{"data":{"id":481,"order_id":"order","amount_toman":1250723,"status":"OPEN","status":"PAID"}}""";
await Reject<BitPalException>(() => client.VerifyCardInvoiceAsync(481, "order", 1250723));
fake.Body = "[]";
await Reject<BitPalException>(() => client.CardStatusAsync(481));
fake.Body = new string('x', 1_048_577);
await Reject<BitPalException>(() => client.CardStatusAsync(481));
byte[] raw = Encoding.UTF8.GetBytes("{\"status\":\"confirmed\", \"text\":\"تست\"}");
var signature = Convert.ToHexString(HMACSHA256.HashData(Encoding.UTF8.GetBytes("demo-secret"), raw));
Check(Webhook.Verify(raw, signature, "demo-secret"), "uppercase hex valid");
Check(Webhook.Verify(raw, signature.ToLowerInvariant(), "demo-secret"), "lowercase hex valid");
Check(!Webhook.Verify(Encoding.UTF8.GetBytes("{}"), signature, "demo-secret"), "tampered body rejected");
Check(!Webhook.Verify(raw, signature, "wrong"), "wrong secret rejected");
Check(!Webhook.Verify(raw, signature + "00", "demo-secret"), "invalid signature length rejected");
Check(!Webhook.Verify(raw, signature, ""), "empty secret rejected");
Check(!Webhook.Verify(new byte[1_048_577], signature, "demo-secret"), "oversized webhook rejected");
Console.WriteLine("All five API operations, typed payloads, validation, exact reconciliation, redirect/large response rejection and HMAC checks passed.");

static void Check(bool success, string test) { if (!success) throw new Exception("Failed: " + test); }
static async Task Reject<T>(Func<Task> action) where T : Exception
{
    try { await action(); } catch (T) { return; }
    throw new Exception("Expected " + typeof(T).Name);
}
sealed class MockHandler : HttpMessageHandler
{
    internal List<string> Calls { get; } = [];
    internal List<string?> Bodies { get; } = [];
    internal HttpStatusCode Status { get; set; } = HttpStatusCode.OK;
    internal string Body { get; set; } = "{}";
    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        if (request.RequestUri is not { Scheme: "https", Host: "bitpal.pro", IsDefaultPort: true } url || request.Headers.GetValues("X-API-KEY").Single() != "example-only" || request.Headers.Accept.Single().MediaType != "application/json" || (request.Method == HttpMethod.Post && request.Content?.Headers.ContentType?.MediaType != "application/json")) throw new InvalidOperationException("Unexpected API request");
        Calls.Add($"{request.Method} {url.AbsolutePath}");
        Bodies.Add(request.Content is null ? null : await request.Content.ReadAsStringAsync(ct));
        return new HttpResponseMessage(Status) { Content = new StringContent(Body) };
    }
}

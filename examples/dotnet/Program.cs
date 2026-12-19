using System.Net;
using BitPal.Examples;

var fake = new MockHandler();
using var client = new BitPalClient("example-only", fake);
await client.CreateTetherAsync(new { amount = 25, currency = "USDT", network = "BEP20", order_id = "demo" });
await client.CreateTetherFromTomanAsync(new { amount_toman = 1250000, network = "BEP20", order_id = "demo" });
await client.CreateCardInvoiceAsync(new { amountToman = 1250000, orderId = "demo", deviceId = "0123456789abcdef0123456789abcdef" });
await client.TetherStatusAsync("PAY_demo");
await client.CardStatusAsync("481");
try { await client.TetherStatusAsync("../bad"); throw new InvalidOperationException("Bad ID accepted"); }
catch (ArgumentException) { }
string[] expected = ["POST /api/v1/payment/create", "POST /api/v1/payment/create-from-toman",
    "POST /api/v1/card-to-card/invoices", "GET /api/v1/payments/PAY_demo", "GET /api/v1/card-to-card/invoices/481"];
if (!fake.Calls.SequenceEqual(expected)) throw new InvalidOperationException("Unexpected calls");
fake.NextStatus = HttpStatusCode.Found;
try { await client.CardStatusAsync("481"); throw new InvalidOperationException("Redirect accepted"); }
catch (HttpRequestException e) when (e.StatusCode == HttpStatusCode.Found) { }
Console.WriteLine("5 routes, headers, invalid ID and redirect-status rejection passed.");

sealed class MockHandler : HttpMessageHandler
{
    internal List<string> Calls { get; } = [];
    internal HttpStatusCode NextStatus { get; set; } = HttpStatusCode.OK;

    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        if (request.RequestUri is not { Scheme: "https", Host: "bitpal.pro" } url ||
            request.Headers.GetValues("X-API-KEY").Single() != "example-only" ||
            (request.Method == HttpMethod.Post && request.Content?.Headers.ContentType?.MediaType != "application/json"))
            throw new InvalidOperationException("Unexpected request");
        Calls.Add($"{request.Method} {url.AbsolutePath}");
        return Task.FromResult(new HttpResponseMessage(NextStatus) { Content = new StringContent("{\"data\":{}}") });
    }
}

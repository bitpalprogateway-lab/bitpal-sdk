using System.Net;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace BitPal.Examples;

public sealed class BitPalClient : IDisposable
{
    private static readonly Uri Base = new("https://bitpal.pro/api/v1/");
    private readonly HttpClient http;
    private readonly string apiKey;

    public BitPalClient(string apiKey)
        : this(apiKey, new HttpClientHandler { AllowAutoRedirect = false }) { }

    // Test only: inject a fake HttpMessageHandler; do not override the production redirect policy.
    internal BitPalClient(string apiKey, HttpMessageHandler handler)
    {
        if (string.IsNullOrEmpty(apiKey) || Regex.IsMatch(apiKey, @"[\x00-\x20\x7f]"))
            throw new ArgumentException("A valid server-side API key is required.");
        this.apiKey = apiKey;
        http = new HttpClient(handler) { Timeout = TimeSpan.FromSeconds(15), MaxResponseContentBufferSize = 1_048_576 };
    }

    public Task<JsonElement> CreateTetherAsync(object body, CancellationToken ct = default)
        => SendAsync(HttpMethod.Post, "payment/create", body, ct);
    public Task<JsonElement> CreateTetherFromTomanAsync(object body, CancellationToken ct = default)
        => SendAsync(HttpMethod.Post, "payment/create-from-toman", body, ct);
    public Task<JsonElement> CreateCardInvoiceAsync(object body, CancellationToken ct = default)
        => SendAsync(HttpMethod.Post, "card-to-card/invoices", body, ct);
    public Task<JsonElement> TetherStatusAsync(string id, CancellationToken ct = default)
        => SendAsync(HttpMethod.Get, "payments/" + CheckId(id, @"\A[A-Za-z0-9_-]{1,64}\z"), null, ct);
    public Task<JsonElement> CardStatusAsync(string id, CancellationToken ct = default)
        => SendAsync(HttpMethod.Get, "card-to-card/invoices/" + CheckId(id, @"\A[1-9][0-9]{0,18}\z"), null, ct);

    private static string CheckId(string id, string pattern)
        => Regex.IsMatch(id, pattern) ? id : throw new ArgumentException("Invalid BitPal identifier.");

    private async Task<JsonElement> SendAsync(HttpMethod method, string path, object? body, CancellationToken ct)
    {
        using var request = new HttpRequestMessage(method, new Uri(Base, path));
        request.Headers.Add("X-API-KEY", apiKey);
        request.Headers.Accept.Add(new MediaTypeWithQualityHeaderValue("application/json"));
        if (body is not null)
            request.Content = new StringContent(JsonSerializer.Serialize(body), Encoding.UTF8, "application/json");
        using var response = await http.SendAsync(request, ct);
        if (!response.IsSuccessStatusCode)
            throw new HttpRequestException($"BitPal returned HTTP {(int)response.StatusCode}.", null, response.StatusCode);
        using var content = JsonDocument.Parse(await response.Content.ReadAsByteArrayAsync(ct));
        if (content.RootElement.ValueKind != JsonValueKind.Object)
            throw new JsonException("Expected a BitPal JSON object.");
        return content.RootElement.Clone();
    }

    public void Dispose() => http.Dispose();
}

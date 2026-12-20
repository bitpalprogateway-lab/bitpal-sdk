using System.Globalization;
using System.Net;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace BitPal.Sdk;

/// <summary>Merchant API client. Reuse an instance; always keep the key on your backend.</summary>
public sealed class BitPalClient : IDisposable
{
    private static readonly Uri Base = new("https://bitpal.pro/api/v1/");
    private const int ResponseLimit = 1_048_576;
    private const long MaxToman = 9_007_199_254_740_991L;
    private static readonly JsonSerializerOptions JsonOptions = new() { DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull };
    private readonly HttpClient http;
    private readonly string apiKey;

    public BitPalClient(string apiKey, TimeSpan? timeout = null)
        : this(apiKey, new HttpClientHandler { AllowAutoRedirect = false }, timeout) { }

    // Only the test assembly can inject transport; public callers cannot weaken origin/redirect constraints.
    internal BitPalClient(string apiKey, HttpMessageHandler handler, TimeSpan? timeout = null)
    {
        if (apiKey is null || !Regex.IsMatch(apiKey, @"\A[!-~]{1,512}\z"))
            throw new ArgumentException("A valid server-side API key is required.", nameof(apiKey));
        var duration = timeout ?? TimeSpan.FromSeconds(15);
        if (duration <= TimeSpan.Zero || duration > TimeSpan.FromSeconds(60))
            throw new ArgumentOutOfRangeException(nameof(timeout));
        this.apiKey = apiKey;
        http = new HttpClient(handler) { Timeout = duration, MaxResponseContentBufferSize = ResponseLimit };
    }

    public Task<JsonElement> CreateTetherAsync(TetherRequest body, CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(body);
        CheckOrder(body.OrderId, 120);
        ValidateNetwork(body.Network);
        CheckLanguage(body.Language);
        if (body.Amount < 0.0001m || (body.Network == Network.ERC20 && body.Amount < 500) || decimal.Round(body.Amount, 8) != body.Amount)
            throw new ArgumentOutOfRangeException(nameof(body), "USDT must satisfy documented minimums and up to 8 decimal places.");
        return SendAsync(HttpMethod.Post, "payment/create", new {
            order_id = body.OrderId, amount = body.Amount, currency = "USDT", network = body.Network.ToString(),
            shop_id = body.ShopId, description = body.Description, customer_phone = body.CustomerPhone, language = body.Language
        }, ct);
    }

    public Task<JsonElement> CreateTetherFromTomanAsync(TomanQuoteRequest body, CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(body);
        CheckOrder(body.OrderId, 120);
        CheckToman(body.AmountToman);
        if (body.AmountToman > 999_999_999_999L) throw new ArgumentOutOfRangeException(nameof(body));
        ValidateNetwork(body.Network);
        CheckLanguage(body.Language);
        return SendAsync(HttpMethod.Post, "payment/create-from-toman", new {
            order_id = body.OrderId, amount_toman = body.AmountToman, network = body.Network.ToString(), shop_id = body.ShopId, description = body.Description, customer_phone = body.CustomerPhone, language = body.Language
        }, ct);
    }

    public Task<JsonElement> CreateCardInvoiceAsync(CardInvoiceRequest body, CancellationToken ct = default)
    {
        ArgumentNullException.ThrowIfNull(body);
        CheckOrder(body.OrderId, 80);
        CheckToman(body.AmountToman);
        if (body.AmountToman > 99_999_999_999L) throw new ArgumentOutOfRangeException(nameof(body));
        if (body.DeviceId is null || !Regex.IsMatch(body.DeviceId, @"\A[a-f0-9]{32}\z"))
            throw new ArgumentException("Invalid device ID.", nameof(body));
        if (body.Rail is not null && !Enum.IsDefined(body.Rail.Value)) throw new ArgumentOutOfRangeException(nameof(body));
        if (body.TrackingMode is not null && !Enum.IsDefined(body.TrackingMode.Value)) throw new ArgumentOutOfRangeException(nameof(body));
        if (body.Distribution is not null && !Enum.IsDefined(body.Distribution.Value)) throw new ArgumentOutOfRangeException(nameof(body));
        if (body.DestinationCardId is <= 0) throw new ArgumentOutOfRangeException(nameof(body));
        if (body.ExpiresInMinutes is < 10 or > 30) throw new ArgumentOutOfRangeException(nameof(body));
        return SendAsync(HttpMethod.Post, "card-to-card/invoices", new {
            orderId = body.OrderId, deviceId = body.DeviceId, amountToman = body.AmountToman, shopId = body.ShopId,
            rail = body.Rail?.ToString().ToLowerInvariant(), trackingMode = body.TrackingMode?.ToString().ToLowerInvariant(), distribution = body.Distribution?.ToString().ToLowerInvariant(), destinationCardId = body.DestinationCardId, expiresInMinutes = body.ExpiresInMinutes
        }, ct);
    }

    public Task<JsonElement> TetherStatusAsync(string paymentId, CancellationToken ct = default)
    {
        if (paymentId is null || !Regex.IsMatch(paymentId, @"\A[A-Za-z0-9_-]{1,64}\z"))
            throw new ArgumentException("Invalid payment ID.", nameof(paymentId));
        return SendAsync(HttpMethod.Get, "payments/" + paymentId, null, ct);
    }

    public Task<JsonElement> CardStatusAsync(long invoiceId, CancellationToken ct = default)
    {
        if (invoiceId <= 0) throw new ArgumentOutOfRangeException(nameof(invoiceId));
        return SendAsync(HttpMethod.Get, "card-to-card/invoices/" + invoiceId.ToString(CultureInfo.InvariantCulture), null, ct);
    }

    /// <summary>Checks an independently stored USDT amount, network and order against the authoritative inquiry.</summary>
    public async Task<VerificationResult> VerifyTetherAsync(string paymentId, string orderId, string exactAmount, Network network, CancellationToken ct = default)
    {
        CheckOrder(orderId);
        ValidateNetwork(network);
        var expected = CanonicalDecimal(exactAmount);
        if (expected is null or "0") throw new ArgumentException("A positive exact USDT decimal string is required.", nameof(exactAmount));
        var data = InquiryData(await TetherStatusAsync(paymentId, ct).ConfigureAwait(false));
        var matches = StringField(data, "payment_id") == paymentId
            && StringField(data, "order_id") == orderId && StringField(data, "currency") == "USDT"
            && StringField(data, "network") == network.ToString()
            && CanonicalDecimal(StringField(data, "amount")) == expected;
        return Result(data, matches, "confirmed");
    }

    /// <summary>Checks the final payable Toman amount returned at invoice creation, not the originally requested amount.</summary>
    public async Task<VerificationResult> VerifyCardInvoiceAsync(long invoiceId, string orderId, long finalAmountToman, CancellationToken ct = default)
    {
        CheckOrder(orderId);
        CheckToman(finalAmountToman);
        var data = InquiryData(await CardStatusAsync(invoiceId, ct).ConfigureAwait(false));
        var matches = CanonicalInteger(data, "id") == invoiceId.ToString(CultureInfo.InvariantCulture)
            && StringField(data, "order_id") == orderId
            && CanonicalInteger(data, "amount_toman") == finalAmountToman.ToString(CultureInfo.InvariantCulture);
        return Result(data, matches, "PAID");
    }

    private static void CheckOrder(string orderId, int maximumLength = 120)
    {
        if (string.IsNullOrWhiteSpace(orderId) || orderId.Length > maximumLength) throw new ArgumentException("An order ID is required.", nameof(orderId));
    }
    private static void CheckLanguage(string? language)
    {
        if (language is not null && language is not ("fa" or "ar" or "en")) throw new ArgumentException("Language must be fa, ar or en.", nameof(language));
    }
    private static void ValidateNetwork(Network network)
    {
        if (!Enum.IsDefined(network)) throw new ArgumentOutOfRangeException(nameof(network));
    }
    private static void CheckToman(long amount)
    {
        if (amount <= 0 || amount > MaxToman) throw new ArgumentOutOfRangeException(nameof(amount), "Expected a positive safe integer Toman amount.");
    }
    private static string? StringField(JsonElement data, string name)
        => data.TryGetProperty(name, out var value) && value.ValueKind == JsonValueKind.String ? value.GetString() : null;
    private static string? CanonicalInteger(JsonElement data, string name)
    {
        if (!data.TryGetProperty(name, out var field)) return null;
        var value = field.ValueKind switch { JsonValueKind.Number => field.GetRawText(), JsonValueKind.String => field.GetString(), _ => null };
        return value is not null && Regex.IsMatch(value, @"\A[1-9][0-9]{0,18}\z") ? value : null;
    }
    // Compare canonical decimal strings instead of parsing arbitrary precision to decimal/double.
    private static string? CanonicalDecimal(string? value)
    {
        if (value is null || !Regex.IsMatch(value, @"\A[0-9]{1,24}(?:\.[0-9]{1,24})?\z")) return null;
        var parts = value.Split('.');
        var whole = parts[0].TrimStart('0');
        if (whole.Length == 0) whole = "0";
        var fraction = parts.Length == 2 ? parts[1].TrimEnd('0') : "";
        return fraction.Length == 0 ? whole : whole + "." + fraction;
    }
    private static JsonElement InquiryData(JsonElement envelope)
    {
        if (!UniqueProperties(envelope) || !envelope.TryGetProperty("data", out var data)
            || data.ValueKind != JsonValueKind.Object || !UniqueProperties(data) || StringField(data, "status") is null)
            throw new BitPalException("Unexpected BitPal inquiry response.");
        return data;
    }
    private static bool UniqueProperties(JsonElement element)
    {
        var names = new HashSet<string>(StringComparer.Ordinal);
        return element.EnumerateObject().All(p => names.Add(p.Name));
    }
    private static VerificationResult Result(JsonElement data, bool matches, string terminal)
        => !matches ? new(false, "mismatch", data) : StringField(data, "status") != terminal
            ? new(false, "not_confirmed", data) : new(true, null, data);

    private async Task<JsonElement> SendAsync(HttpMethod method, string path, object? body, CancellationToken ct)
    {
        using var request = new HttpRequestMessage(method, new Uri(Base, path));
        request.Headers.Add("X-API-KEY", apiKey);
        request.Headers.Accept.Add(new MediaTypeWithQualityHeaderValue("application/json"));
        if (body is not null) request.Content = new StringContent(JsonSerializer.Serialize(body, JsonOptions), Encoding.UTF8, "application/json");
        try
        {
            // ResponseContentRead buffers under both the configured timeout and maximum-response size.
            using var response = await http.SendAsync(request, HttpCompletionOption.ResponseContentRead, ct).ConfigureAwait(false);
            if (!response.IsSuccessStatusCode)
                throw new BitPalException($"BitPal returned HTTP {(int)response.StatusCode}.", response.StatusCode);
            using var content = JsonDocument.Parse(await response.Content.ReadAsByteArrayAsync(ct).ConfigureAwait(false));
            if (content.RootElement.ValueKind != JsonValueKind.Object || !UniqueProperties(content.RootElement))
                throw new BitPalException("Unexpected BitPal JSON object.");
            return content.RootElement.Clone();
        }
        catch (JsonException) { throw new BitPalException("Invalid BitPal JSON response."); }
        catch (HttpRequestException) { throw new BitPalException("BitPal response unavailable; reconcile order before attempting again."); }
        catch (OperationCanceledException) when (!ct.IsCancellationRequested) { throw new BitPalException("BitPal timed out; reconcile order before attempting again."); }
    }

    public void Dispose() => http.Dispose();
}

public sealed record VerificationResult(bool Confirmed, string? Reason, JsonElement Payment);

/// <summary>Error messages intentionally omit request headers and response bodies.</summary>
public sealed class BitPalException : Exception
{
    public HttpStatusCode? StatusCode { get; }
    internal BitPalException(string message, HttpStatusCode? statusCode = null) : base(message) => StatusCode = statusCode;
}

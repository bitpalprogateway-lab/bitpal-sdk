using BitPal.Sdk;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace BitPal.AspNetCore.Example;

// Register during WebApplication builder setup; no public checkout route is exposed by this example.
public static class Integration
{
    public static void AddBitPal(this IServiceCollection services, IConfiguration configuration)
        => services.AddSingleton(_ => new BitPalClient(configuration["BitPal:ApiKey"]
            ?? throw new InvalidOperationException("Set BitPal__ApiKey in server secrets.")));

    // Invoke in an authenticated, authorized service after retrieving the order from the server database.
    public static Task<System.Text.Json.JsonElement> IssueTetherAsync(BitPalClient client, string storedOrderId, decimal storedAmount, CancellationToken ct)
        => client.CreateTetherAsync(new(storedOrderId, storedAmount, Network.BEP20), ct);

    // Invoke from a merchant webhook handler before deserializing. Also set a server request-size limit.
    // Never mark an order paid on this result alone; perform inquiry/reconciliation and persist idempotently.
    public static async Task<byte[]?> AuthenticateWebhookAsync(HttpRequest request, string serverSecret, CancellationToken ct)
    {
        if (request.ContentLength is > 1_048_576 || request.Headers["X-Signature"].Count != 1) return null;
        using var buffer = new MemoryStream();
        byte[] chunk = new byte[8192];
        while (true)
        {
            int read = await request.Body.ReadAsync(chunk, ct);
            if (read == 0) break;
            if (buffer.Length + read > 1_048_576) return null;
            buffer.Write(chunk, 0, read);
        }
        byte[] raw = buffer.ToArray();
        return Webhook.Verify(raw, request.Headers["X-Signature"].ToString(), serverSecret) ? raw : null;
    }
}

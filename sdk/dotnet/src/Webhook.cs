using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace BitPal.Sdk;

public static class Webhook
{
    /// <summary>Authenticate X-Signature against the unchanged raw request body; this is not settlement proof.</summary>
    public static bool Verify(ReadOnlySpan<byte> rawBody, string? signature, string? webhookSecret)
        => !string.IsNullOrEmpty(webhookSecret) && Verify(rawBody, signature, Encoding.UTF8.GetBytes(webhookSecret));

    public static bool Verify(ReadOnlySpan<byte> rawBody, string? signature, ReadOnlySpan<byte> webhookSecret)
    {
        if (rawBody.Length > 1_048_576 || webhookSecret.IsEmpty || signature is null
            || !Regex.IsMatch(signature, @"\A[a-fA-F0-9]{64}\z")) return false;
        Span<byte> expected = stackalloc byte[32];
        HMACSHA256.HashData(webhookSecret, rawBody, expected);
        return CryptographicOperations.FixedTimeEquals(expected, Convert.FromHexString(signature));
    }
}

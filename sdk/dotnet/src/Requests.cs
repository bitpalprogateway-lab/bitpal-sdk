namespace BitPal.Sdk;

public enum Network { BEP20, TRC20, ERC20 }
public enum BankRail { Card, Shaba }
public enum TrackingMode { Coded, Exact }
public enum Distribution { Same, Multiple }

/// <summary>Direct USDT invoice. Amount is exact decimal USDT, not fiat.</summary>
public sealed record TetherRequest(string OrderId, decimal Amount, Network Network)
{
    public string? ShopId { get; init; }
    public string? Description { get; init; }
    public string? CustomerPhone { get; init; }
    public string? Language { get; init; }
}

/// <summary>Toman-priced invoice converted to USDT by BitPal.</summary>
public sealed record TomanQuoteRequest(string OrderId, long AmountToman, Network Network)
{
    public string? ShopId { get; init; }
    public string? Description { get; init; }
    public string? CustomerPhone { get; init; }
    public string? Language { get; init; }
}

/// <summary>Bank invoice; server determines final payable Toman amount.</summary>
public sealed record CardInvoiceRequest(string OrderId, string DeviceId, long AmountToman)
{
    public string? ShopId { get; init; }
    public BankRail? Rail { get; init; }
    public TrackingMode? TrackingMode { get; init; }
    public Distribution? Distribution { get; init; }
    public long? DestinationCardId { get; init; }
    public int? ExpiresInMinutes { get; init; }
}

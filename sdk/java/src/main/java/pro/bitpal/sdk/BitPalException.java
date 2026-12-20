package pro.bitpal.sdk;

/** A bounded, credential-free error. An uncertain creation outcome must not be blindly retried. */
public final class BitPalException extends RuntimeException {
    public enum Kind { HTTP, TRANSPORT, RESPONSE }
    private final Kind kind;
    private final int statusCode;
    BitPalException(Kind kind, int statusCode) {
        super(kind == Kind.HTTP ? "BitPal HTTP " + statusCode : "BitPal " + kind.name().toLowerCase(java.util.Locale.ROOT));
        this.kind = kind; this.statusCode = statusCode;
    }
    public Kind kind() { return kind; }
    /** HTTP status, or zero when no HTTP response was available. */
    public int statusCode() { return statusCode; }
}

package pro.bitpal.sdk;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.math.BigDecimal;
import java.util.Objects;

/** Typed requests for BitPal's three merchant creation endpoints. */
public final class PaymentRequests {
    private PaymentRequests() {}
    public enum Network { BEP20, TRC20, ERC20 }
    public enum Language { fa, ar, en }
    public enum Rail { card, shaba }
    public enum TrackingMode { exact, coded }
    public enum Distribution { same, multiple }

    /** A direct USDT invoice. Amount accepts exact decimal text, never float. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public record Tether(@JsonProperty("order_id") String orderId, BigDecimal amount,
                         Network network, Language language, String description,
                         @JsonProperty("shop_id") String shopId,
                         @JsonProperty("customer_phone") String customerPhone) {
        public Tether {
            requireText(orderId, "orderId"); requireDecimal(amount); Objects.requireNonNull(network, "network");
            if (network == Network.ERC20 && amount.compareTo(BigDecimal.valueOf(500)) < 0) throw new IllegalArgumentException("ERC20 requires at least 500 USDT");
        }
        public Tether(String orderId, String decimalAmount, Network network) {
            this(orderId, decimal(decimalAmount), network, null, null, null, null);
        }
        @JsonProperty("currency") public String currency() { return "USDT"; }
    }

    /** An invoice quoted from a positive integer Toman amount. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public record TomanQuote(@JsonProperty("order_id") String orderId,
                             @JsonProperty("amount_toman") long amountToman,
                             Network network, Language language,
                             @JsonProperty("shop_id") String shopId,
                             String description) {
        public TomanQuote { requireText(orderId,"orderId"); requirePositive(amountToman, "amountToman"); Objects.requireNonNull(network,"network"); }
        public TomanQuote(String orderId, long amountToman, Network network) { this(orderId,amountToman,network,null,null,null); }
    }

    /** Bank/card invoice. Amount is Toman; store the final amount from the response. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public record BankInvoice(String orderId, String deviceId, long amountToman,
                              Rail rail, TrackingMode trackingMode, Distribution distribution,
                              Integer expiresInMinutes, String shopId) {
        public BankInvoice {
            requireText(orderId,"orderId"); requireText(deviceId,"deviceId"); requirePositive(amountToman,"amountToman");
            Objects.requireNonNull(rail,"rail");
            if (expiresInMinutes != null && (expiresInMinutes < 10 || expiresInMinutes > 30)) throw new IllegalArgumentException("expiry must be 10–30 minutes");
            if (rail == Rail.shaba && distribution == Distribution.multiple) throw new IllegalArgumentException("Shaba is single-destination");
        }
        public BankInvoice(String orderId, String deviceId, long amountToman, Rail rail) { this(orderId,deviceId,amountToman,rail,null,null,null,null); }
    }

    static String requireText(String value, String name) {
        if (value == null || value.isBlank() || value.length() > 512 || value.chars().anyMatch(Character::isISOControl)) throw new IllegalArgumentException("Invalid " + name);
        return value;
    }
    static void requirePositive(long value, String name) {
        if (value <= 0 || value > 9_007_199_254_740_991L) throw new IllegalArgumentException("Invalid " + name);
    }
    static BigDecimal decimal(String value) {
        if (value == null || !value.matches("[0-9]{1,24}(?:\\.[0-9]{1,24})?")) throw new IllegalArgumentException("Invalid decimal amount");
        return new BigDecimal(value);
    }
    static void requireDecimal(BigDecimal amount) {
        if (amount == null || amount.signum() <= 0 || amount.scale() < 0 || amount.scale() > 24 || amount.precision() - amount.scale() > 24) throw new IllegalArgumentException("Invalid decimal amount");
    }
}

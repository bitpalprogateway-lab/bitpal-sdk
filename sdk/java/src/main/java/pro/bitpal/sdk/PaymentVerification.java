package pro.bitpal.sdk;

import com.fasterxml.jackson.databind.JsonNode;
import java.math.BigDecimal;
import java.security.MessageDigest;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import static pro.bitpal.sdk.PaymentRequests.*;

/** Fail-closed reconciliation of authoritative inquiry data, independent of webhook authentication. */
public final class PaymentVerification {
    private PaymentVerification() {}
    /** Verify HMAC-SHA256 X-Signature against the original request bytes, not reserialized JSON. */
    public static boolean verifyWebhook(byte[] body, String signature, byte[] secret) {
        if (body == null || body.length > 1_048_576 || secret == null || secret.length == 0 || signature == null || !signature.matches("[a-fA-F0-9]{64}")) return false;
        try {
            Mac mac = Mac.getInstance("HmacSHA256"); mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            return MessageDigest.isEqual(mac.doFinal(body), HexFormat.of().parseHex(signature));
        } catch (java.security.GeneralSecurityException | IllegalArgumentException e) { return false; }
    }
    /** Verify exact decimal USDT amount, invoice/order IDs, currency, network and final state. */
    public static boolean verifyTetherStatus(JsonNode response, String paymentId, String orderId, String amount, Network network) {
        try {
            BitPalClient.validatePaymentId(paymentId); requireText(orderId,"orderId"); BigDecimal expected = decimal(amount); requireDecimal(expected);
            if (response == null || network == null) return false;
            JsonNode d = response.path("data"); JsonNode actual = d.path("amount");
            return same(d,"payment_id",paymentId) && same(d,"order_id",orderId) && same(d,"currency","USDT") && same(d,"network",network.name())
                && same(d,"status","confirmed") && actual.isTextual() && expected.compareTo(decimal(actual.textValue())) == 0;
        } catch (IllegalArgumentException e) { return false; }
    }
    /** Verify the invoice/order IDs, final payable Toman amount and exact PAID state. */
    public static boolean verifyBankStatus(JsonNode response, String invoiceId, String orderId, long payableToman) {
        try {
            BitPalClient.validateBankId(invoiceId); requireText(orderId,"orderId"); requirePositive(payableToman,"payableToman");
            if (response == null) return false;
            JsonNode d = response.path("data");
            return canonicalInteger(d.path("id"), invoiceId) && same(d,"order_id",orderId) && same(d,"status","PAID") && canonicalInteger(d.path("amount_toman"),Long.toString(payableToman));
        } catch (IllegalArgumentException e) { return false; }
    }
    private static boolean same(JsonNode node,String key,String expected) { JsonNode field = node.path(key); return field.isTextual() && expected.equals(field.textValue()); }
    private static boolean canonicalInteger(JsonNode value,String expected) { return (value.isTextual() && expected.equals(value.textValue())) || (value.isIntegralNumber() && expected.equals(value.asText())); }
}

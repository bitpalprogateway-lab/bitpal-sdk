package pro.bitpal.sdk;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.ByteArrayOutputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.ByteBuffer;
import java.time.Duration;
import java.util.List;
import java.util.Objects;
import java.util.concurrent.*;
import java.util.concurrent.Flow;

import static pro.bitpal.sdk.BitPalException.Kind.*;
import static pro.bitpal.sdk.PaymentRequests.*;

/** Thread-safe merchant client; no redirects, no SDK-level retries, fixed production HTTPS origin. */
public final class BitPalClient {
    private static final String BASE = "https://bitpal.pro/api/v1";
    private static final int LIMIT = 1_048_576;
    private static final ObjectMapper JSON = new ObjectMapper().enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS).enable(DeserializationFeature.FAIL_ON_READING_DUP_TREE_KEY);
    private final String key, base;
    private final Duration timeout;
    private final HttpClient http;
    public BitPalClient(String key) { this(key, Duration.ofSeconds(15)); }
    public BitPalClient(String key, Duration timeout) { this(key, timeout, BASE); }
    // Package-private loopback injection is only for the test suite. Public construction cannot override the origin.
    BitPalClient(String key, Duration timeout, String base) {
        if (key == null || !key.matches("[!-~]{1,512}")) throw new IllegalArgumentException("Invalid API key");
        if (timeout == null || timeout.compareTo(Duration.ofMillis(1)) < 0 || timeout.compareTo(Duration.ofSeconds(60)) > 0) throw new IllegalArgumentException("Invalid timeout");
        this.key = key; this.timeout = timeout; this.base = base;
        this.http = HttpClient.newBuilder().connectTimeout(timeout).followRedirects(HttpClient.Redirect.NEVER).build();
    }
    /** Creates a direct USDT payment; issuance is not confirmation. */
    public JsonNode createTether(Tether request) { return request("POST", "/payment/create", Objects.requireNonNull(request,"request")); }
    /** Creates an USDT payment quoted from Toman. */
    public JsonNode createTetherFromToman(TomanQuote request) { return request("POST", "/payment/create-from-toman", Objects.requireNonNull(request,"request")); }
    /** Creates a bank/card payment. */
    public JsonNode createBankInvoice(BankInvoice request) { return request("POST", "/card-to-card/invoices", Objects.requireNonNull(request,"request")); }
    /** Fetches the exact USDT payment ID without altering state. */
    public JsonNode getPayment(String paymentId) { validatePaymentId(paymentId); return request("GET", "/payments/" + paymentId, null); }
    /** Fetches the bank invoice by its positive numeric ID. */
    public JsonNode getBankInvoice(long invoiceId) { return getBankInvoice(Long.toString(invoiceId)); }
    /** Fetches a bank invoice with a canonical numeric identifier, including identifiers larger than JS's safe integer. */
    public JsonNode getBankInvoice(String invoiceId) { validateBankId(invoiceId); return request("GET", "/card-to-card/invoices/" + invoiceId, null); }
    /** Fetches and reconciles USDT with the exact saved payment, order, amount, and network. */
    public boolean verifyTether(String paymentId, String orderId, String amount, Network network) {
        validatePaymentId(paymentId); requireText(orderId,"orderId"); requireDecimal(decimal(amount)); Objects.requireNonNull(network,"network");
        return PaymentVerification.verifyTetherStatus(getPayment(paymentId),paymentId,orderId,amount,network);
    }
    /** Fetches and reconciles the final payable bank amount with the saved invoice and order. */
    public boolean verifyBank(String invoiceId, String orderId, long amountToman) {
        validateBankId(invoiceId); requireText(orderId,"orderId"); requirePositive(amountToman,"amountToman");
        return PaymentVerification.verifyBankStatus(getBankInvoice(invoiceId),invoiceId,orderId,amountToman);
    }
    static void validatePaymentId(String id) { if (id == null || !id.matches("[A-Za-z0-9_-]{1,64}")) throw new IllegalArgumentException("Invalid payment ID"); }
    static void validateBankId(String id) { if (id == null || !id.matches("[1-9][0-9]{0,18}")) throw new IllegalArgumentException("Invalid invoice ID"); }

    private JsonNode request(String method, String path, Object body) {
        HttpRequest.Builder b = HttpRequest.newBuilder(URI.create(base + path)).timeout(timeout)
            .header("X-API-KEY", key).header("Accept", "application/json");
        if (body != null) {
            try { b.header("Content-Type", "application/json").method(method, HttpRequest.BodyPublishers.ofByteArray(JSON.writeValueAsBytes(body))); }
            catch (JsonProcessingException e) { throw new IllegalArgumentException("Invalid request body"); }
        } else b.method(method, HttpRequest.BodyPublishers.noBody());
        CompletableFuture<HttpResponse<byte[]>> pending = http.sendAsync(b.build(), info -> new LimitedBody());
        try {
            HttpResponse<byte[]> response = pending.get(timeout.toMillis(), TimeUnit.MILLISECONDS);
            if (response.statusCode() < 200 || response.statusCode() >= 300) throw new BitPalException(HTTP, response.statusCode());
            JsonNode result = JSON.readTree(response.body());
            if (result == null || !result.isObject()) throw new BitPalException(RESPONSE, 0);
            return result;
        } catch (ExecutionException e) { throw new BitPalException(e.getCause() instanceof Oversize ? RESPONSE : TRANSPORT,0); }
        catch (TimeoutException e) { pending.cancel(true); throw new BitPalException(TRANSPORT,0); }
        catch (InterruptedException e) { pending.cancel(true); Thread.currentThread().interrupt(); throw new BitPalException(TRANSPORT,0); }
        catch (java.io.IOException e) { throw new BitPalException(RESPONSE,0); }
    }
    private static final class Oversize extends RuntimeException { }
    /** Abort before accumulating more than a MiB of response bytes. */
    private static final class LimitedBody implements HttpResponse.BodySubscriber<byte[]> {
        final ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        final CompletableFuture<byte[]> result = new CompletableFuture<>();
        Flow.Subscription sub;
        public CompletionStage<byte[]> getBody() { return result; }
        public void onSubscribe(Flow.Subscription s) { sub = s; s.request(1); }
        public void onNext(List<ByteBuffer> buffers) {
            for (ByteBuffer b : buffers) {
                if (b.remaining() > LIMIT - bytes.size()) { sub.cancel(); result.completeExceptionally(new Oversize()); return; }
                byte[] chunk = new byte[b.remaining()]; b.get(chunk); bytes.writeBytes(chunk);
            }
            sub.request(1);
        }
        public void onError(Throwable t) { result.completeExceptionally(t); }
        public void onComplete() { result.complete(bytes.toByteArray()); }
    }
}

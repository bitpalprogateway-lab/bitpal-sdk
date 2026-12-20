package pro.bitpal.sdk;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import static pro.bitpal.sdk.PaymentRequests.*;
import static org.junit.jupiter.api.Assertions.*;

final class BitPalClientTest {
    private static final ObjectMapper JSON = new ObjectMapper();
    private HttpServer server;
    private BitPalClient client;
    private final List<String> paths = new ArrayList<>();
    private final List<JsonNode> bodies = new ArrayList<>();
    private final List<String> auth = new ArrayList<>();
    private volatile int status = 200;
    private volatile byte[] payload = "{\"demo\":true}".getBytes(StandardCharsets.UTF_8);
    @BeforeEach void setup() throws Exception {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
        server.createContext("/api/v1", exchange -> {
            try {
                synchronized (paths) { paths.add(exchange.getRequestMethod()+" "+exchange.getRequestURI()); auth.add(exchange.getRequestHeaders().getFirst("X-API-KEY")); }
                byte[] b=exchange.getRequestBody().readAllBytes();
                if (b.length > 0) synchronized (bodies) { bodies.add(JSON.readTree(b)); }
                if(status==302) exchange.getResponseHeaders().set("Location","http://127.0.0.1:"+server.getAddress().getPort()+"/api/v1/unexpected");
                exchange.getResponseHeaders().set("Content-Type","application/json"); exchange.sendResponseHeaders(status,payload.length); exchange.getResponseBody().write(payload);
            } finally { exchange.close(); }
        });
        server.start(); client=new BitPalClient("test-key",Duration.ofSeconds(3),"http://127.0.0.1:"+server.getAddress().getPort()+"/api/v1");
    }
    @AfterEach void cleanup() { server.stop(0); }
    @Test void allFiveOperationsAndExactJson() throws Exception {
        assertTrue(client.createTether(new Tether("order-1","25.125",Network.BEP20)).path("demo").asBoolean());
        client.createTetherFromToman(new TomanQuote("order-2",1_250_000,Network.TRC20));
        client.createBankInvoice(new BankInvoice("order-3","device",1_250_000,Rail.card,TrackingMode.coded,Distribution.same,30,null));
        client.getPayment("PAY_1"); client.getBankInvoice(481);
        assertEquals(List.of("POST /api/v1/payment/create","POST /api/v1/payment/create-from-toman","POST /api/v1/card-to-card/invoices","GET /api/v1/payments/PAY_1","GET /api/v1/card-to-card/invoices/481"),paths);
        assertEquals(List.of("test-key","test-key","test-key","test-key","test-key"),auth);
        assertEquals(JSON.readTree("{\"order_id\":\"order-1\",\"amount\":25.125,\"network\":\"BEP20\",\"currency\":\"USDT\"}"),bodies.get(0));
        assertEquals(JSON.readTree("{\"order_id\":\"order-2\",\"amount_toman\":1250000,\"network\":\"TRC20\"}"),bodies.get(1));
        assertEquals(JSON.readTree("{\"orderId\":\"order-3\",\"deviceId\":\"device\",\"amountToman\":1250000,\"rail\":\"card\",\"trackingMode\":\"coded\",\"distribution\":\"same\",\"expiresInMinutes\":30}"),bodies.get(2));
    }
    @Test void refuseInvalidInputsBeforeNetwork() {
        assertThrows(IllegalArgumentException.class, ()->client.getPayment("../../foo")); assertThrows(IllegalArgumentException.class, ()->client.getBankInvoice("0")); assertThrows(IllegalArgumentException.class, ()->new BitPalClient("invalid\r\nheader"));
        assertThrows(IllegalArgumentException.class, ()->new Tether("order","-1",Network.BEP20)); assertThrows(IllegalArgumentException.class, ()->new TomanQuote("order",0,Network.BEP20)); assertTrue(paths.isEmpty());
    }
    @Test void rejectRedirectAndDoNotExposeResponseBody() {
        status=302; payload="secret-like response".getBytes(StandardCharsets.UTF_8);
        BitPalException error=assertThrows(BitPalException.class,()->client.getPayment("PAY_1")); assertEquals(302,error.statusCode()); assertFalse(error.toString().contains("secret-like")); assertEquals(1,paths.size());
    }
    @Test void rejectOversizedAndMalformedResponses() {
        payload=new byte[1_048_577]; assertThrows(BitPalException.class,()->client.getPayment("PAY_1"));
        payload="{} {}".getBytes(StandardCharsets.UTF_8); assertEquals(BitPalException.Kind.RESPONSE,assertThrows(BitPalException.class,()->client.getPayment("PAY_1")).kind());
        payload="{\"data\":{},\"data\":{}}".getBytes(StandardCharsets.UTF_8); assertThrows(BitPalException.class,()->client.getPayment("PAY_1"));
    }
    @Test void checkReconciliationViaActualInquiry() {
        payload="{\"data\":{\"payment_id\":\"PAY_1\",\"order_id\":\"order\",\"amount\":\"25.00000000\",\"network\":\"BEP20\",\"currency\":\"USDT\",\"status\":\"confirmed\"}}".getBytes(StandardCharsets.UTF_8);
        assertTrue(client.verifyTether("PAY_1","order","25",Network.BEP20)); assertFalse(client.verifyTether("PAY_1","order","25.00000001",Network.BEP20)); assertFalse(client.verifyTether("PAY_1","order","25",Network.TRC20)); assertFalse(client.verifyTether("PAY_1","other","25",Network.BEP20));
        payload="{\"data\":{\"id\":481,\"order_id\":\"order\",\"amount_toman\":1250723,\"status\":\"PAID\"}}".getBytes(StandardCharsets.UTF_8);
        assertTrue(client.verifyBank("481","order",1250723)); assertFalse(client.verifyBank("481","order",1250000));
        payload="{\"data\":{\"id\":481,\"order_id\":\"order\",\"amount_toman\":1250723,\"status\":\"OPEN\"}}".getBytes(StandardCharsets.UTF_8);
        assertFalse(client.verifyBank("481","order",1250723));
    }
    @Test void webhookRawBytesConstantTimeComparison() {
        byte[] body="The quick brown fox jumps over the lazy dog".getBytes(StandardCharsets.UTF_8); byte[] key="key".getBytes(StandardCharsets.UTF_8);
        String tag="f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8";
        assertTrue(PaymentVerification.verifyWebhook(body,tag,key)); assertFalse(PaymentVerification.verifyWebhook(body,tag,"other".getBytes(StandardCharsets.UTF_8))); assertFalse(PaymentVerification.verifyWebhook("changed".getBytes(StandardCharsets.UTF_8),tag,key)); assertFalse(PaymentVerification.verifyWebhook(body,"invalid",key));
    }
}

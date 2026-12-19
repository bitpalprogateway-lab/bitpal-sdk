import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

// Java 17+, localhost demonstration only. Uses the same fictional fixtures as mock.py.
class Example {
    private static final HttpClient CLIENT = HttpClient.newBuilder()
        .connectTimeout(Duration.ofSeconds(5))
        .followRedirects(HttpClient.Redirect.NEVER)
        .build();

    private static void create(String path, String json) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:8765/api/v1/" + path))
            .timeout(Duration.ofSeconds(15))
            .header("X-API-KEY", "example-only")
            .header("Accept", "application/json")
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(json)).build();
        var result = CLIENT.send(request, HttpResponse.BodyHandlers.discarding());
        if (result.statusCode() < 200 || result.statusCode() >= 300) {
            throw new IllegalStateException("BitPal HTTP " + result.statusCode());
        }
        System.out.println(path + ": response received");
    }

    public static void main(String[] args) throws Exception {
        create("payment/create", "{\"amount\":100,\"currency\":\"USDT\",\"network\":\"BEP20\",\"language\":\"fa\",\"order_id\":\"sdk-tether-example\"}");
        create("payment/create-from-toman", "{\"amount_toman\":1250000,\"network\":\"BEP20\",\"language\":\"fa\",\"order_id\":\"sdk-toman-example\"}");
        create("card-to-card/invoices", "{\"orderId\":\"sdk-card-example\",\"deviceId\":\"0123456789abcdef0123456789abcdef\",\"shopId\":\"shop_example\",\"amountToman\":1250000,\"rail\":\"card\",\"trackingMode\":\"coded\",\"distribution\":\"same\",\"expiresInMinutes\":30}");
    }
}

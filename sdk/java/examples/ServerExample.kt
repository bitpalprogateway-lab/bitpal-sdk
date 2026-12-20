import pro.bitpal.sdk.BitPalClient
import pro.bitpal.sdk.PaymentRequests.Network
import pro.bitpal.sdk.PaymentRequests.Tether
import pro.bitpal.sdk.PaymentVerification

// Call only after authenticating the customer and deriving amounts from the saved server-side order.
fun issueTether(client: BitPalClient, savedOrderId: String, savedAmount: String) =
    client.createTether(Tether(savedOrderId, savedAmount, Network.BEP20))

fun verifiedTether(client: BitPalClient, raw: ByteArray, signature: String,
                   webhookSecret: ByteArray, savedPaymentId: String, savedOrderId: String,
                   savedExactAmount: String, network: Network): Boolean =
    PaymentVerification.verifyWebhook(raw, signature, webhookSecret) &&
        client.verifyTether(savedPaymentId, savedOrderId, savedExactAmount, network)

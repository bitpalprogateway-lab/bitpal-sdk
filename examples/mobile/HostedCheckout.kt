import java.net.URI

// Use on the hosted URL returned by your authenticated merchant backend.
private val checkoutUrl =
    Regex("""https://bitpal\.pro/(?:pay/PAY_[A-Za-z0-9_-]+|card-pay/[A-Za-z0-9_-]+)""")

fun bitPalHostedCheckout(value: String): URI {
    require(checkoutUrl.matches(value)) { "Unexpected BitPal hosted checkout URL." }
    return URI(value)
}

fun main() {
    bitPalHostedCheckout("https://bitpal.pro/pay/PAY_demo")
    bitPalHostedCheckout("https://bitpal.pro/card-pay/demo_token")
    for (url in listOf(
        "https://bitpal.pro.evil.test/pay/PAY_demo",
        "https://bitpal.pro:443/pay/PAY_demo",
        "https://bitpal.pro/card-pay/demo?next=evil",
        "https://bitpal.pro/card-pay/demo%2Fextra"
    )) check(runCatching { bitPalHostedCheckout(url) }.isFailure)
    println("Hosted checkout URL guard passed.")
}

/// A payment choice to send to the merchant's own authenticated backend.
enum BitPalPaymentMethod { tether, tomanToTether, cardToCard }

/// State reported by the merchant's backend, only for presentation in the app.
enum BitPalOrderState { pending, paid, failed, canceled, expired, unknown }

/// Callback that sends an authenticated order request to the merchant backend.
///
/// The backend returns a map with 'orderId' and 'checkoutUrl' fields.
/// The backend must read trusted order details, create the BitPal payment,
/// persist its immutable details, and return a hosted checkout URL.
typedef CreateCheckout = Future<Map<String, Object?>> Function(
  String orderId,
  BitPalPaymentMethod method,
);

/// Callback that reads previously saved order state from the merchant backend.
///
/// Response shape: {'orderId': orderId, 'status': 'pending'|'paid'|...}.
/// It must authenticate the user, check ownership, and report only state
/// established by server-side payment verification.
typedef ReadOrderState = Future<Map<String, Object?>> Function(String orderId);

/// Adapter for opening the system browser, e.g. Flutter's url_launcher.
typedef ExternalCheckoutLauncher = Future<bool> Function(Uri url);

const _origin = 'https://bitpal.pro';
final _checkoutPath = RegExp(
  r'^/(?:pay/PAY_[A-Za-z0-9_-]+|card-pay/[A-Za-z0-9_-]+)$',
);

/// Parses only a hosted checkout URL from the exact BitPal HTTPS origin.
///
/// No userinfo, explicit port, custom host, query, fragment, encoded path
/// separator, or arbitrary path is accepted. Exceptions omit the URL so that
/// they do not disclose the checkout token when accidentally logged.
Uri parseBitPalCheckoutUrl(String value) {
  // Check the raw URL before URI normalization to reject encoded and
  // otherwise ambiguous variants. Do not silently trim or repair input.
  if (value.length > 2048 || !value.startsWith('$_origin/')) {
    throw const FormatException('Unexpected BitPal hosted checkout URL.');
  }
  final path = value.substring(_origin.length);
  final match = _checkoutPath.firstMatch(path);
  final uri = Uri.tryParse(value);
  if (uri == null ||
      match == null ||
      match.end != path.length ||
      uri.host != 'bitpal.pro' ||
      uri.scheme != 'https' ||
      uri.hasPort ||
      uri.userInfo.isNotEmpty ||
      uri.hasQuery ||
      uri.hasFragment ||
      uri.path != path) {
    throw const FormatException('Unexpected BitPal hosted checkout URL.');
  }
  return uri;
}

/// A checkout returned for the requested merchant order.
final class BitPalCheckoutSession {
  const BitPalCheckoutSession._(this.orderId, this.method, this.url);

  /// Merchant order identifier.
  final String orderId;

  /// Requested payment choice.
  final BitPalPaymentMethod method;

  /// Validated hosted URL. Treat it as sensitive; do not log it.
  final Uri url;
}

/// Client-side bridge to an application's own merchant backend.
///
/// No BitPal merchant API key, webhook secret, amount or confirmation result
/// comes from the mobile client. Calls are explicitly initiated and are not
/// automatically retried or polled.
final class BitPalCheckoutClient {
  const BitPalCheckoutClient({
    required CreateCheckout createCheckout,
    required ReadOrderState readOrderState,
  }) : _createCheckout = createCheckout,
       _readOrderState = readOrderState;

  final CreateCheckout _createCheckout;
  final ReadOrderState _readOrderState;

  /// Creates a checkout via the authenticated backend.
  ///
  /// The application supplies the order identifier, not the payable amount.
  /// If issuance fails or times out, check the backend's existing order
  /// status before manually issuing another request.
  Future<BitPalCheckoutSession> startCheckout({
    required String orderId,
    required BitPalPaymentMethod method,
  }) async {
    _validateOrderId(orderId);
    final response = await _createCheckout(orderId, method);
    if (response['orderId'] != orderId || response['checkoutUrl'] is! String) {
      throw const FormatException('Checkout response did not match the order.');
    }
    final url = parseBitPalCheckoutUrl(response['checkoutUrl']! as String);
    final isCardCheckout = url.path.startsWith('/card-pay/');
    if (isCardCheckout != (method == BitPalPaymentMethod.cardToCard)) {
      throw const FormatException(
        'Checkout response did not match the method.',
      );
    }
    return BitPalCheckoutSession._(orderId, method, url);
  }

  /// Opens a validated checkout through the caller-supplied system launcher.
  ///
  /// A true result shows only that the launcher accepted the request. It says
  /// nothing about payment success.
  Future<bool> openCheckout(
    BitPalCheckoutSession session,
    ExternalCheckoutLauncher launch,
  ) {
    final url = parseBitPalCheckoutUrl(session.url.toString());
    return launch(url);
  }

  /// Reads the merchant backend's view of an order once, for app presentation.
  ///
  /// An unknown or malformed status is not a successful payment. This method
  /// does not verify blockchain or bank data and must never be used to fulfill
  /// an order on the client.
  Future<BitPalOrderState> readStatus(String orderId) async {
    _validateOrderId(orderId);
    final response = await _readOrderState(orderId);
    if (response['orderId'] != orderId || response['status'] is! String) {
      throw const FormatException('Status response did not match the order.');
    }
    return switch (response['status']) {
      'pending' => BitPalOrderState.pending,
      'paid' => BitPalOrderState.paid,
      'failed' => BitPalOrderState.failed,
      'canceled' => BitPalOrderState.canceled,
      'expired' => BitPalOrderState.expired,
      _ => BitPalOrderState.unknown,
    };
  }
}

void _validateOrderId(String orderId) {
  if (orderId.isEmpty ||
      orderId.length > 128 ||
      orderId.trim() != orderId ||
      orderId.codeUnits.any((unit) => unit < 32 || unit == 127)) {
    throw ArgumentError('Invalid order identifier.');
  }
}

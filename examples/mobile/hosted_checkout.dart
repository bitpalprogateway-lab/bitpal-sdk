// Expects a checkout URL from the merchant's authenticated backend, never the BitPal API.
final _checkoutPath = RegExp(r'^/(?:pay/PAY_[A-Za-z0-9_-]+|card-pay/[A-Za-z0-9_-]+)$');

Uri bitPalHostedCheckout(String value) {
  final uri = Uri.tryParse(value);
  // Raw string validation excludes credentials, custom ports, encoded separators,
  // query/fragment values, and paths outside the two hosted payment routes.
  const origin = 'https://bitpal.pro';
  final path = value.startsWith('$origin/') ? value.substring(origin.length) : '';
  if (uri == null || _checkoutPath.firstMatch(path)?.end != path.length ||
      uri.host != 'bitpal.pro' || uri.scheme != 'https') {
    throw const FormatException('Unexpected BitPal hosted checkout URL.');
  }
  return uri;
}

void main() {
  bitPalHostedCheckout('https://bitpal.pro/pay/PAY_demo');
  bitPalHostedCheckout('https://bitpal.pro/card-pay/demo_token');
  for (final url in [
    'https://bitpal.pro.evil.test/pay/PAY_demo',
    'https://bitpal.pro:443/pay/PAY_demo',
    'https://bitpal.pro/card-pay/demo?next=evil',
    'https://bitpal.pro/card-pay/demo%2Fextra',
  ]) {
    try {
      bitPalHostedCheckout(url);
      throw StateError('Unexpected URL accepted.');
    } on FormatException {
      // Expected.
    }
  }
  print('Hosted checkout URL guard passed.');
}

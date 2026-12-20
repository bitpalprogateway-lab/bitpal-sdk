import 'package:bitpal_checkout/bitpal_checkout.dart';

/// Runnable mock only. No request goes to any real payment service.
Future<void> main() async {
  final client = BitPalCheckoutClient(
    createCheckout: (orderId, method) async => {
      'orderId': orderId,
      'checkoutUrl': method == BitPalPaymentMethod.cardToCard
          ? 'https://bitpal.pro/card-pay/mock_token'
          : 'https://bitpal.pro/pay/PAY_mock',
    },
    readOrderState: (orderId) async => {
      'orderId': orderId,
      'status': 'pending',
    },
  );

  final session = await client.startCheckout(
    orderId: 'order-1',
    method: BitPalPaymentMethod.cardToCard,
  );

  // Simulated external launcher; do not open mock URLs in a real browser.
  final opened = await client.openCheckout(session, (_) async => false);
  final state = await client.readStatus(session.orderId);
  print('Mock launch: $opened; mock backend state: ${state.name}');
}

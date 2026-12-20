import 'package:bitpal_checkout/bitpal_checkout.dart';
import 'package:test/test.dart';

const order = 'order-42';
const tetherUrl = 'https://bitpal.pro/pay/PAY_demo';
const cardUrl = 'https://bitpal.pro/card-pay/demo_token';

BitPalCheckoutClient client({
  Map<String, Object?>? checkout,
  Map<String, Object?>? status,
}) => BitPalCheckoutClient(
  createCheckout: (id, method) async =>
      checkout ??
      {
        'orderId': id,
        'checkoutUrl': method == BitPalPaymentMethod.cardToCard
            ? cardUrl
            : tetherUrl,
      },
  readOrderState: (id) async => status ?? {'orderId': id, 'status': 'paid'},
);

void main() {
  test('accepts both documented exact hosted routes', () {
    expect(parseBitPalCheckoutUrl(tetherUrl).toString(), tetherUrl);
    expect(parseBitPalCheckoutUrl(cardUrl).toString(), cardUrl);
  });

  final invalidUrls = [
    '',
    'http://bitpal.pro/pay/PAY_demo',
    'https://bitpal.pro.evil.test/pay/PAY_demo',
    'https://evil.test@bitpal.pro/pay/PAY_demo',
    'https://bitpal.pro:443/pay/PAY_demo',
    'https://bitpal.pro:8443/pay/PAY_demo',
    'https://BITPAL.PRO/pay/PAY_demo',
    'https://www.bitpal.pro/pay/PAY_demo',
    'https://bitpal.pro./pay/PAY_demo',
    'https://bitpal.pro/card-pay/demo?next=evil',
    'https://bitpal.pro/card-pay/demo#fragment',
    'https://bitpal.pro/card-pay/demo%2Fextra',
    'https://bitpal.pro/pay/PAY_demo/extra',
    'https://bitpal.pro/pay/demo',
    'https://bitpal.pro/pay/PAY_',
    'https://bitpal.pro/card-pay/',
    'https://bitpal.pro/card-pay/..',
    'https://bitpal.pro/pay/../card-pay/token',
    'https://bitpal.pro/card-pay/demo\\extra',
    'https://bitpal.pro/%63ard-pay/demo',
    'https://bitpal.pro/card-pay/demo\n',
    ' https://bitpal.pro/card-pay/demo',
    'https://bitpal.pro/card-pay/token ',
    'https://bitpal.pro/card-pay/demo?',
    'https://bitpal.pro/card-pay/demo#',
    'https://bitpal.pro/card-pay/${List.filled(2048, 'a').join()}',
    '/card-pay/demo',
    'javascript:alert(1)',
  ];
  for (var index = 0; index < invalidUrls.length; index++) {
    final url = invalidUrls[index];
    test('rejects unsafe hosted URL variant $index', () {
      expect(() => parseBitPalCheckoutUrl(url), throwsFormatException);
    });
  }

  test('passes the order and three choices to the merchant callback', () async {
    final calls = <BitPalPaymentMethod>[];
    final checkoutClient = BitPalCheckoutClient(
      createCheckout: (id, method) async {
        expect(id, order);
        calls.add(method);
        return {
          'orderId': id,
          'checkoutUrl': method == BitPalPaymentMethod.cardToCard
              ? cardUrl
              : tetherUrl,
        };
      },
      readOrderState: (id) async => {'orderId': id, 'status': 'pending'},
    );
    for (final method in BitPalPaymentMethod.values) {
      final checkout = await checkoutClient.startCheckout(
        orderId: order,
        method: method,
      );
      expect(checkout.orderId, order);
      expect(checkout.method, method);
      expect(checkout.url.host, 'bitpal.pro');
    }
    expect(calls, BitPalPaymentMethod.values);
  });

  test('rejects an order mismatch', () async {
    await expectLater(
      client(checkout: {'orderId': 'other', 'checkoutUrl': tetherUrl})
          .startCheckout(orderId: order, method: BitPalPaymentMethod.tether),
      throwsFormatException,
    );
  });

  test('rejects a payment method mismatch', () async {
    await expectLater(
      client(checkout: {'orderId': order, 'checkoutUrl': cardUrl})
          .startCheckout(orderId: order, method: BitPalPaymentMethod.tether),
      throwsFormatException,
    );
  });

  test('rejects missing checkout URL', () async {
    await expectLater(
      client(checkout: {'orderId': order})
          .startCheckout(orderId: order, method: BitPalPaymentMethod.tether),
      throwsFormatException,
    );
  });

  test('rejects unsafe URL provided by backend', () async {
    await expectLater(
      client(
        checkout: {
          'orderId': order,
          'checkoutUrl': 'https://evil.test/card-pay/demo',
        },
      ).startCheckout(orderId: order, method: BitPalPaymentMethod.cardToCard),
      throwsFormatException,
    );
  });

  test('checks order before backend call', () async {
    final checkoutClient = BitPalCheckoutClient(
      createCheckout: (id, method) async => throw StateError('unexpected call'),
      readOrderState: (id) async => throw StateError('unexpected call'),
    );
    await expectLater(
      checkoutClient.startCheckout(
        orderId: '  ',
        method: BitPalPaymentMethod.tether,
      ),
      throwsArgumentError,
    );
    await expectLater(
      checkoutClient.readStatus('bad\norder'),
      throwsArgumentError,
    );
  });

  test('opening a checkout does not read or confirm status', () async {
    var statusCalls = 0;
    final checkoutClient = BitPalCheckoutClient(
      createCheckout: (id, method) async => {
        'orderId': id,
        'checkoutUrl': tetherUrl,
      },
      readOrderState: (id) async {
        statusCalls++;
        return {'orderId': id, 'status': 'paid'};
      },
    );
    final session = await checkoutClient.startCheckout(
      orderId: order,
      method: BitPalPaymentMethod.tether,
    );
    expect(
      await checkoutClient.openCheckout(session, (url) async {
        expect(url.toString(), tetherUrl);
        return true;
      }),
      isTrue,
    );
    expect(statusCalls, 0);
    expect(
      await checkoutClient.openCheckout(session, (url) async => false),
      isFalse,
    );
  });

  test('reads the backend status exactly once', () async {
    var calls = 0;
    final checkoutClient = BitPalCheckoutClient(
      createCheckout: (id, method) async => throw StateError('unexpected call'),
      readOrderState: (id) async {
        calls++;
        return {'orderId': id, 'status': 'paid'};
      },
    );
    expect(await checkoutClient.readStatus(order), BitPalOrderState.paid);
    expect(calls, 1);
  });

  test('unknown statuses never map to paid', () async {
    for (final value in ['success', 'confirmed', 'PAID', 'unrecognized']) {
      expect(
        await client(status: {'orderId': order, 'status': value})
            .readStatus(order),
        BitPalOrderState.unknown,
      );
    }
    for (final value in BitPalOrderState.values) {
      if (value == BitPalOrderState.unknown) continue;
      expect(
        await client(status: {'orderId': order, 'status': value.name})
            .readStatus(order),
        value,
      );
    }
  });

  test('rejects bad status response', () async {
    await expectLater(
      client(status: {'orderId': 'other', 'status': 'paid'}).readStatus(order),
      throwsFormatException,
    );
    await expectLater(
      client(status: {'orderId': order, 'status': true}).readStatus(order),
      throwsFormatException,
    );
  });

  test('does not retry a failed checkout request', () async {
    var calls = 0;
    final checkoutClient = BitPalCheckoutClient(
      createCheckout: (id, method) async {
        calls++;
        throw StateError('backend unavailable');
      },
      readOrderState: (id) async => throw StateError('not queried'),
    );
    await expectLater(
      checkoutClient.startCheckout(
        orderId: order,
        method: BitPalPaymentMethod.tether,
      ),
      throwsStateError,
    );
    expect(calls, 1);
  });
}

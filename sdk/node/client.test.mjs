import assert from 'node:assert/strict';
import test from 'node:test';
import { BitPalClient, BitPalError } from './client.mjs';

test('five operations stay on the official origin and use the expected method', async () => {
  const calls = [];
  const client = new BitPalClient({ apiKey: 'fixture-only', fetchImpl: async (url, init) => {
    calls.push([init.method, new URL(url).pathname, init.redirect, init.headers['X-API-KEY'], init.body]);
    return new Response('{"fixture":true}', { status: 200 });
  } });
  await client.createTether({ order_id: 'sample-1' });
  await client.createTetherFromToman({ order_id: 'sample-2' });
  await client.createCardInvoice({ orderId: 'sample-3' });
  await client.getTether('PAY_example');
  await client.getCardInvoice('481');
  assert.deepEqual(calls.map(x => x.slice(0, 3)), [
    ['POST', '/api/v1/payment/create', 'error'],
    ['POST', '/api/v1/payment/create-from-toman', 'error'],
    ['POST', '/api/v1/card-to-card/invoices', 'error'],
    ['GET', '/api/v1/payments/PAY_example', 'error'],
    ['GET', '/api/v1/card-to-card/invoices/481', 'error'],
  ]);
  assert.equal(calls[0][3], 'fixture-only');
  assert.equal(calls[0][4], '{"order_id":"sample-1"}');
  assert.equal(calls[3][4], undefined);
});

test('rejects invalid IDs without a request and keeps errors redacted', async () => {
  let calls = 0;
  const client = new BitPalClient({ apiKey: 'fixture-only', fetchImpl: async () => {
    calls++;
    return new Response('sensitive raw response', { status: 429 });
  } });
  assert.throws(() => client.getTether('???'), TypeError);
  assert.throws(() => client.getCardInvoice(481), TypeError);
  assert.equal(calls, 0);
  await assert.rejects(client.getCardInvoice('481'), (error) =>
    error instanceof BitPalError && error.status === 429 && !error.message.includes('sensitive'));
});

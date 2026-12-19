import assert from 'node:assert/strict';
import { createHmac } from 'node:crypto';
import { verifySignature } from './verify-webhook.mjs';

const secret = 'local-test-only';
for (const event of [
  { payment_id: 'PAY_example', status: 'confirmed' },
  { event: 'card_to_card.invoice.paid', invoiceId: 481 },
]) {
  const before = Buffer.from(JSON.stringify(event));
  const signature = createHmac('sha256', secret).update(before).digest('hex');
  assert.equal(verifySignature(before, signature, secret), true);
  assert.equal(verifySignature(before, signature.toUpperCase(), secret), true);
  assert.equal(verifySignature(Buffer.concat([before, Buffer.from(' ')]), signature, secret), false);
  assert.equal(verifySignature(before, signature, 'different-test-secret'), false);
  assert.equal(verifySignature(before, 'junk', secret), false);
  assert.equal(verifySignature(before, signature, ''), false);
}
console.log('Webhook signature tests passed for both fixture types.');

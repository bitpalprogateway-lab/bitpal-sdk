import { createHmac, timingSafeEqual } from 'node:crypto';

// Call with the unmodified Buffer read from the HTTP request, before JSON parsing.
export function verifySignature(rawBody, signature, webhookSecret) {
  if (
    !Buffer.isBuffer(rawBody) ||
    typeof webhookSecret !== 'string' || webhookSecret.length === 0 ||
    typeof signature !== 'string' || !/^[a-fA-F0-9]{64}$/.test(signature)
  ) {
    return false;
  }
  const supplied = Buffer.from(signature, 'hex');
  const expected = createHmac('sha256', webhookSecret).update(rawBody).digest();
  return supplied.length === expected.length && timingSafeEqual(supplied, expected);
}

import express from 'express';
import { verifySignature } from '../../scripts/verify-webhook.mjs';

// Mount before express.json() on this path. Supply your trusted, transactional order handler.
export function bitpalWebhook({ secret, applyVerifiedEvent }) {
  if (typeof secret !== 'string' || !secret || typeof applyVerifiedEvent !== 'function') {
    throw new TypeError('Webhook secret and transactional handler are required');
  }
  const router = express.Router();
  router.post('/', express.raw({ type: 'application/json', limit: '16kb', inflate: false }), async (req, res) => {
    if (!verifySignature(req.body, req.get('X-Signature'), secret)) return res.sendStatus(401);
    let event;
    try { event = JSON.parse(req.body.toString('utf8')); }
    catch { return res.sendStatus(400); }
    if (!event || typeof event !== 'object' || Array.isArray(event)) return res.sendStatus(400);
    try {
      // The app handler must verify the live read status and match the stored order,
      // and record a deduplicated payment before resolving successfully.
      await applyVerifiedEvent({ event, eventId: req.get('X-Webhook-ID') });
      return res.sendStatus(204);
    } catch {
      return res.sendStatus(503);
    }
  });
  return router;
}

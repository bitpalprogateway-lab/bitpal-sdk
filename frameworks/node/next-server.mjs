import 'server-only';
import { BitPalClient } from '../../sdk/node/client.mjs';

// Call only after server-side authentication and loading the merchant-owned order.
// Do not expose a public route accepting arbitrary amounts, order IDs or device IDs.
export function bitpalForServer() {
  return new BitPalClient({ apiKey: process.env.BITPAL_API_KEY });
}

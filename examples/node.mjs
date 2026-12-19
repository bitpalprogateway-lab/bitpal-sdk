import {readFile} from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
const live = process.env.BITPAL_LIVE === '1';
const key = live ? process.env.BITPAL_API_KEY : 'example-only';
if (!key) throw new Error('BITPAL_API_KEY required');
const base = live ? 'https://bitpal.pro/api/v1/' : 'http://127.0.0.1:8765/api/v1/';
export async function create(path, body) {
  if (!['payment/create', 'payment/create-from-toman', 'card-to-card/invoices'].includes(path)) throw new TypeError('Unsupported operation');
  const r = await fetch(new URL(path, base), {method:'POST', redirect:'error', signal:AbortSignal.timeout(15000), headers:{'X-API-KEY':key, 'Content-Type':'application/json', Accept:'application/json'}, body:JSON.stringify(body)});
  if (!r.ok) throw new Error('BitPal HTTP '+r.status);
  return r.json();
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const input = live ? process.env.BITPAL_REQUESTS_FILE : new URL('./fixtures.json', import.meta.url);
  if (!input) throw new Error('An explicit BITPAL_REQUESTS_FILE is required for live requests');
  for (const f of JSON.parse(await readFile(input, 'utf8'))) {
    await create(f.path, f.body);
    console.log(f.path + ': response received');
  }
}

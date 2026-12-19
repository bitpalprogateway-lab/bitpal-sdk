const base = 'https://bitpal.pro/api/v1/';

export class BitPalError extends Error {
  constructor(message, status = null) {
    super(message);
    this.name = 'BitPalError';
    this.status = status;
  }
}

export class BitPalClient {
  #key;
  #fetch;
  #timeout;

  constructor({ apiKey, fetchImpl = globalThis.fetch, timeoutMs = 10000 } = {}) {
    if (typeof apiKey !== 'string' || !apiKey.trim() || /[^\x21-\x7e]/.test(apiKey)) throw new TypeError('Invalid BitPal API key');
    if (typeof fetchImpl !== 'function') throw new TypeError('Fetch is required');
    if (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 30000) throw new RangeError('Timeout must be 1–30000 ms');
    this.#key = apiKey;
    this.#fetch = fetchImpl;
    this.#timeout = timeoutMs;
  }

  createTether(payload) { return this.#request('POST', 'payment/create', payload); }
  createTetherFromToman(payload) { return this.#request('POST', 'payment/create-from-toman', payload); }
  createCardInvoice(payload) { return this.#request('POST', 'card-to-card/invoices', payload); }

  getTether(paymentId) {
    if (typeof paymentId !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(paymentId)) throw new TypeError('Invalid payment ID');
    return this.#request('GET', 'payments/' + paymentId);
  }

  getCardInvoice(invoiceId) {
    if (typeof invoiceId !== 'string' || !/^[0-9]{1,19}$/.test(invoiceId)) throw new TypeError('Pass the invoice ID as digits in a string');
    return this.#request('GET', 'card-to-card/invoices/' + invoiceId);
  }

  async #request(method, path, payload) {
    const headers = { 'X-API-KEY': this.#key, Accept: 'application/json' };
    if (method === 'POST' && (!payload || Array.isArray(payload) || typeof payload !== 'object')) throw new TypeError('An invoice payload object is required');
    const body = method === 'POST' ? JSON.stringify(payload) : undefined;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    let response;
    try {
      response = await this.#fetch(base + path, { method, headers, body, redirect: 'error', signal: AbortSignal.timeout(this.#timeout) });
    } catch {
      throw new BitPalError('BitPal did not return a usable response; for an invoice creation, check before retrying');
    }
    if (!response.ok) throw new BitPalError('BitPal returned HTTP ' + response.status, response.status);
    try {
      const result = await response.json();
      if (!result || typeof result !== 'object' || Array.isArray(result)) throw new Error();
      return result;
    } catch {
      throw new BitPalError('Invalid BitPal JSON response', response.status);
    }
  }
}

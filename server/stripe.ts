// Card payments for creation credit through Stripe's hosted payment page. Plain HTTPS calls and the web's own
// crypto, so the same file runs under Node and on Cloudflare Workers. The keys are handed in as functions and
// read at the moment of a call; they are never kept in code or printed.

import type { Pay } from './app.ts';

const API = 'https://api.stripe.com/v1';
/** A notice older than this is not believed, so that a copied one cannot be sent again later. */
const NOTICE_MAX_AGE_S = 300;

const hex = (bytes: ArrayBuffer) => [...new Uint8Array(bytes)].map((b) => b.toString(16).padStart(2, '0')).join('');

/** The signature Stripe puts on a notice: HMAC-SHA256 of "<time>.<body>" with the endpoint's secret. */
export async function noticeSignature(secret: string, time: number, payload: string): Promise<string> {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${time}.${payload}`)));
}

/** Compares two texts without stopping at the first difference. */
function same(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

/**
 * Stripe as the payment service. `key` gives the secret API key; `noticeSecret` gives the signing secret of the
 * notice (webhook) endpoint, and without it notices are not accepted: credit then arrives when the creator comes
 * back from the payment page.
 */
export function stripePay(key: () => string, noticeSecret?: () => string, send: typeof fetch = fetch): Pay {
  const call = async (method: 'GET' | 'POST', path: string, form?: Record<string, string>) => {
    const res = await send(API + path, {
      method,
      headers: { authorization: `Bearer ${key()}`, ...(form ? { 'content-type': 'application/x-www-form-urlencoded' } : {}) },
      body: form ? new URLSearchParams(form).toString() : undefined,
    });
    const data = await res.json().catch(() => null) as Record<string, any> | null;
    return { status: res.status, data };
  };
  return {
    async checkout(o) {
      const { status, data } = await call('POST', '/checkout/sessions', {
        mode: 'payment',
        success_url: `${o.done}?paid={CHECKOUT_SESSION_ID}`,
        cancel_url: o.back,
        client_reference_id: o.ref,
        customer_email: o.email,
        'line_items[0][quantity]': '1',
        'line_items[0][price_data][currency]': 'usd',
        'line_items[0][price_data][unit_amount]': String(o.amountCents),
        'line_items[0][price_data][product_data][name]': o.label,
        'metadata[ref]': o.ref,
      });
      if (status !== 200 || !data?.id || !data.url) throw new Error(`the payment service did not open a payment page (${status}${data?.error?.code ? ' ' + data.error.code : ''})`);
      return { id: String(data.id), url: String(data.url) };
    },
    async session(id) {
      const { status, data } = await call('GET', `/checkout/sessions/${encodeURIComponent(id)}`);
      if (status === 404) return null;
      if (status !== 200 || !data) throw new Error(`the payment service did not answer about a payment (${status})`);
      return { id: String(data.id), paid: data.payment_status === 'paid', amountCents: Number(data.amount_total), currency: String(data.currency) };
    },
    async notice(payload, signature, now) {
      if (!noticeSecret) return null;
      const parts = new Map(signature.split(',').map((p) => p.trim().split('=') as [string, string]));
      const time = Number(parts.get('t'));
      if (!Number.isFinite(time) || Math.abs(now.getTime() / 1000 - time) > NOTICE_MAX_AGE_S) return null;
      const signed = signature.split(',').map((p) => p.trim()).filter((p) => p.startsWith('v1=')).map((p) => p.slice(3));
      const want = await noticeSignature(noticeSecret(), time, payload);
      if (!signed.some((s) => same(s, want))) return null;
      let event: Record<string, any>;
      try { event = JSON.parse(payload); } catch { return null; }
      if (event.type !== 'checkout.session.completed' && event.type !== 'checkout.session.async_payment_succeeded') return null;
      const id = event.data?.object?.id;
      return typeof id === 'string' ? { session: id } : null;
    },
  };
}

/**
 * A stand-in payment service for rehearsals and tests: nothing is charged. Its "payment page" is the way back to
 * the site, as if the creator had paid at once; `refuse` makes the next payments stay unpaid.
 */
export function fakePay(): Pay & { refuse: boolean } {
  const made = new Map<string, number>();
  const pay = {
    refuse: false,
    async checkout(o: Parameters<Pay['checkout']>[0]) {
      const id = `cs_fake_${made.size + 1}_${Math.random().toString(36).slice(2, 10)}`;
      made.set(id, o.amountCents);
      return { id, url: `${o.done}?paid=${id}` };
    },
    async session(id: string) {
      const cents = made.get(id);
      return cents === undefined ? null : { id, paid: !pay.refuse, amountCents: cents, currency: 'usd' };
    },
    async notice(payload: string, signature: string) {
      return signature === 'fake' && made.has(payload) ? { session: payload } : null;
    },
  };
  return pay;
}

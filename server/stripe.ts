// Card payments through Stripe's hosted payment page: creation credit bought once, and the monthly subscription. Plain HTTPS calls and the web's own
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
  /** Ids of the monthly prices kept in the payment service, by product name and amount. */
  const prices = new Map<string, string>();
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
    async subscribe(o) {
      // The subscription is of the one product kept in the payment service under this name, at exactly the amount
      // the site shows: a price made for each page would leave a new product there with every subscriber. Looked up once.
      const which = `${o.label}:${o.amountCents}`;
      if (!prices.has(which)) {
        const found = await call('GET', '/prices?active=true&type=recurring&currency=usd&limit=100&expand[]=data.product');
        const price = found.status === 200 && Array.isArray(found.data?.data)
          ? found.data.data.find((p: any) => p.unit_amount === o.amountCents && p.recurring?.interval === 'month' && (p.recurring?.interval_count ?? 1) === 1 && p.product?.active && p.product?.name === o.label)
          : null;
        if (!price?.id) throw new Error(`the payment service has no monthly price of ${o.amountCents} cents for the product ${o.label} (${found.status})`);
        prices.set(which, String(price.id));
      }
      const { status, data } = await call('POST', '/checkout/sessions', {
        mode: 'subscription',
        success_url: `${o.done}${o.done.includes('?') ? '&' : '?'}plus={CHECKOUT_SESSION_ID}`,
        cancel_url: o.back,
        client_reference_id: o.ref,
        customer_email: o.email,
        'line_items[0][quantity]': '1',
        'line_items[0][price]': prices.get(which)!,
        'metadata[ref]': o.ref,
        // The subscription itself carries whose it is: every later notice is about the subscription, not this page.
        'subscription_data[metadata][ref]': o.ref,
      });
      if (status !== 200 || !data?.id || !data.url) throw new Error(`the payment service did not open a subscription page (${status}${data?.error?.code ? ' ' + data.error.code : ''})`);
      return { id: String(data.id), url: String(data.url) };
    },
    async subscribed(id) {
      const { status, data } = await call('GET', `/checkout/sessions/${encodeURIComponent(id)}`);
      if (status === 404) return null;
      if (status !== 200 || !data) throw new Error(`the payment service did not answer about a subscription page (${status})`);
      if (data.mode !== 'subscription' || typeof data.subscription !== 'string') return null;
      return { ref: String(data.client_reference_id ?? ''), subscription: data.subscription };
    },
    async subscription(id) {
      const { status, data } = await call('GET', `/subscriptions/${encodeURIComponent(id)}`);
      if (status === 404) return null;
      if (status !== 200 || !data) throw new Error(`the payment service did not answer about a subscription (${status})`);
      // Newer versions of the service tell the paid-until time per item, older ones on the subscription itself.
      const until = Number(data.current_period_end ?? data.items?.data?.[0]?.current_period_end ?? 0);
      return { id: String(data.id), ref: String(data.metadata?.ref ?? ''), customer: String(data.customer ?? ''), status: String(data.status), until, ending: !!data.cancel_at_period_end };
    },
    async ending(id, on) {
      const { status, data } = await call('POST', `/subscriptions/${encodeURIComponent(id)}`, { cancel_at_period_end: on ? 'true' : 'false' });
      if (status !== 200) throw new Error(`the payment service did not change a subscription (${status}${data?.error?.code ? ' ' + data.error.code : ''})`);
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
      const about = event.data?.object ?? {};
      const type = String(event.type);
      if (type === 'checkout.session.completed' || type === 'checkout.session.async_payment_succeeded') {
        if (about.mode === 'subscription') return typeof about.subscription === 'string' ? { subscription: about.subscription } : {};
        return typeof about.id === 'string' ? { session: about.id } : null;
      }
      if (type.startsWith('customer.subscription.')) return typeof about.id === 'string' ? { subscription: about.id } : {};
      if (type === 'invoice.paid' || type === 'invoice.payment_failed') {
        const sub = about.subscription ?? about.parent?.subscription_details?.subscription;
        return typeof sub === 'string' ? { subscription: sub } : {};
      }
      // A real notice about something we do not act on: taken, so that the service does not send it again.
      return {};
    },
  };
}

/**
 * A stand-in payment service for rehearsals and tests: nothing is charged. Its "payment page" is the way back to
 * the site, as if the creator had paid at once; `refuse` makes the next payments stay unpaid.
 */
export function fakePay(): Pay & { refuse: boolean; subs: Map<string, { ref: string; status: string; until: number; ending: boolean }> } {
  const made = new Map<string, number>();
  // Subscription pages by their id, and the subscriptions they turned into.
  const pages = new Map<string, { ref: string; subscription: string }>();
  const subs = new Map<string, { ref: string; status: string; until: number; ending: boolean }>();
  const pay = {
    refuse: false,
    subs,
    async subscribe(o: Parameters<NonNullable<Pay['subscribe']>>[0]) {
      const n = pages.size + 1, id = `cs_fake_sub_${n}`, subscription = `sub_fake_${n}`;
      pages.set(id, { ref: o.ref, subscription });
      if (!pay.refuse) subs.set(subscription, { ref: o.ref, status: 'active', until: Math.floor(Date.now() / 1000) + 30 * 86400, ending: false });
      return { id, url: `${o.done}${o.done.includes('?') ? '&' : '?'}plus=${id}` };
    },
    async subscribed(id: string) { const p = pages.get(id); return p && subs.has(p.subscription) ? p : null; },
    async subscription(id: string) { const s = subs.get(id); return s ? { id, customer: 'cus_fake', ...s } : null; },
    async ending(id: string, on: boolean) { const s = subs.get(id); if (!s) throw new Error('unknown subscription'); s.ending = on; },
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
      if (signature !== 'fake') return null;
      if (subs.has(payload)) return { subscription: payload };
      return made.has(payload) ? { session: payload } : null;
    },
  };
  return pay;
}

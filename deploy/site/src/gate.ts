// Password gate in front of the whole site until it is opened to the public.

export interface GateEnv {
  GATE: string;
  GATE_USER?: string;
  GATE_PASS?: string;
}

async function same(a: string, b: string): Promise<boolean> {
  const digest = (s: string) => crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return crypto.subtle.timingSafeEqual(await digest(a), await digest(b));
}

/** Null when the visitor may pass, otherwise the answer to send. */
export async function gate(req: Request, env: GateEnv): Promise<Response | null> {
  if (env.GATE === 'off') return null;
  // Missing secrets must never open the site by accident.
  if (!env.GATE_USER || !env.GATE_PASS) return new Response('The site is not open yet.', { status: 503 });
  const [scheme, value] = (req.headers.get('authorization') ?? '').split(' ');
  if (scheme === 'Basic' && value) {
    let given = '';
    try { given = new TextDecoder().decode(Uint8Array.from(atob(value), (c) => c.charCodeAt(0))); } catch { /* not base64: refused below */ }
    if (await same(given, `${env.GATE_USER}:${env.GATE_PASS}`)) return null;
  }
  return new Response('Password required.', {
    status: 401,
    headers: { 'www-authenticate': 'Basic realm="SpareNets Game", charset="UTF-8"', 'cache-control': 'no-store' },
  });
}

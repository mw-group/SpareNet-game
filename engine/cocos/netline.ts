// The lines between a game and the relay for playing together (engine/cocos/net.ts uses them).
// A carrier moves bytes and knows nothing about rooms on screen. There are two: plain HTTP (one long
// answer down, short posts up), which every relay speaks, and a WebSocket that carries both ways and
// costs the relay far fewer requests. The WebSocket one falls back to plain HTTP by itself where the
// relay does not offer a socket (the development relay) or the network does not let one through.
//
// This file must not import the engine: it is also run on its own by a test.

import type { NetError } from '../api/net';

/** What the relay tells: one JSON object per event. Ordered ones carry `n`. */
export type Wire = Record<string, unknown> & { k: string; n?: number };
export type WirePeer = { id: string; seat: number; name: string; ready: boolean; host: boolean; here: boolean };
export type WireRound = { seed: number; at: number; data: unknown; players: WirePeer[] };
export type Snapshot = { code: string; max: number; me: string; token: string; peers: WirePeer[]; phase: 'lobby' | 'playing'; round: WireRound | null; n: number; now: number; taken?: number; replay?: Wire[] };
export type Item = Record<string, unknown> & { k: string; c?: number };
export type LineState = 'down' | 'back' | 'lost';
type Ears = { event(e: Wire): void; line(state: LineState): void };

export interface Carrier {
  create(game: string, name: string, max: number): Promise<Snapshot>;
  join(game: string, code: string, name: string, token: string | null): Promise<Snapshot>;
  /** Opens the down line. `after` is the last ordered event already known. */
  listen(code: string, token: string, after: number, on: Ears): void;
  /** Posts items upward. Resolves to the relay's clock, rejects when it did not get through. */
  post(code: string, token: string, items: Item[]): Promise<number>;
  close(): void;
}

export function fail(reason: NetError['reason']): NetError {
  const e = new Error('net: ' + reason) as NetError;
  e.reason = reason;
  return e;
}

export function httpCarrier(base: string): Carrier {
  let source: EventSource | null = null;
  const ask = async (path: string, value: unknown) => {
    let r: Response;
    try { r = await fetch(base + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(value) }); }
    catch { throw fail('offline'); }
    const v = await r.json().catch(() => ({}));
    if (!r.ok) throw fail((v as { reason?: NetError['reason'] }).reason ?? 'offline');
    return v;
  };
  return {
    create: (game, name, max) => ask('/create', { game, name, max }) as Promise<Snapshot>,
    join: (game, code, name, token) => ask('/join', { game, code, name, token }) as Promise<Snapshot>,
    listen(code, token, after, on) {
      source?.close();
      const s = new EventSource(`${base}/stream?code=${encodeURIComponent(code)}&token=${encodeURIComponent(token)}&after=${after}`);
      source = s;
      let wasDown = false;
      s.onopen = () => { if (wasDown) { wasDown = false; on.line('back'); } };
      s.onmessage = (m) => { try { on.event(JSON.parse(m.data) as Wire); } catch { /* not ours */ } };
      s.onerror = () => {
        if (source !== s) return;
        // CLOSED means the relay refused for good (the seat is gone); otherwise the browser keeps trying by itself.
        if (s.readyState === EventSource.CLOSED) on.line('lost');
        else if (!wasDown) { wasDown = true; on.line('down'); }
      };
    },
    post: async (code, token, items) => {
      const v = await ask(`/send?code=${encodeURIComponent(code)}&token=${encodeURIComponent(token)}`, { m: items }) as { now: number };
      return v.now;
    },
    close() { source?.close(); source = null; },
  };
}

/** Close code by which the relay says: the seat is gone, do not try again. */
const SEAT_GONE = 4410;
/** A socket that is not open after this long is given up. */
const OPEN_WITHIN = 4000;
/** A post that is not answered after this long did not get through. */
const ANSWER_WITHIN = 5000;
/** Waits between two tries to get a broken socket back, the last one repeated. */
const AGAIN_AFTER = [300, 1000, 2000, 4000];

/**
 * Both ways over one WebSocket at `<base>/socket`: down one event per frame, up `{"i":number,"m":[items]}`,
 * answered by `{"k":"ack","i":number,"now":ms}`. Rooms are still made and joined by plain HTTP.
 * `plain` is the carrier that takes over for good when the very first socket never opens.
 */
export function socketCarrier(base: string, plain: Carrier = httpCarrier(base), Socket: typeof WebSocket = WebSocket): Carrier {
  let ws: WebSocket | null = null, open = false, usePlain = false, run = 0, sent = 0;
  let again: ReturnType<typeof setTimeout> | undefined, giveUp: ReturnType<typeof setTimeout> | undefined;
  const waiting = new Map<number, { done(now: number): void; failed(): void; timer: ReturnType<typeof setTimeout> }>();
  const dropWaiting = () => { for (const w of waiting.values()) { clearTimeout(w.timer); w.failed(); } waiting.clear(); };
  const hangUp = () => {
    clearTimeout(again); clearTimeout(giveUp);
    const old = ws;
    ws = null; open = false;
    if (old) { old.onopen = old.onmessage = old.onclose = old.onerror = null; try { old.close(); } catch { /* already closed */ } }
    dropWaiting();
  };

  return {
    create: plain.create,
    join: plain.join,
    listen(code, token, after, on) {
      hangUp();
      usePlain = false;
      const mine = ++run;
      let last = after, everOpen = false, down = false, tries = 0;
      const toPlain = () => { hangUp(); usePlain = true; plain.listen(code, token, last, on); };
      const connect = () => {
        if (mine !== run) return;
        let s: WebSocket;
        try { s = new Socket(`${base.replace(/^http/, 'ws')}/socket?code=${encodeURIComponent(code)}&token=${encodeURIComponent(token)}&after=${last}`); }
        catch { if (everOpen) retry(); else toPlain(); return; }
        ws = s;
        clearTimeout(giveUp);
        giveUp = setTimeout(() => { if (ws === s && !open) { if (everOpen) { try { s.close(); } catch { /* gone */ } } else toPlain(); } }, OPEN_WITHIN);
        s.onopen = () => {
          if (ws !== s) return;
          clearTimeout(giveUp);
          open = true; everOpen = true; tries = 0;
          if (down) { down = false; on.line('back'); }
        };
        s.onmessage = (m) => {
          if (ws !== s) return;
          let e: Wire;
          try { e = JSON.parse(String(m.data)) as Wire; } catch { return; }
          if (e.k === 'ack') {
            const w = waiting.get(Number(e.i));
            if (w) { waiting.delete(Number(e.i)); clearTimeout(w.timer); w.done(Number(e.now) || Date.now()); }
            return;
          }
          if (typeof e.n === 'number' && e.n > last) last = e.n;
          on.event(e);
        };
        s.onclose = (c) => {
          if (ws !== s) return;
          clearTimeout(giveUp);
          ws = null; open = false;
          dropWaiting();
          if (c.code === SEAT_GONE) { on.line('lost'); return; }
          // A relay without sockets, or a network that lets none through: the plain way from here on.
          if (!everOpen) { toPlain(); return; }
          retry();
        };
        // An error is always followed by a close, which decides what happens.
        s.onerror = () => { /* see onclose */ };
      };
      const retry = () => {
        if (mine !== run) return;
        if (!down) { down = true; on.line('down'); }
        again = setTimeout(connect, AGAIN_AFTER[Math.min(tries++, AGAIN_AFTER.length - 1)]);
      };
      connect();
    },
    post(code, token, items) {
      if (usePlain) return plain.post(code, token, items);
      const s = ws;
      if (!s || !open) return Promise.reject(fail('offline'));
      const i = ++sent;
      return new Promise<number>((done, no) => {
        const failed = () => no(fail('offline'));
        waiting.set(i, { done, failed, timer: setTimeout(() => { waiting.delete(i); failed(); }, ANSWER_WITHIN) });
        try { s.send(JSON.stringify({ i, m: items })); } catch { waiting.delete(i); failed(); }
      });
    },
    close() { run++; hangUp(); plain.close(); usePlain = false; },
  };
}

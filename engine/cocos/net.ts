// Playing together over the network: the engine side of engine/api/net.ts.
//
// The module is split in two. `Carrier` moves bytes and knows nothing about rooms on screen;
// today there is one, speaking plain HTTP to the relay (server/relay.ts). Everything else here
// (peers, rounds, clock, handlers) is carrier-independent, so another carrier can replace it.

import type { Off } from '../api/core';
import type { Net, NetError, Peer, Room, Round } from '../api/net';
import { GAME_ID } from './gameid';
import { registerModule } from './runtime';

// ───── carrier ─────

/** What the relay tells: one JSON object per event. Ordered ones carry `n`. */
type Wire = Record<string, unknown> & { k: string; n?: number };
type Snapshot = { code: string; max: number; me: string; token: string; peers: WirePeer[]; phase: 'lobby' | 'playing'; round: WireRound | null; n: number; now: number; taken?: number; replay?: Wire[] };
type WirePeer = { id: string; seat: number; name: string; ready: boolean; host: boolean; here: boolean };
type WireRound = { seed: number; at: number; data: unknown; players: WirePeer[] };
type Item = Record<string, unknown> & { k: string; c?: number };

interface Carrier {
  create(game: string, name: string, max: number): Promise<Snapshot>;
  join(game: string, code: string, name: string, token: string | null): Promise<Snapshot>;
  /** Opens the down line. `after` is the last ordered event already known. */
  listen(code: string, token: string, after: number, on: { event(e: Wire): void; line(state: 'down' | 'back' | 'lost'): void }): void;
  /** Posts items upward. Resolves to the relay's clock, rejects when it did not get through. */
  post(code: string, token: string, items: Item[]): Promise<number>;
  close(): void;
}

function fail(reason: NetError['reason']): NetError {
  const e = new Error('net: ' + reason) as NetError;
  e.reason = reason;
  return e;
}

function httpCarrier(base: string): Carrier {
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

// ───── room ─────

/** Milliseconds between two posts upward: 20 a second. */
const POST_EVERY = 50;

type Line = { delay: number; jitter: number; loss: number };
class PeerImpl implements Peer {
  seat = 0; name = ''; ready = false; host = false; here = true;
  constructor(readonly id: string, readonly me: boolean) {}
  take(w: WirePeer) { this.seat = w.seat; this.name = w.name; this.ready = w.ready; this.host = w.host; this.here = w.here; }
}

class Core {
  carrier: Carrier = httpCarrier(location.origin + '/net');
  room: RoomImpl | null = null;
  /** A room that just ended still has its last events to hand out. */
  ending: RoomImpl | null = null;
  line: Line | null = null;
  readonly invited: string | null;
  private from: string;

  constructor() {
    const q = new URLSearchParams(location.search);
    const code = (q.get('room') ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    this.invited = code || null;
    this.from = q.get('from') || location.origin + location.pathname;
    const lag = Number(q.get('lag')), jitter = Number(q.get('jitter')), loss = Number(q.get('loss'));
    if (lag > 0 || jitter > 0 || loss > 0) this.line = { delay: lag || 0, jitter: jitter || 0, loss: loss || 0 };
  }

  link(code: string) { return this.from + (this.from.includes('?') ? '&' : '?') + 'room=' + code; }

  private remembered(code: string): string | null {
    try { const v = JSON.parse(sessionStorage.getItem('mw.net.' + GAME_ID) ?? 'null') as { code?: string; token?: string } | null; return v && v.code === code ? v.token ?? null : null; } catch { return null; }
  }
  private remember(s: Snapshot | null) {
    try { if (s) sessionStorage.setItem('mw.net.' + GAME_ID, JSON.stringify({ code: s.code, token: s.token })); else sessionStorage.removeItem('mw.net.' + GAME_ID); } catch { /* private mode */ }
  }

  async open(code: string | null, name: string, max: number): Promise<Room> {
    this.room?.leave();
    const snap = code === null ? await this.carrier.create(GAME_ID, name, max) : await this.carrier.join(GAME_ID, code, name, this.remembered(code));
    this.remember(snap);
    this.ending = null;
    this.room = new RoomImpl(this, snap);
    return this.room;
  }

  /** After leaving on purpose the seat must not come back by itself. */
  forget() { this.remember(null); }

  closed(room: RoomImpl) {
    if (this.room !== room) return;
    this.room = null;
    this.ending = room;
    this.carrier.close();
    tellSite(null);
  }

  /** Handlers belong to the scene that set them. */
  sceneEnded() { this.room?.dropHandlers(); }
}

/** The page around the game shows the invite button; it has to know the room. */
function tellSite(room: RoomImpl | null) {
  try {
    if (window.parent !== window) window.parent.postMessage({ mw: 'net_room', data: room ? { code: room.code, count: room.peers.length, max: room.max, phase: room.phase } : null }, '*');
  } catch { /* not embedded */ }
}

type Handlers = {
  msg: Map<string, Set<(data: unknown, from: Peer) => void>>;
  share: Set<(state: unknown, from: Peer, at: number) => void>;
  start: Set<(round: Round) => void>;
  finish: Set<(data: unknown) => void>;
  peers: Set<() => void>;
  gone: Set<(peer: Peer, why: 'left' | 'timeout') => void>;
  host: Set<(host: Peer) => void>;
  line: Set<(state: 'down' | 'back' | 'lost') => void>;
};
const noHandlers = (): Handlers => ({ msg: new Map(), share: new Set(), start: new Set(), finish: new Set(), peers: new Set(), gone: new Set(), host: new Set(), line: new Set() });

class RoomImpl implements Room {
  readonly code: string;
  readonly link: string;
  readonly max: number;
  peers: PeerImpl[] = [];
  me!: PeerImpl;
  phase: 'lobby' | 'playing';
  round: Round | null = null;
  ping = 0;

  private token: string;
  private known = new Map<string, PeerImpl>();
  private h = noHandlers();
  /** Events waiting for the next frame, each with the time from which it may be handed out. */
  private inbox: { e: Wire; due: number }[] = [];
  private lastDue = 0;
  private lastN: number;
  private outbox: Item[] = [];
  private shared: { d: unknown; at: number } | null = null;
  private count = 0;
  private posting = false;
  private lastPost = 0;
  /** Relay clock minus this machine's clock, from the quickest answer so far. */
  private offset: number;
  private bestTrip = Infinity;
  private over = false;

  constructor(private core: Core, snap: Snapshot) {
    this.code = snap.code;
    this.link = core.link(snap.code);
    this.max = snap.max;
    this.token = snap.token;
    this.phase = snap.phase;
    this.offset = snap.now - Date.now();
    this.lastN = snap.n;
    // After a reload the relay still knows how far this player's items were numbered; starting below that, they would be taken for repeats and dropped.
    this.count = snap.taken ?? 0;
    this.takePeers(snap.peers, snap.me);
    this.round = snap.round && this.roundOf(snap.round);
    for (const e of snap.replay ?? []) this.inbox.push({ e, due: 0 });
    core.carrier.listen(snap.code, snap.token, snap.n, {
      event: (e) => this.arrive(e),
      line: (state) => { if (state === 'lost') this.end(); this.inbox.push({ e: { k: 'line', state }, due: 0 }); },
    });
    tellSite(this);
  }

  /** The last host that was known, for the moment in which the list names none (the host just went). */
  private led: Peer | null = null;
  get host(): Peer {
    const p = this.peers.find((q) => q.host);
    if (p) this.led = p;
    return p ?? this.led ?? this.me;
  }
  now() { return Date.now() + this.offset; }

  private takePeers(list: WirePeer[], me?: string) {
    const next: PeerImpl[] = [];
    for (const w of list) {
      let p = this.known.get(w.id);
      if (!p) { p = new PeerImpl(w.id, w.id === (me ?? this.me?.id)); this.known.set(w.id, p); }
      p.take(w);
      next.push(p);
    }
    this.peers = next.sort((a, b) => a.seat - b.seat);
    if (me) this.me = this.known.get(me)!;
  }
  private roundOf(w: WireRound): Round {
    return { seed: w.seed, at: w.at, data: w.data, players: w.players.map((x) => { const p = new PeerImpl(x.id, x.id === this.me.id); p.take(x); return p; }) };
  }

  // ── in ──

  private arrive(e: Wire) {
    const line = this.core.line;
    if (typeof e.n === 'number') { if (e.n <= this.lastN) return; this.lastN = e.n; }
    else if (line && e.k === 'share' && Math.random() < line.loss) return;
    let due = 0;
    if (line) {
      due = performance.now() + line.delay + Math.random() * line.jitter;
      // Ordered events stay in order however the delay falls.
      if (typeof e.n === 'number') { due = Math.max(due, this.lastDue); this.lastDue = due; }
    }
    this.inbox.push({ e, due });
  }

  /** Hands out what has arrived. Runs once a frame, so handlers run inside the game's own loop. */
  pump() {
    const now = performance.now();
    let i = 0;
    while (i < this.inbox.length) {
      const { e, due } = this.inbox[i];
      if (due > now) { if (typeof e.n === 'number') break; i++; continue; }
      this.inbox.splice(i, 1);
      // After a start or a finish the game changes its scene; what follows belongs to the next scene.
      if (this.handle(e)) break;
    }
    this.flush(now);
  }

  private handle(e: Wire): boolean {
    const from = typeof e.from === 'string' ? this.known.get(e.from) : undefined;
    if (e.k === 'msg') { if (from) for (const fn of [...(this.h.msg.get(e.t as string) ?? [])]) fn(e.d, from); return false; }
    if (e.k === 'share') { if (from) for (const fn of [...this.h.share]) fn(e.d, from, Number(e.at) || 0); return false; }
    if (e.k === 'line') { for (const fn of [...this.h.line]) fn(e.state as 'down' | 'back' | 'lost'); return false; }
    if (e.k === 'closed') { this.end(); for (const fn of [...this.h.line]) fn('lost'); return false; }
    const goner = e.k === 'gone' ? this.known.get(e.id as string) : undefined;
    const hostBefore = this.host;
    if (Array.isArray(e.peers)) this.takePeers(e.peers as WirePeer[]);
    tellSite(this);
    if (e.k === 'start') {
      this.phase = 'playing';
      this.round = this.roundOf(e.round as WireRound);
      for (const fn of [...this.h.start]) fn(this.round);
      return true;
    }
    if (e.k === 'finish') {
      this.phase = 'lobby'; this.round = null;
      for (const fn of [...this.h.finish]) fn(e.d);
      for (const fn of [...this.h.peers]) fn();
      return true;
    }
    if (goner) { goner.here = false; for (const fn of [...this.h.gone]) fn(goner, e.why as 'left' | 'timeout'); }
    for (const fn of [...this.h.peers]) fn();
    if (this.host !== hostBefore) for (const fn of [...this.h.host]) fn(this.host);
    return false;
  }

  // ── out ──

  private queue(item: Item) { if (!this.over) this.outbox.push({ ...item, c: ++this.count }); }
  ready(on: boolean) { this.queue({ k: 'ready', on }); }
  start(data?: unknown) { if (this.me.host && this.phase === 'lobby') this.queue({ k: 'start', d: data }); }
  finish(data?: unknown) { if (this.me.host && this.phase === 'playing') this.queue({ k: 'finish', d: data }); }
  send(type: string, data?: unknown, to?: Peer) { this.queue({ k: 'msg', t: type, d: data, to: to?.id }); }
  share(state: unknown) { if (!this.over) this.shared = { d: state, at: this.now() }; }

  private flush(now: number) {
    if (this.over || now - this.lastPost < POST_EVERY) return;
    const line = this.core.line;
    const later = (go: () => void) => { if (line) setTimeout(go, line.delay + Math.random() * line.jitter); else go(); };
    // The newest state goes at once and on its own: it must never wait behind a slow post, and a lost one is not sent again.
    const share = this.shared;
    this.shared = null;
    if (share) {
      this.lastPost = now;
      if (!(line && Math.random() < line.loss)) later(() => { void this.core.carrier.post(this.code, this.token, [{ k: 'share', d: share.d, at: share.at }]).catch(() => { /* overtaken anyway */ }); });
    }
    // Moves go one post after the other, so that they cannot overtake each other.
    if (this.posting || !this.outbox.length) return;
    const items = this.outbox.slice();
    this.posting = true;
    this.lastPost = now;
    later(() => {
      const began = performance.now();
      this.core.carrier.post(this.code, this.token, items).then((relayNow) => {
        // What was posted is taken; moves queued meanwhile wait for the next post.
        this.outbox.splice(0, items.length);
        const trip = performance.now() - began;
        this.ping = Math.round(trip);
        if (trip < this.bestTrip) { this.bestTrip = trip; this.offset = relayNow + trip / 2 - Date.now(); }
      }).catch((err: NetError) => {
        // Not through: the moves stay queued and go again; the relay ignores what it already took.
        if (err.reason === 'no-room') { this.end(); this.inbox.push({ e: { k: 'line', state: 'lost' }, due: 0 }); }
        else this.lastPost = performance.now() + 500;
      }).finally(() => { this.posting = false; });
    });
  }

  leave() {
    if (this.over) return;
    void this.core.carrier.post(this.code, this.token, [{ k: 'leave', c: ++this.count }]).catch(() => { /* the relay notices by itself */ });
    this.core.forget();
    this.end();
  }
  private end() {
    if (this.over) return;
    this.over = true;
    this.core.closed(this);
  }

  // ── handlers ──

  private add<T>(set: Set<T>, fn: T): Off { set.add(fn); return () => { set.delete(fn); }; }
  on(type: string, fn: (data: unknown, from: Peer) => void): Off {
    let set = this.h.msg.get(type);
    if (!set) { set = new Set(); this.h.msg.set(type, set); }
    return this.add(set, fn);
  }
  onShare(fn: (state: unknown, from: Peer, at: number) => void) { return this.add(this.h.share, fn); }
  onStart(fn: (round: Round) => void) { return this.add(this.h.start, fn); }
  onFinish(fn: (data: unknown) => void) { return this.add(this.h.finish, fn); }
  onPeers(fn: () => void) { return this.add(this.h.peers, fn); }
  onGone(fn: (peer: Peer, why: 'left' | 'timeout') => void) { return this.add(this.h.gone, fn); }
  onHost(fn: (host: Peer) => void) { return this.add(this.h.host, fn); }
  onLine(fn: (state: 'down' | 'back' | 'lost') => void) { return this.add(this.h.line, fn); }
  dropHandlers() { this.h = noHandlers(); }
}

// ───── module ─────

let core: Core | null = null;

registerModule('net', () => {
  const c = core ?? (core = new Core());
  const api: Net = {
    get invited() { return c.invited; },
    get room() { return c.room; },
    create: (opts) => c.open(null, opts?.name ?? '', opts?.max ?? 4),
    join: (code, opts) => c.open(code.toUpperCase().trim(), opts?.name ?? '', 4),
    worsen: (line) => { c.line = line ? { delay: line.delay ?? 0, jitter: line.jitter ?? 0, loss: line.loss ?? 0 } : null; },
  };
  return { api, frame: () => (c.room ?? c.ending)?.pump(), end: () => c.sceneEnded() };
});

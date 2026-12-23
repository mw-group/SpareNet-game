// Rooms for playing together: two to eight players, kept in memory only. This file knows the rules
// of a room and its protocol, and nothing about where it runs. Two places use it:
// - server/relay.ts, inside the development server (all rooms in one program);
// - deploy/play/src/net.ts, online (every room in a Durable Object of its own).
// The engine side is engine/cocos/net.ts; what games see is engine/api/net.ts.

/** Seconds a player whose line is down keeps the seat. */
const SEAT_KEPT = 30;
/** Seconds after which a host whose line is down hands the room to the next player. */
const HOST_KEPT = 8;
/** The most players one room can hold. */
const MAX_PEERS = 8;
/** Seconds between the start signal and the beginning of play. */
const COUNTDOWN = 3;
/** Events kept for players who were away for a moment. A running round keeps all of its moves. */
const LOG_KEPT = 500;
const ROUND_LOG_MAX = 20000;
/** Seconds between two signs of life on an event stream. Online, a page that went away is noticed only when something is sent to it. */
const BEAT = 2;
/** The largest request body, in characters. */
const BODY_MAX = 200_000;
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';

/** The way down to one player: an event stream or a WebSocket. */
export interface Line { event(e: unknown, id?: number): void; end(): void }

interface Peer {
  id: string; token: string; seat: number; name: string; ready: boolean;
  /** The open down line, if any. */
  down: Line | null;
  /** Highest number of a post item already taken from this player, so that a repeated post changes nothing. */
  taken: number;
  seatTimer: ReturnType<typeof setTimeout> | null;
  hostTimer: ReturnType<typeof setTimeout> | null;
}
interface PublicPeer { id: string; seat: number; name: string; ready: boolean; host: boolean; here: boolean }
interface Round { seed: number; at: number; data: unknown; players: PublicPeer[]; from: number }
interface Entry { n: number; to?: string; [key: string]: unknown }
type Fields = Record<string, unknown>;

export function newCode(): string {
  let c = '';
  for (let i = 0; i < 5; i++) c += LETTERS[Math.floor(Math.random() * LETTERS.length)];
  return c;
}

export const answer = (status: number, value: unknown) =>
  new Response(JSON.stringify(value), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
export const NO_ROOM = 'no-room';

/** The fields of a request body. Anything that is not a JSON object, or is too long, counts as empty. */
export function fields(text: string): Fields {
  if (text.length > BODY_MAX) return {};
  try { const v: unknown = JSON.parse(text || '{}'); return v && typeof v === 'object' ? v as Fields : {}; } catch { return {}; }
}

const cleanName = (v: unknown) => (typeof v === 'string' ? v.replace(/[\u0000-\u001f]/g, '').trim().slice(0, 16) : '');

export class Room {
  private host = '';
  private peers: Peer[] = [];
  private phase: 'lobby' | 'playing' = 'lobby';
  private round: Round | null = null;
  private n = 0;
  private log: Entry[] = [];
  readonly game: string;
  readonly code: string;
  private readonly max: number;
  private readonly empty: () => void;

  /** `empty` is called when the last player has gone; the room is over then. */
  constructor(code: string, asked: Fields, empty: () => void) {
    this.code = code;
    this.empty = empty;
    this.game = String(asked.game ?? '');
    this.max = Math.max(2, Math.min(MAX_PEERS, Math.floor(Number(asked.max)) || 4));
  }

  /** The first player, who becomes the host. */
  open(asked: Fields): Response {
    const p = this.enter(cleanName(asked.name));
    this.host = p.id;
    return answer(200, this.snapshot(p));
  }

  join(asked: Fields): Response {
    if (this.game !== String(asked.game ?? '')) return answer(404, { reason: NO_ROOM });
    const old = this.peers.find((p) => p.token === asked.token);
    if (old) {
      // The same player again after a reload: the seat is theirs, and they get the round's moves once more.
      const from = this.round ? this.round.from : this.n;
      const replay = this.log.filter((e) => e.n > from && e.k === 'msg' && (!e.to || e.to === old.id));
      return answer(200, { ...this.snapshot(old), replay });
    }
    if (this.phase === 'playing') return answer(409, { reason: 'playing' });
    if (this.freeSeat() < 0) return answer(409, { reason: 'full' });
    const p = this.enter(cleanName(asked.name));
    this.tellPeers();
    return answer(200, this.snapshot(p));
  }

  /** Connects a player's down line. Returns what to call when that line is gone, or null when the seat is not known. */
  listen(token: string | null, after: number, line: Line): (() => void) | null {
    const peer = this.peers.find((p) => p.token === token);
    if (!peer) return null;
    const before = peer.down;
    this.stopTimers(peer);
    peer.down = line;
    before?.end();
    for (const e of this.log) if (e.n > after && (!e.to || e.to === peer.id)) line.event(e, e.n);
    this.tellPeers();
    return () => { if (peer.down === line) this.lineDown(peer); };
  }

  /** Takes what a player posted. False when the seat is not known. */
  take(token: string | null, posted: unknown): boolean {
    const peer = this.peers.find((p) => p.token === token);
    if (!peer) return false;
    for (const it of Array.isArray(posted) ? posted as Fields[] : []) {
      if (!it || typeof it !== 'object') continue;
      if (it.k === 'share') {
        for (const p of this.peers) if (p !== peer) p.down?.event({ k: 'share', from: peer.id, d: it.d, at: it.at });
        continue;
      }
      const c = Number(it.c) || 0;
      if (c <= peer.taken) continue;
      peer.taken = c;
      if (it.k === 'msg' && typeof it.t === 'string') this.put({ k: 'msg', from: peer.id, t: it.t, d: it.d }, typeof it.to === 'string' ? it.to : undefined);
      else if (it.k === 'ready') { peer.ready = !!it.on; this.tellPeers(); }
      else if (it.k === 'start' && peer.id === this.host && this.phase === 'lobby') {
        this.phase = 'playing';
        const round = { seed: Math.floor(Math.random() * 0x7fffffff), at: Date.now() + COUNTDOWN * 1000, data: it.d, players: this.shown() };
        this.round = { ...round, from: this.n + 1 };
        this.put({ k: 'start', round });
      } else if (it.k === 'finish' && peer.id === this.host && this.phase === 'playing') {
        this.phase = 'lobby'; this.round = null;
        for (const p of this.peers) p.ready = false;
        this.put({ k: 'finish', d: it.d, peers: this.shown(), host: this.host });
      } else if (it.k === 'leave') { this.remove(peer, 'left'); break; }
    }
    return true;
  }

  // ── inside ──

  private freeSeat() { for (let i = 0; i < this.max; i++) if (!this.peers.some((p) => p.seat === i)) return i; return -1; }
  private enter(name: string): Peer {
    const seat = this.freeSeat();
    const p: Peer = { id: crypto.randomUUID().slice(0, 8), token: crypto.randomUUID(), seat, name: name || `Player ${seat + 1}`, ready: false, down: null, taken: 0, seatTimer: null, hostTimer: null };
    this.peers.push(p);
    // A seat nobody ever connects to must not stay taken for ever.
    p.seatTimer = setTimeout(() => this.remove(p, 'timeout'), SEAT_KEPT * 1000);
    return p;
  }
  private bySeat() { return this.peers.slice().sort((a, b) => a.seat - b.seat); }
  private shown(): PublicPeer[] {
    return this.bySeat().map((p) => ({ id: p.id, seat: p.seat, name: p.name, ready: p.ready, host: p.id === this.host, here: !!p.down }));
  }
  private snapshot(me: Peer) {
    const { round } = this;
    return {
      code: this.code, max: this.max, me: me.id, token: me.token, peers: this.shown(), phase: this.phase,
      round: round && { seed: round.seed, at: round.at, data: round.data, players: round.players },
      // The number of the last post item taken from this player: a page that was reloaded goes on counting from here.
      n: this.n, now: Date.now(), taken: me.taken,
    };
  }
  /** An event everyone must get, in order. `to` limits it to one player. */
  private put(e: Fields, to?: string) {
    const entry: Entry = { ...e, n: ++this.n };
    if (to) entry.to = to;
    this.log.push(entry);
    const keepFrom = this.round ? this.round.from : this.n - LOG_KEPT;
    while (this.log.length > ROUND_LOG_MAX || (this.log.length && this.log[0].n <= keepFrom && this.log.length > LOG_KEPT)) this.log.shift();
    for (const p of this.peers) if (!to || to === p.id) p.down?.event(entry, entry.n);
  }
  private tellPeers() { this.put({ k: 'peers', peers: this.shown(), host: this.host }); }
  private passHost() {
    const next = this.bySeat().find((p) => p.down) ?? this.bySeat()[0];
    if (!next || next.id === this.host) return;
    this.host = next.id;
    this.put({ k: 'host', host: next.id, peers: this.shown() });
  }
  private stopTimers(p: Peer) {
    if (p.seatTimer) clearTimeout(p.seatTimer);
    if (p.hostTimer) clearTimeout(p.hostTimer);
    p.seatTimer = p.hostTimer = null;
  }
  private remove(p: Peer, why: 'left' | 'timeout') {
    if (!this.peers.includes(p)) return;
    this.stopTimers(p);
    const line = p.down;
    p.down = null;
    line?.event({ k: 'closed' });
    line?.end();
    this.peers = this.peers.filter((x) => x !== p);
    if (!this.peers.length) { this.empty(); return; }
    // The new host is named first: an event that says "gone" must never show a room without a host.
    if (this.host === p.id) this.passHost();
    this.put({ k: 'gone', id: p.id, why, peers: this.shown(), host: this.host });
  }
  private lineDown(p: Peer) {
    p.down = null;
    if (!this.peers.includes(p)) return;
    this.tellPeers();
    this.stopTimers(p);
    p.seatTimer = setTimeout(() => this.remove(p, 'timeout'), SEAT_KEPT * 1000);
    if (this.host === p.id) p.hostTimer = setTimeout(() => { if (!p.down) this.passHost(); }, HOST_KEPT * 1000);
  }
}

/** The down line as an event stream (what a browser's EventSource reads). */
export function stream(room: Room | undefined, token: string | null, after: number): Response {
  const text = new TextEncoder();
  let gone: (() => void) | null = null;
  let beat: ReturnType<typeof setInterval> | null = null;
  let out!: ReadableStreamDefaultController<Uint8Array>;
  const still = () => { if (beat) clearInterval(beat); beat = null; };
  const closed = () => { still(); gone?.(); };
  const write = (s: string) => { try { out.enqueue(text.encode(s)); } catch { closed(); } };
  const body = new ReadableStream<Uint8Array>({ start(c) { out = c; }, cancel: closed });
  write('retry: 1000\n\n');
  gone = room?.listen(token, after, {
    event: (e, id) => write((id === undefined ? '' : `id: ${id}\n`) + `data: ${JSON.stringify(e)}\n\n`),
    end: () => { still(); try { out.close(); } catch { /* already closed */ } },
  }) ?? null;
  // 410 tells the browser to stop trying: the seat is gone.
  if (!gone) return new Response(null, { status: 410 });
  beat = setInterval(() => write(': beat\n\n'), BEAT * 1000);
  return new Response(body, { headers: { 'content-type': 'text/event-stream', 'cache-control': 'no-store', 'x-accel-buffering': 'no' } });
}

/** Requests about a room that exists already: /join, /stream and /send. `room` is undefined when there is none with that code. */
export async function roomRequest(room: Room | undefined, req: Request, at: string): Promise<Response> {
  const q = new URL(req.url).searchParams;
  if (req.method === 'POST' && at === '/join') return room?.join(fields(await req.text())) ?? answer(404, { reason: NO_ROOM });
  if (req.method === 'POST' && at === '/send') {
    const { m } = fields(await req.text());
    return room?.take(q.get('token'), m) ? answer(200, { now: Date.now() }) : answer(410, { reason: NO_ROOM });
  }
  if (req.method === 'GET' && at === '/stream') return stream(room, q.get('token'), Number(req.headers.get('last-event-id') ?? q.get('after')) || 0);
  return answer(404, { reason: NO_ROOM });
}

// The relay for playing together during local development: rooms of two to four players, kept in
// memory, spoken to over plain HTTP (one long answer that carries events down, short posts up).
// Used by web/vite.config.ts at /net/. It needs no package and no second program.
// The engine side is engine/cocos/net.ts; what games see is engine/api/net.ts.

import type { IncomingMessage, ServerResponse } from 'node:http';
import { randomUUID } from 'node:crypto';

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
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';

interface Peer {
  id: string; token: string; seat: number; name: string; ready: boolean;
  /** The open down line, if any. */
  down: ServerResponse | null;
  /** Highest number of a post item already taken from this player, so that a repeated post changes nothing. */
  taken: number;
  seatTimer: ReturnType<typeof setTimeout> | null;
  hostTimer: ReturnType<typeof setTimeout> | null;
}
interface Round { seed: number; at: number; data: unknown; players: PublicPeer[]; from: number }
interface PublicPeer { id: string; seat: number; name: string; ready: boolean; host: boolean; here: boolean }
interface Entry { n: number; to?: string; [key: string]: unknown }
interface Room {
  code: string; game: string; max: number; host: string; peers: Peer[];
  phase: 'lobby' | 'playing'; round: Round | null; n: number; log: Entry[];
}

export function relay() {
  const rooms = new Map<string, Room>();

  const newCode = () => {
    for (;;) {
      let c = '';
      for (let i = 0; i < 5; i++) c += LETTERS[Math.floor(Math.random() * LETTERS.length)];
      if (!rooms.has(c)) return c;
    }
  };
  const open = (room: Room): PublicPeer[] => room.peers.slice().sort((a, b) => a.seat - b.seat)
    .map((p) => ({ id: p.id, seat: p.seat, name: p.name, ready: p.ready, host: p.id === room.host, here: !!p.down }));
  const snapshot = (room: Room, me: Peer) => ({
    code: room.code, max: room.max, me: me.id, token: me.token, peers: open(room), phase: room.phase,
    round: room.round && { seed: room.round.seed, at: room.round.at, data: room.round.data, players: room.round.players },
    // The number of the last post item taken from this player: a page that was reloaded goes on counting from here.
    n: room.n, now: Date.now(), taken: me.taken,
  });
  const write = (p: Peer, e: unknown, id?: number) => {
    if (!p.down) return;
    p.down.write((id === undefined ? '' : `id: ${id}\n`) + `data: ${JSON.stringify(e)}\n\n`);
  };
  /** An event everyone must get, in order. `to` limits it to one player. */
  const put = (room: Room, e: Record<string, unknown>, to?: string) => {
    const entry: Entry = { ...e, n: ++room.n };
    if (to) entry.to = to;
    room.log.push(entry);
    const keepFrom = room.round ? room.round.from : room.n - LOG_KEPT;
    while (room.log.length > ROUND_LOG_MAX || (room.log.length && room.log[0].n <= keepFrom && room.log.length > LOG_KEPT)) room.log.shift();
    for (const p of room.peers) if (!to || to === p.id) write(p, entry, entry.n);
  };
  const tellPeers = (room: Room) => put(room, { k: 'peers', peers: open(room), host: room.host });
  const passHost = (room: Room) => {
    const next = room.peers.filter((p) => p.down).sort((a, b) => a.seat - b.seat)[0] ?? room.peers.slice().sort((a, b) => a.seat - b.seat)[0];
    if (!next || next.id === room.host) return;
    room.host = next.id;
    put(room, { k: 'host', host: next.id, peers: open(room) });
  };
  const remove = (room: Room, p: Peer, why: 'left' | 'timeout') => {
    if (!room.peers.includes(p)) return;
    if (p.seatTimer) clearTimeout(p.seatTimer);
    if (p.hostTimer) clearTimeout(p.hostTimer);
    if (p.down) { write(p, { k: 'closed' }); p.down.end(); p.down = null; }
    room.peers = room.peers.filter((x) => x !== p);
    if (!room.peers.length) { rooms.delete(room.code); return; }
    // The new host is named first: an event that says "gone" must never show a room without a host.
    if (room.host === p.id) passHost(room);
    put(room, { k: 'gone', id: p.id, why, peers: open(room), host: room.host });
  };
  const lineDown = (room: Room, p: Peer) => {
    p.down = null;
    if (!room.peers.includes(p)) return;
    tellPeers(room);
    p.seatTimer = setTimeout(() => remove(room, p, 'timeout'), SEAT_KEPT * 1000);
    if (room.host === p.id) p.hostTimer = setTimeout(() => { if (!p.down) passHost(room); }, HOST_KEPT * 1000);
  };

  const body = (req: IncomingMessage) => new Promise<Record<string, unknown>>((done) => {
    let text = '';
    req.on('data', (c) => { text += c; if (text.length > 200_000) req.destroy(); });
    req.on('end', () => { try { const v = JSON.parse(text || '{}'); done(v && typeof v === 'object' ? v : {}); } catch { done({}); } });
    req.on('error', () => done({}));
  });
  const answer = (res: ServerResponse, status: number, value: unknown) => {
    res.statusCode = status;
    res.setHeader('content-type', 'application/json');
    res.setHeader('cache-control', 'no-store');
    res.end(JSON.stringify(value));
  };
  const cleanName = (v: unknown) => (typeof v === 'string' ? v.replace(/[\u0000-\u001f]/g, '').trim().slice(0, 16) : '');
  const seat = (room: Room) => { for (let i = 0; i < room.max; i++) if (!room.peers.some((p) => p.seat === i)) return i; return -1; };
  const enter = (room: Room, name: string): Peer => {
    const s = seat(room);
    const p: Peer = { id: randomUUID().slice(0, 8), token: randomUUID(), seat: s, name: name || `Player ${s + 1}`, ready: false, down: null, taken: 0, seatTimer: null, hostTimer: null };
    room.peers.push(p);
    return p;
  };
  const who = (url: URL) => {
    const room = rooms.get(url.searchParams.get('code') ?? '');
    const peer = room?.peers.find((p) => p.token === url.searchParams.get('token'));
    return room && peer ? { room, peer } : null;
  };

  /** `path` is what follows /net, for example "/join". */
  return async (req: IncomingMessage, res: ServerResponse, path: string) => {
    const url = new URL(path, 'http://relay');
    const at = url.pathname;

    if (req.method === 'POST' && at === '/create') {
      const b = await body(req);
      const max = Math.max(2, Math.min(MAX_PEERS, Math.floor(Number(b.max)) || 4));
      const room: Room = { code: newCode(), game: String(b.game ?? ''), max, host: '', peers: [], phase: 'lobby', round: null, n: 0, log: [] };
      const p = enter(room, cleanName(b.name));
      room.host = p.id;
      rooms.set(room.code, room);
      // A room nobody ever connects to must not stay for ever.
      p.seatTimer = setTimeout(() => remove(room, p, 'timeout'), SEAT_KEPT * 1000);
      answer(res, 200, snapshot(room, p));
      return;
    }

    if (req.method === 'POST' && at === '/join') {
      const b = await body(req);
      const room = rooms.get(String(b.code ?? '').toUpperCase());
      if (!room || room.game !== String(b.game ?? '')) { answer(res, 404, { reason: 'no-room' }); return; }
      const old = room.peers.find((p) => p.token === b.token);
      if (old) {
        // The same player again after a reload: the seat is theirs, and they get the round's moves once more.
        const from = room.round ? room.round.from : room.n;
        const replay = room.log.filter((e) => e.n > from && e.k === 'msg' && (!e.to || e.to === old.id));
        answer(res, 200, { ...snapshot(room, old), replay });
        return;
      }
      if (room.phase === 'playing') { answer(res, 409, { reason: 'playing' }); return; }
      if (seat(room) < 0) { answer(res, 409, { reason: 'full' }); return; }
      const p = enter(room, cleanName(b.name));
      p.seatTimer = setTimeout(() => remove(room, p, 'timeout'), SEAT_KEPT * 1000);
      tellPeers(room);
      answer(res, 200, snapshot(room, p));
      return;
    }

    if (req.method === 'GET' && at === '/stream') {
      const w = who(url);
      if (!w) { res.statusCode = 410; res.end(); return; }
      const { room, peer } = w;
      const after = Number(req.headers['last-event-id'] ?? url.searchParams.get('after') ?? 0) || 0;
      if (peer.down) peer.down.end();
      if (peer.seatTimer) { clearTimeout(peer.seatTimer); peer.seatTimer = null; }
      if (peer.hostTimer) { clearTimeout(peer.hostTimer); peer.hostTimer = null; }
      res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store', 'x-accel-buffering': 'no', connection: 'keep-alive' });
      res.write('retry: 1000\n\n');
      peer.down = res;
      for (const e of room.log) if (e.n > after && (!e.to || e.to === peer.id)) write(peer, e, e.n);
      tellPeers(room);
      const beat = setInterval(() => res.write(': beat\n\n'), 10_000);
      res.on('close', () => { clearInterval(beat); if (peer.down === res) lineDown(room, peer); });
      return;
    }

    if (req.method === 'POST' && at === '/send') {
      const w = who(url);
      if (!w) { answer(res, 410, { reason: 'no-room' }); return; }
      const { room, peer } = w;
      const b = await body(req);
      const items = Array.isArray(b.m) ? (b.m as Record<string, unknown>[]) : [];
      for (const it of items) {
        if (!it || typeof it !== 'object') continue;
        if (it.k === 'share') {
          for (const p of room.peers) if (p !== peer) write(p, { k: 'share', from: peer.id, d: it.d, at: it.at });
          continue;
        }
        const c = Number(it.c) || 0;
        if (c <= peer.taken) continue;
        peer.taken = c;
        if (it.k === 'msg' && typeof it.t === 'string') put(room, { k: 'msg', from: peer.id, t: it.t, d: it.d }, typeof it.to === 'string' ? it.to : undefined);
        else if (it.k === 'ready') { peer.ready = !!it.on; tellPeers(room); }
        else if (it.k === 'start' && peer.id === room.host && room.phase === 'lobby') {
          room.phase = 'playing';
          room.round = { seed: Math.floor(Math.random() * 0x7fffffff), at: Date.now() + COUNTDOWN * 1000, data: it.d, players: open(room), from: room.n + 1 };
          put(room, { k: 'start', round: { seed: room.round.seed, at: room.round.at, data: room.round.data, players: room.round.players } });
        } else if (it.k === 'finish' && peer.id === room.host && room.phase === 'playing') {
          room.phase = 'lobby'; room.round = null;
          for (const p of room.peers) p.ready = false;
          put(room, { k: 'finish', d: it.d, peers: open(room), host: room.host });
        } else if (it.k === 'leave') { remove(room, peer, 'left'); break; }
      }
      answer(res, 200, { now: Date.now() });
      return;
    }

    answer(res, 404, { reason: 'no-room' });
  };
}

// The relay for playing together, online, at /net/. Every room lives in a Durable Object of its own,
// named after the room's code and started near the player who opens the room. Rooms are kept in memory
// only: they end with their players. The rules and the protocol are in server/rooms.ts.
//
// Besides the plain HTTP that every game speaks there is /net/socket, a WebSocket that carries both
// ways: down one event per frame, up {"i":number,"m":[items]}, answered by {"k":"ack","i":number,"now":ms}.
// It costs far fewer requests than twenty posts a second.

import { DurableObject } from 'cloudflare:workers';
import { answer, fields, newCode, NO_ROOM, Room, roomRequest } from '../../../server/rooms';

export interface NetEnv { ROOMS: DurableObjectNamespace<NetRoom> }

/** Close code that means: the seat is gone, do not try again. */
const SEAT_GONE = 4410;

export class NetRoom extends DurableObject<NetEnv> {
  private room: Room | undefined;

  async fetch(req: Request): Promise<Response> {
    const url = new URL(req.url);
    const at = url.pathname.slice('/net'.length);
    const code = url.searchParams.get('code')!;
    if (at === '/create') {
      const asked = fields(await req.text());
      if (this.room) return answer(409, { reason: 'taken' });
      this.room = new Room(code, asked, () => { this.room = undefined; });
      return this.room.open(asked);
    }
    if (at === '/socket') return this.socket(url.searchParams);
    return roomRequest(this.room, req, at);
  }

  private socket(q: URLSearchParams): Response {
    const { 0: theirs, 1: ours } = new WebSocketPair();
    ours.accept();
    const token = q.get('token');
    const send = (v: unknown) => { try { ours.send(JSON.stringify(v)); } catch { /* closing: the close event follows */ } };
    const gone = this.room?.listen(token, Number(q.get('after')) || 0, { event: send, end: () => ours.close(1000) });
    if (!gone) { ours.close(SEAT_GONE, NO_ROOM); return new Response(null, { status: 101, webSocket: theirs }); }
    ours.addEventListener('message', (e) => {
      const post = fields(typeof e.data === 'string' ? e.data : '');
      if (this.room?.take(token, post.m)) send({ k: 'ack', i: post.i, now: Date.now() });
      else ours.close(SEAT_GONE, NO_ROOM);
    });
    ours.addEventListener('close', () => { gone(); ours.close(); });
    ours.addEventListener('error', gone);
    return new Response(null, { status: 101, webSocket: theirs });
  }
}

/** Finds the room a request is about and hands the request over. */
export async function net(req: Request, env: NetEnv): Promise<Response> {
  const url = new URL(req.url);
  const at = url.pathname.slice('/net'.length);
  const ask = (code: string, body?: string) => {
    url.searchParams.set('code', code);
    const room = env.ROOMS.get(env.ROOMS.idFromName(code));
    return room.fetch(body === undefined ? new Request(url, req) : new Request(url, { method: 'POST', body }));
  };
  const known = (code: unknown) => { const c = String(code ?? '').toUpperCase(); return /^[A-Z0-9]{5}$/.test(c) ? c : null; };

  if (req.method === 'POST' && at === '/create') {
    const body = await req.text();
    for (let i = 0; i < 5; i++) {
      const res = await ask(newCode(), body);
      if (res.status !== 409) return res;
    }
    return answer(503, { reason: 'offline' });
  }
  if (req.method === 'POST' && at === '/join') {
    const body = await req.text();
    const code = known(fields(body).code);
    return code ? ask(code, body) : answer(404, { reason: NO_ROOM });
  }
  const code = known(url.searchParams.get('code'));
  const right = at === '/socket' ? req.headers.get('upgrade') === 'websocket' : (at === '/stream' && req.method === 'GET') || (at === '/send' && req.method === 'POST');
  if (!right) return answer(404, { reason: NO_ROOM });
  return code ? ask(code) : answer(410, { reason: NO_ROOM });
}

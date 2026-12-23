// The relay for playing together during local development, used by web/vite.config.ts at /net/:
// all rooms in this program's memory, spoken to over plain HTTP (one long answer that carries
// events down, short posts up). It needs no package and no second program.
// The rooms themselves are in server/rooms.ts, which the online relay (deploy/play) uses as well.

import type { IncomingMessage, ServerResponse } from 'node:http';
import { Readable } from 'node:stream';
import type { ReadableStream as NodeStream } from 'node:stream/web';
import { answer, fields, newCode, Room, roomRequest } from './rooms.ts';

export function relay() {
  const rooms = new Map<string, Room>();

  async function handle(req: Request): Promise<Response> {
    const url = new URL(req.url);
    if (req.method === 'POST' && url.pathname === '/create') {
      const asked = fields(await req.text());
      let code = newCode();
      while (rooms.has(code)) code = newCode();
      const room = new Room(code, asked, () => rooms.delete(code));
      rooms.set(code, room);
      return room.open(asked);
    }
    const code = url.pathname === '/join' ? fields(await req.clone().text()).code : url.searchParams.get('code');
    return roomRequest(rooms.get(String(code ?? '').toUpperCase()), req, url.pathname);
  }

  /** `path` is what follows /net, for example "/join". */
  return async (req: IncomingMessage, res: ServerResponse, path: string) => {
    let out: Response;
    try {
      const chunks: Buffer[] = [];
      for await (const c of req) chunks.push(c as Buffer);
      const last = req.headers['last-event-id'];
      out = await handle(new Request(new URL(path, 'http://relay'), {
        method: req.method,
        headers: typeof last === 'string' ? { 'last-event-id': last } : {},
        body: req.method === 'POST' ? Buffer.concat(chunks) : undefined,
      }));
    } catch { out = answer(400, {}); }
    res.writeHead(out.status, Object.fromEntries(out.headers));
    if (!out.body) { res.end(); return; }
    const down = Readable.fromWeb(out.body as unknown as NodeStream);
    down.on('error', () => res.destroy());
    // Without this a closed page would leave its down line open.
    res.on('close', () => down.destroy());
    down.pipe(res);
  };
}

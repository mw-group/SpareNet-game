// The relay for watching a player live, online, at /live/. Every show lives in a Durable Object of its own, named
// after the show's public id and started near the player who shows. Shows are kept in memory only. The rules and
// the protocol are in server/shows.ts, which the local development server uses as well.

import { DurableObject } from 'cloudflare:workers';
import { answer, isShowId, Show, showId, showRequest } from '../../../server/shows';

export interface LiveEnv { SHOWS: DurableObjectNamespace<LiveShow> }

const path = (req: Request) => new URL(req.url).pathname.slice('/live'.length);

export class LiveShow extends DurableObject<LiveEnv> {
  private show: Show | undefined;

  fetch(req: Request): Promise<Response> {
    // Only requests about this one show arrive here, so the id needs no second look.
    return showRequest((_id, make) => {
      if (!this.show && make) this.show = new Show(() => { this.show = undefined; });
      return this.show;
    }, req, path(req));
  }
}

/** Finds the show a request is about and hands the request over. */
export async function live(req: Request, env: LiveEnv): Promise<Response> {
  const at = path(req), q = new URL(req.url).searchParams;
  const up = req.method === 'POST' && (at === '/push' || at === '/stop');
  const down = req.method === 'GET' && (at === '/watch' || at === '/state');
  if (!up && !down) return answer(404, { reason: 'no-show' });
  const key = q.get('key') ?? '';
  // A wrong key must not open an object. The same limits as in showRequest.
  if (up && (key.length < 16 || key.length > 80)) return answer(403, { reason: 'key' });
  const id = up ? await showId(key) : q.get('id');
  return isShowId(id) ? env.SHOWS.get(env.SHOWS.idFromName(id)).fetch(req) : answer(404, { reason: 'no-show' });
}

// Watching a player live: the relay between the one who shows a game and those who watch.
// No video is carried. The player's engine sends what is on the screen as data (engine/cocos/live.ts)
// and every watcher's engine draws it again. This file is the whole relay; the local development
// server (server/relay.ts) and the online one (deploy/play) both use it.
//
// The player posts to /push with a secret key. A show's public id is derived from that key, so the
// relay needs no database to know who may push: whoever holds the key of an id owns that show.
// A post carries up to two lines: the changes since the last post, and, when a watcher is waiting
// for it, the whole picture ("key"). Watchers who just arrived get the key first and changes after.

/** The way down to one watcher: an event stream or a WebSocket. */
export interface Line { event(text: string): void; end(): void }

/** A show without a post for this long is over. */
export const SHOW_KEPT = 15;
/** Watchers of one show at most; more are turned away. */
export const MOST_WATCHING = 2000;
/** A post larger than this is refused (a key of a large scene stays far below it). */
export const MOST_BYTES = 2_000_000;
const BEAT = 20;

export const answer = (status: number, value: unknown) =>
  new Response(JSON.stringify(value), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

/** The public id of the show that a key may push to. */
export async function showId(key: string): Promise<string> {
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('show:' + key)));
  return [...hash.slice(0, 10)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

export const isShowId = (id: unknown): id is string => typeof id === 'string' && /^[0-9a-f]{20}$/.test(id);

interface Watcher { line: Line; synced: boolean }

export class Show {
  private watchers = new Set<Watcher>();
  private timer: ReturnType<typeof setTimeout> | null = null;

  private over: () => void;

  constructor(over: () => void) { this.over = over; this.kept(); }

  private kept() {
    if (this.timer) clearTimeout(this.timer);
    this.timer = setTimeout(() => this.end(), SHOW_KEPT * 1000);
  }

  get watching(): number { return this.watchers.size; }

  /** What the player sent: `changes` goes to those who have the picture, `key` to those who wait for it. */
  push(changes: string, key: string): { watching: number; key: boolean } {
    this.kept();
    for (const w of this.watchers) {
      if (w.synced) { if (changes) w.line.event(changes); }
      else if (key) { w.line.event(key); w.synced = true; }
    }
    let waiting = false;
    for (const w of this.watchers) if (!w.synced) { waiting = true; break; }
    return { watching: this.watchers.size, key: waiting };
  }

  /** A watcher arrives. The answer ends the watching; null when the show is full. */
  watch(line: Line): (() => void) | null {
    if (this.watchers.size >= MOST_WATCHING) return null;
    const w: Watcher = { line, synced: false };
    this.watchers.add(w);
    return () => { this.watchers.delete(w); };
  }

  /** The player stopped, or went silent. */
  end() {
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
    for (const w of this.watchers) { try { w.line.event('{"end":1}'); w.line.end(); } catch { /* gone already */ } }
    this.watchers.clear();
    this.over();
  }
}

/** The down line as an event stream (what a browser's EventSource reads). */
function stream(show: Show): Response {
  const text = new TextEncoder();
  let gone: (() => void) | null = null;
  let beat: ReturnType<typeof setInterval> | null = null;
  let out!: ReadableStreamDefaultController<Uint8Array>;
  const closed = () => { if (beat) clearInterval(beat); beat = null; gone?.(); };
  const write = (s: string) => { try { out.enqueue(text.encode(s)); } catch { closed(); } };
  const body = new ReadableStream<Uint8Array>({ start(c) { out = c; }, cancel: closed });
  write('retry: 2000\n\n');
  gone = show.watch({
    event: (e) => write(`data: ${e}\n\n`),
    end: () => { if (beat) clearInterval(beat); beat = null; try { out.close(); } catch { /* already closed */ } },
  });
  if (!gone) return answer(503, { reason: 'full' });
  beat = setInterval(() => write(': beat\n\n'), BEAT * 1000);
  return new Response(body, { headers: { 'content-type': 'text/event-stream', 'cache-control': 'no-store', 'x-accel-buffering': 'no', 'access-control-allow-origin': '*' } });
}

/**
 * Requests about one show: POST /push (the player), POST /stop (the player), GET /watch (a watcher), GET /state.
 * `find` gives the show of an id; with `make` true it opens one when there is none (only /push asks for that,
 * after the key has proved to be the id's own).
 */
export async function showRequest(find: (id: string, make: boolean) => Show | undefined, req: Request, at: string): Promise<Response> {
  const q = new URL(req.url).searchParams;
  if (req.method === 'POST' && (at === '/push' || at === '/stop')) {
    const key = q.get('key') ?? '';
    if (key.length < 16 || key.length > 80) return answer(403, { reason: 'key' });
    const id = await showId(key);
    if (at === '/stop') { find(id, false)?.end(); return answer(200, { ok: true }); }
    const body = await req.text();
    if (body.length > MOST_BYTES) return answer(413, { reason: 'large' });
    const cut = body.indexOf('\n');
    const show = find(id, true)!;
    return answer(200, { id, ...show.push(cut < 0 ? body : body.slice(0, cut), cut < 0 ? '' : body.slice(cut + 1)) });
  }
  const id = q.get('id');
  if (!isShowId(id)) return answer(404, { reason: 'no-show' });
  const show = find(id, false);
  if (req.method === 'GET' && at === '/state') return answer(200, { live: !!show, watching: show?.watching ?? 0 });
  // 204 tells a browser's EventSource to stop trying: nobody is showing under this id.
  if (req.method === 'GET' && at === '/watch') return show ? stream(show) : new Response(null, { status: 204 });
  return answer(404, { reason: 'no-show' });
}

/** All shows of one program, for a relay that keeps them in its own memory. */
export function shows() {
  const all = new Map<string, Show>();
  const find = (id: string, make: boolean) => {
    let show = all.get(id);
    if (!show && make) { show = new Show(() => all.delete(id)); all.set(id, show); }
    return show;
  };
  return { find, request: (req: Request, at: string) => showRequest(find, req, at) };
}

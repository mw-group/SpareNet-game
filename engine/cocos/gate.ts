// The engine's side of the gate (server/gate.ts): the few moments at which a running game asks the platform.
// At the start of a play it gets a token, and for a signed-in player the saves kept on the platform. From then on
// saves are read from memory and written to the device at once, and sent to the platform a few seconds later.
//
// Where the gate is, the place the game is served from says in its config.json ({ "gate": { "url": "/gate" } }).
// Without that line nothing here asks anyone: saves stay on the device, exactly as before the gate existed.
// The same holds when the gate cannot be reached: the game starts anyway, with what the device has.
//
// Who is signed in, only the site's page knows. Inside that page the game asks it for a ticket
// ({ mw: 'ticket_ask' } up, { mw: 'ticket', ticket } down) and shows the ticket at the gate once.

import { GAME_ID } from './gameid';
import { playConfig } from './config';

interface Entry { v: string; at: number }
type SaveRow = [key: string, value: string, at: number];

/** Saves of a guest sit where they always sat, so nobody loses one by this change. */
const GUEST = `mw.save.${GAME_ID}.`;
const GUEST_TIMES = `mw.saveat.${GAME_ID}`;
/** A signed-in player's copy on this device, apart from the guest's and from other accounts'. */
const mine = (user: string) => `mw.usave.${user}.${GAME_ID}.`;
const mineTimes = (user: string) => `mw.usaveat.${user}.${GAME_ID}`;

const TICKET_WAIT = 1500;
const START_WAIT = 3500;
/** The longest the first scene waits for all of it together. */
const READY_WAIT = 6000;
const SEND_AFTER = 5000;
const SEND_AGAIN = 30_000;

function store(): Storage | null {
  try { return typeof localStorage === 'undefined' ? null : localStorage; } catch { return null; }
}
function readTimes(name: string): Record<string, number> | null {
  try { const t = store()?.getItem(name); return t ? (JSON.parse(t) as Record<string, number>) : null; } catch { return null; }
}
function put(name: string, text: string): void {
  try { store()?.setItem(name, text); } catch { /* a full or closed storage must not stop the game */ }
}

export class Gate {
  /** Settles when the start of the play has been answered, or given up on. It never fails. */
  readonly ready: Promise<void>;
  /** How much this game leans on the platform, as the platform says; 'none' while nothing has answered. */
  level: 'none' | 'weak' | 'medium' | 'strong' = 'none';
  /** The signed-in player's id, or null for a guest. */
  user: string | null = null;
  /** Keys written since the platform last took them. */
  private waiting = new Set<string>();
  private saves = new Map<string, Entry>();
  private times: Record<string, number> = {};
  private url = '';
  private token = '';
  private timer: ReturnType<typeof setTimeout> | null = null;
  private sending = false;

  constructor() {
    this.times = readTimes(GUEST_TIMES) ?? {};
    const asked = this.start().catch((e) => { console.warn('[mw] the platform could not be asked, the game runs with what this device has', e); });
    this.ready = Promise.race([asked, new Promise<void>((done) => setTimeout(done, READY_WAIT))]);
    if (typeof window !== 'undefined') {
      const leaving = () => this.sendLast();
      window.addEventListener('pagehide', leaving);
      document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') leaving(); });
    }
  }

  /** The stored text of one save, or null. */
  raw(key: string): string | null {
    if (this.user) return this.saves.get(key)?.v ?? null;
    try { return store()?.getItem(GUEST + key) ?? null; } catch { return null; }
  }

  write(key: string, text: string): void {
    const at = Date.now();
    this.times[key] = at;
    if (!this.user) { put(GUEST + key, text); put(GUEST_TIMES, JSON.stringify(this.times)); return; }
    this.saves.set(key, { v: text, at });
    put(mine(this.user) + key, text);
    put(mineTimes(this.user), JSON.stringify(this.times));
    this.waiting.add(key);
    this.sendSoon(SEND_AFTER);
  }

  /** For tests and the page around the game: where the saves are and whether all of them have been taken. */
  get state(): { level: string; signedIn: boolean; waiting: number } { return { level: this.level, signedIn: !!this.user, waiting: this.waiting.size }; }

  private async start(): Promise<void> {
    if (typeof window === 'undefined' || typeof fetch === 'undefined') return;
    const said = (await playConfig()).gate?.url;
    if (typeof said !== 'string' || !said) return;
    this.url = new URL(said, location.href).href.replace(/\/+$/, '');
    await this.open();
  }

  /** One start of a play: ticket, token, saves. Also used when a token was refused in the middle of a play. */
  private async open(): Promise<boolean> {
    const ticket = await this.ticket();
    // Online the address is /<game>/<version>/; the version tells the platform which build is asking.
    const version = new RegExp(`/${GAME_ID}/([a-z0-9][a-z0-9-]*)/(?:index\\.html)?$`).exec(location.pathname)?.[1] ?? '';
    const r = await this.post('/start', { game: GAME_ID, version, ticket }, START_WAIT);
    if (!r || r.status !== 200) return false;
    const b = r.body as { level?: Gate['level']; token?: string; user?: string | null; saves?: SaveRow[] };
    this.level = b.level ?? 'none';
    this.token = b.token ?? '';
    if (b.user && this.token) this.take(b.user, Array.isArray(b.saves) ? b.saves : []);
    return !!this.token;
  }

  /** The signed-in player's saves: what the platform has, and what this device has that is newer. */
  private take(user: string, rows: SaveRow[]): void {
    const s = store(), first = readTimes(mineTimes(user)) === null;
    const local = new Map<string, Entry>();
    const collect = (prefix: string, times: Record<string, number>) => {
      if (!s) return;
      for (let i = 0; i < s.length; i++) {
        const name = s.key(i);
        if (!name || !name.startsWith(prefix)) continue;
        const key = name.slice(prefix.length), v = s.getItem(name);
        if (v !== null && !local.has(key)) local.set(key, { v, at: times[key] ?? 0 });
      }
    };
    try {
      // What was written here while signed in, perhaps without a connection.
      collect(mine(user), readTimes(mineTimes(user)) ?? {});
      // The first time this account plays on this device, what the guest reached here comes along.
      if (first) collect(GUEST, readTimes(GUEST_TIMES) ?? {});
    } catch { /* storage that cannot be listed: the platform's copy is used */ }
    const saves = new Map<string, Entry>();
    for (const row of rows) if (Array.isArray(row) && typeof row[0] === 'string' && typeof row[1] === 'string') saves.set(row[0], { v: row[1], at: Number(row[2]) || 0 });
    const waiting = new Set<string>();
    for (const [key, mineHere] of local) {
      const theirs = saves.get(key);
      // The later writing wins. A save from before times were kept counts as older than anything the platform has.
      if (theirs && theirs.at >= mineHere.at) continue;
      saves.set(key, { v: mineHere.v, at: Math.max(mineHere.at, 1) });
      waiting.add(key);
    }
    this.user = user;
    this.saves = saves;
    this.waiting = waiting;
    this.times = {};
    for (const [key, e] of saves) { this.times[key] = e.at; put(mine(user) + key, e.v); }
    put(mineTimes(user), JSON.stringify(this.times));
    if (waiting.size) this.sendSoon(0);
  }

  private ticket(): Promise<string> {
    let framed = false;
    try { framed = window.parent !== window; } catch { framed = true; }
    if (!framed) return Promise.resolve('');
    return new Promise((done) => {
      const end = (ticket: string) => { clearTimeout(timer); window.removeEventListener('message', on); done(ticket); };
      const on = (e: MessageEvent) => {
        if (e.source !== window.parent || typeof e.data !== 'object' || !e.data || e.data.mw !== 'ticket') return;
        end(typeof e.data.ticket === 'string' ? e.data.ticket : '');
      };
      // A page that does not know about tickets never answers; the play is then a guest's.
      const timer = setTimeout(() => end(''), TICKET_WAIT);
      window.addEventListener('message', on);
      try { window.parent.postMessage({ mw: 'ticket_ask', data: { game: GAME_ID } }, '*'); } catch { end(''); }
    });
  }

  private async post(path: string, body: unknown, wait: number): Promise<{ status: number; body: Record<string, unknown> } | null> {
    const stop = new AbortController(), timer = setTimeout(() => stop.abort(), wait);
    try {
      // Plain text, so that a page of a listed address needs no question to the gate before each request.
      const res = await fetch(this.url + path, { method: 'POST', body: JSON.stringify(body), headers: { 'content-type': 'text/plain' }, signal: stop.signal, credentials: 'omit' });
      let json: unknown = null;
      try { json = await res.json(); } catch { /* an answer without a body */ }
      return { status: res.status, body: json && typeof json === 'object' ? (json as Record<string, unknown>) : {} };
    } catch { return null; } finally { clearTimeout(timer); }
  }

  private sendSoon(ms: number): void {
    if (this.timer || !this.user || !this.url) return;
    this.timer = setTimeout(() => { this.timer = null; void this.send(); }, ms);
  }

  private rows(keys: string[]): SaveRow[] {
    return keys.map((key): SaveRow => { const e = this.saves.get(key)!; return [key, e.v, e.at]; });
  }

  private async send(again = true): Promise<void> {
    if (this.sending || !this.user || !this.waiting.size) return;
    this.sending = true;
    const keys = [...this.waiting].filter((k) => this.saves.has(k)), rows = this.rows(keys);
    const r = this.token ? await this.post('/save', { token: this.token, saves: rows }, 8000) : null;
    this.sending = false;
    if (r && r.status === 200) {
      // A key written again while this was on its way stays waiting.
      for (const [key, , at] of rows) if (this.saves.get(key)?.at === at) this.waiting.delete(key);
      if (typeof r.body.token === 'string' && r.body.token) this.token = r.body.token;
      if (this.waiting.size) this.sendSoon(SEND_AFTER);
      return;
    }
    // The token ran out, or its key was taken out of use: begin the play at the gate again, once.
    if (r && r.status === 401 && again) {
      const user = this.user;
      if ((await this.open()) && this.user === user) { await this.send(false); return; }
    }
    // A guest's token, or an address the gate does not serve: nothing will change by asking again.
    if (r && r.status === 403) { this.waiting.clear(); return; }
    this.sendSoon(SEND_AGAIN);
  }

  /** The page is being hidden or closed: what still waits goes out in a way that survives the page. */
  private sendLast(): void {
    if (!this.user || !this.token || !this.waiting.size || this.sending) return;
    try {
      const rows = this.rows([...this.waiting].filter((k) => this.saves.has(k)));
      navigator.sendBeacon(this.url + '/save', new Blob([JSON.stringify({ token: this.token, saves: rows })], { type: 'text/plain' }));
    } catch { /* the next start of a play sends what this device has that is newer */ }
  }
}

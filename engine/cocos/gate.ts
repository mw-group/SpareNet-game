// The engine's side of the gate (server/gate.ts): the few moments at which a running game asks the platform.
// At the start of a play it gets a token, and for a signed-in player the saves kept on the platform. From then on
// saves are read from memory and written to the device at once, and sent to the platform a few seconds later.
//
// Where the gate is, the place the game is served from says in its config.json ({ "gate": { "url": "/gate" } }).
// Without that line nothing here asks anyone: saves stay on the device, exactly as before the gate existed.
// The same holds when the gate cannot be reached: the game starts anyway, with what the device has.
//
// Content a game keeps on the platform (its content/ folder, see tools/content.mjs) is asked for here too, a few
// entries at a time, and what a level ended with is handed in here: the platform decides what opens next.
// Nothing of this should be felt while playing. What a player comes to next is fetched ahead, quietly, at the start
// of a play and after every result, so that entering a level finds its content here already; and a result is
// counted on this side at once and handed to the platform behind the game's back, whose word then replaces it.
// While an answer the game does have to wait for takes longer than two seconds, a plain waiting screen of the platform covers the game;
// when it cannot be had, the same screen says so and offers to try again. The game never sees a failure.
// A game that fetches ahead in the middle of play may ask quietly instead: then nothing covers it, its clock runs
// on, and an answer that cannot be had comes back as an error for the game to try again later.
// A build that carries its content with it (content.json beside the game: exported projects, examples) asks
// nobody: everything is open and results are kept on the device.
//
// Who is signed in, only the site's page knows. Inside that page the game asks it for a ticket
// ({ mw: 'ticket_ask' } up, { mw: 'ticket', ticket } down) and shows the ticket at the gate once.

import { CONTENT_SETS, GAME_ID } from './gameid';
import { playConfig } from './config';

interface Entry { v: string; at: number }
/** What a set of content is, as the platform tells it at the start. */
interface SetInfo { kind: 'list' | 'one'; count: number; batch: number; line: boolean; group?: boolean; ahead?: number; index: unknown[] | null }
interface Progress { r: Record<string, number>; b: Record<string, Record<string, number>>; w?: Record<string, number[]> }
/** How a level ended, as the game reports it (engine/api/core.ts, Outcome). */
export interface GateOutcome { won: boolean; score?: number; rank?: number; board?: string }
export interface GateVerdict { ok: boolean; reached: number; best: number }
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
/** How long an answer may take before the waiting screen shows. */
const WAIT_SHOWN_AFTER = 2000;
/** How long content that is not here yet waits for results that are still on their way, before it asks anyway. */
const REPORTS_WAIT = 4000;
/** Parts of a list that is open from its first entry on which are fetched at the start. */
const AHEAD_PARTS = 4;
const ASK_WAIT = 10_000;
const DEVICE = 'mw.device';
const LOCAL_PROGRESS = `mw.progress.${GAME_ID}`;

const WORDS: Record<'wait' | 'fail' | 'again' | 'closed', [en: string, ja: string, zh: string]> = {
  wait: ['Loading…', '読み込み中…', '正在读取…'],
  fail: ['Cannot connect. Please check your network.', '接続できません。通信環境を確認してください。', '连接不上，请检查网络。'],
  again: ['Try again', 'もう一度', '再试一次'],
  closed: ['This game cannot be played from this address.', 'このアドレスではこのゲームを遊べません。', '这个地址不能玩这款游戏。'],
};
function word(key: keyof typeof WORDS): string {
  const lang = typeof navigator === 'undefined' ? 'en' : navigator.language.slice(0, 2);
  return WORDS[key][lang === 'ja' ? 1 : lang === 'zh' ? 2 : 0];
}

/** The platform's own waiting screen over the game, and over the loading screen (z-index 2147483000) too: the game may not be able to begin without an answer. One for the whole page. */
class Cover {
  private box: HTMLElement | null = null;
  private text: HTMLElement | null = null;
  private button: HTMLButtonElement | null = null;
  private make(): void {
    if (this.box || typeof document === 'undefined') return;
    const box = document.createElement('div');
    box.id = 'mw-wait';
    box.style.cssText = 'position:fixed;inset:0;z-index:2147483600;display:none;flex-direction:column;align-items:center;justify-content:center;gap:20px;background:rgba(11,12,16,.82);color:#fff;font:16px/1.5 system-ui,sans-serif;text-align:center;padding:24px';
    const text = document.createElement('div');
    const button = document.createElement('button');
    button.style.cssText = 'display:none;min-height:44px;padding:0 24px;border:0;border-radius:22px;background:#8b6cff;color:#fff;font:inherit;cursor:pointer';
    box.append(text, button);
    document.body.appendChild(box);
    this.box = box; this.text = text; this.button = button;
  }
  /** Shows a line; with `again`, a button that calls it once. */
  show(line: string, again?: () => void): void {
    this.make();
    if (!this.box || !this.text || !this.button) return;
    this.text.textContent = line;
    this.button.style.display = again ? 'block' : 'none';
    this.button.textContent = word('again');
    this.button.onclick = again ? () => { this.button!.onclick = null; again(); } : null;
    this.box.style.display = 'flex';
  }
  hide(): void { if (this.box) this.box.style.display = 'none'; }
}

function store(): Storage | null {
  try { return typeof localStorage === 'undefined' ? null : localStorage; } catch { return null; }
}
function readTimes(name: string): Record<string, number> | null {
  try { const t = store()?.getItem(name); return t ? (JSON.parse(t) as Record<string, number>) : null; } catch { return null; }
}
/** A name for this device, made once: by it the platform knows a guest again. It says nothing about the person. */
function deviceId(): string {
  let id = '';
  try { id = store()?.getItem(DEVICE) ?? ''; } catch { /* no storage */ }
  if (!/^[a-z0-9]{16,40}$/.test(id)) {
    id = Array.from(crypto.getRandomValues(new Uint8Array(20)), (b) => (b % 36).toString(36)).join('');
    put(DEVICE, id);
  }
  return id;
}
function put(name: string, text: string): void {
  try { store()?.setItem(name, text); } catch { /* a full or closed storage must not stop the game */ }
}

// An engine that the platform hands out by itself (docs/引擎保护方案.md, step 6) runs only where the platform let
// it: the start of a play must be answered, and the answer must be made out to this page. tools/mix.mjs turns
// that on by changing this text in the file it writes; in every other build the text stays and nothing here
// changes. When it is not let, the player is told and can try again: nothing is ever broken on purpose.
const BOUND = ['mw:engine:free'];
const held = (): boolean => BOUND[0].charCodeAt(10) === 104;
/** Whether what the platform signed at the start is for this game on this page. Its signature is the platform's to check. */
function ours(proof: unknown): boolean {
  try {
    if (typeof proof !== 'string') return false;
    const c = JSON.parse(atob(proof.split('.')[0].replace(/-/g, '+').replace(/_/g, '/'))) as { g?: string; o?: string };
    return c.g === GAME_ID && typeof c.o === 'string' && c.o === location.origin.toLowerCase();
  } catch { return false; }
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
  /** In an engine the platform hands out: whether the platform let this page play, and whether it said no. */
  private let = false;
  private foreign = false;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private sending = false;
  /** Set by the runtime: stops and starts the game's clock while the waiting screen is up. */
  hold: (on: boolean) => void = () => {};
  private sets: Record<string, SetInfo> = {};
  private progress: Progress = { r: {}, b: {} };
  /** Parts of content that have arrived, by set and number; a part on its way is here as its promise. */
  private parts = new Map<string, Promise<unknown>>();
  /** Parts that are on their way for a quiet question only: they may fail, so a plain question does not wait on them. */
  private hushed = new Set<string>();
  /** Results on their way to the platform, one after the other, and what they say, for the moment the page closes. */
  private reports: Promise<void> = Promise.resolve();
  private unsent: Record<string, unknown>[] = [];
  /** Content that came with the build itself (content.json): everything is open, nothing is asked. */
  private own: Record<string, SetInfo & { parts: unknown[] }> | null = null;
  private cover = new Cover();
  private asking = 0;

  constructor() {
    this.times = readTimes(GUEST_TIMES) ?? {};
    const asked = this.start().then(() => this.ahead()).catch((e) => { console.warn('[mw] the platform could not be asked, the game runs with what this device has', e); });
    // A game that keeps content on the platform cannot begin without it; any other begins after a short wait at the latest.
    this.ready = CONTENT_SETS.length || held() ? asked : Promise.race([asked, new Promise<void>((done) => setTimeout(done, READY_WAIT))]);
    if (typeof window !== 'undefined') {
      const leaving = () => { this.sendLast(); this.reportLast(); };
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
    if (typeof said !== 'string' || !said) { if (held()) { this.foreign = true; await this.admit(); } await this.ownContent(); return; }
    this.url = new URL(said, location.href).href.replace(/\/+$/, '');
    const opened = await this.open();
    if (held() && !this.let) await this.admit();
    else if (!opened && CONTENT_SETS.length) await this.ask('', {});
  }

  /** Waits, with a word to the player and a button, until the platform lets this page play. */
  private async admit(): Promise<void> {
    this.hold(true);
    try {
      while (!this.let) {
        await new Promise<void>((go) => this.cover.show(word(this.foreign ? 'closed' : 'fail'), go));
        this.cover.show(word('wait'));
        if (this.url) await this.open();
      }
    } finally { this.hold(false); this.cover.hide(); }
  }

  /** One start of a play: ticket, token, saves. Also used when a token was refused in the middle of a play. */
  private async open(): Promise<boolean> {
    const ticket = await this.ticket();
    // Online the address is /<game>/<version>/; the version tells the platform which build is asking.
    const version = new RegExp(`/${GAME_ID}/([a-z0-9][a-z0-9-]*)/(?:index\\.html)?$`).exec(location.pathname)?.[1] ?? '';
    const r = await this.post('/start', { game: GAME_ID, version, ticket, device: deviceId() }, START_WAIT);
    if (held()) {
      this.let = !!r && r.status === 200 && ours(r.body.token ?? r.body.pass);
      this.foreign = !this.let && !!r && (r.status === 200 || r.status === 403);
      if (!this.let) { this.token = ''; return false; }
    }
    if (!r || r.status !== 200) return false;
    const b = r.body as { level?: Gate['level']; token?: string; user?: string | null; saves?: SaveRow[]; content?: Record<string, SetInfo>; progress?: Progress };
    this.level = b.level ?? 'none';
    this.token = b.token ?? '';
    if (b.content && typeof b.content === 'object') this.sets = b.content;
    if (b.progress && b.progress.r && b.progress.b) this.progress = b.progress;
    if (b.user && this.token) this.take(b.user, Array.isArray(b.saves) ? b.saves : []);
    return !!this.token;
  }

  // ───── content ─────

  /** How many entries a set has; 0 for a set that is not there. */
  count(set: string): number { return this.sets[set]?.count ?? 0; }
  /** What menus may show of entry `i` before it is open. */
  info(set: string, i: number): unknown { return this.sets[set]?.index?.[i] ?? null; }
  /** How many entries of a set are open: the entries 0 to reached are playable. */
  reached(set: string): number { const s = this.sets[set]; return !s ? 0 : s.line ? Math.min((this.progress.r[set] ?? 0) + (s.group ? s.batch - 1 : (s.ahead ?? 1) - 1), s.count - 1) : s.count - 1; }
  /** Whether entry `i` has been won (in groups: whether its group has been got past). */
  won(set: string, i: number): boolean { const s = this.sets[set]; return !!s && ((s.ahead ?? 1) > 1 && !s.group ? !!this.progress.w?.[set]?.includes(i) : s.line ? i < (this.progress.r[set] ?? 0) : this.best(set, i) > 0); }
  private note(set: string, info: SetInfo, i: number): void {
    if ((info.ahead ?? 1) > 1 && !info.group) { const list = ((this.progress.w ??= {})[set] ??= []); if (!list.includes(i)) list.push(i); this.progress.r[set] = list.length; }
    else this.progress.r[set] = Math.max(this.progress.r[set] ?? 0, info.group ? i - (i % info.batch) + info.batch : i + 1);
  }
  /** How many entries of a set have been won. */
  done(set: string): number { return Math.min(this.progress.r[set] ?? 0, this.count(set)); }
  best(set: string, i: number): number { return this.progress.b[set]?.[String(i)] ?? 0; }

  /**
   * One entry of a list, or a whole piece. Settles when it is there; while that takes, the waiting screen shows.
   * Asked quietly, nothing is shown and the game is not stopped: the question is put once, and without an answer
   * the promise fails. A part that has arrived is kept either way.
   */
  async get(set: string, i = 0, quiet = false): Promise<unknown> {
    await this.ready;
    const info = this.sets[set];
    if (!info) throw new Error(`[mw] content "${set}" does not exist (is there a content/${set}.ts, and was the game built again?)`);
    if (!Number.isInteger(i) || i < 0 || i >= info.count) throw new Error(`[mw] content "${set}" has no entry ${i} (it has ${info.count})`);
    const part = info.kind === 'one' ? 0 : Math.floor(i / info.batch), id = set + '/' + part;
    let coming = this.parts.get(id);
    // A plain question never fails, so it does not lean on a quiet one that may: it asks for itself.
    if (!coming || (!quiet && this.hushed.has(id))) {
      // What opens next hangs on results that may still be on their way.
      if (!quiet && this.unsent.length) await Promise.race([this.reports, new Promise<void>((go) => setTimeout(go, REPORTS_WAIT))]);
      const mine = this.own ? Promise.resolve(this.own[set].parts[part]) : this.ask('/content', { set, part }, quiet).then((b) => b.items);
      coming = mine;
      this.parts.set(id, mine);
      if (quiet) this.hushed.add(id); else this.hushed.delete(id);
      const settled = (ok: boolean): void => { if (this.parts.get(id) !== mine) return; this.hushed.delete(id); if (!ok) this.parts.delete(id); };
      mine.then(() => settled(true), () => settled(false));
    }
    const items = await coming;
    return info.kind === 'one' ? items : (items as unknown[])[i - part * info.batch];
  }

  /** Hands in how entry `i` ended. The answer is what the platform makes of it. */
  async result(set: string, i: number, outcome: GateOutcome): Promise<GateVerdict> {
    await this.ready;
    const info = this.sets[set];
    if (!info || info.kind !== 'list') throw new Error(`[mw] content "${set}" is not a list of entries`);
    const score = Math.max(0, Math.floor(Number(outcome.score ?? 0)) || 0);
    if (this.own) {
      (this.progress.b[set] ??= {})[String(i)] = Math.max(this.best(set, i), score);
      if (outcome.won) this.note(set, info, i);
      put(LOCAL_PROGRESS, JSON.stringify(this.progress));
      return { ok: true, reached: this.reached(set), best: this.best(set, i) };
    }
    // The game goes on at once with what this result should count for. The platform is told behind its back, and
    // what the platform makes of it is what stays: a result it does not believe is taken back.
    const wonBefore = !!this.progress.w?.[set]?.includes(i);
    (this.progress.b[set] ??= {})[String(i)] = Math.max(this.best(set, i), score);
    if (outcome.won) this.note(set, info, i);
    const body = { set, i, won: !!outcome.won, score, rank: outcome.rank, board: outcome.board };
    this.unsent.push(body);
    this.reports = this.reports.then(() => this.report(body, wonBefore)).catch(() => {});
    return { ok: true, reached: this.reached(set), best: this.best(set, i) };
  }

  /** Hands one result to the platform, again and again while there is no answer, and takes over its word. */
  private async report(body: { set: string; i: number } & Record<string, unknown>, wonBefore: boolean): Promise<void> {
    const { set, i } = body;
    try {
      for (let tries = 0; tries < 20; tries++) {
        let b: Record<string, unknown>;
        try { b = await this.ask('/result', body, true); }
        catch (e) {
          // Refused outright: asking again changes nothing. No answer: later, with longer and longer rests.
          if (String(e).indexOf('refused') >= 0) return;
          await new Promise<void>((go) => setTimeout(go, Math.min(15_000, 1500 * (tries + 1))));
          continue;
        }
        (this.progress.b[set] ??= {})[String(i)] = Number(b.best) || 0;
        this.progress.r[set] = Number(b.reached) || 0;
        if (b.ok !== true && !wonBefore) { const list = this.progress.w?.[set], at = list ? list.indexOf(i) : -1; if (list && at >= 0) list.splice(at, 1); }
        return;
      }
    } finally {
      const at = this.unsent.indexOf(body);
      if (at >= 0) this.unsent.splice(at, 1);
      // The moment between two levels: what the player comes to next is fetched now, never in the middle of a level,
      // because the platform times a level from the last thing it handed out.
      this.ahead();
    }
  }

  /** Fetches quietly what a player is likely to enter next, so that entering it does not wait. */
  private ahead(): void {
    if (this.own || !this.url || !this.token) return;
    const quietly = (set: string, i: number): void => {
      const info = this.sets[set];
      if (this.parts.has(set + '/' + (info.kind === 'one' ? 0 : Math.floor(i / info.batch)))) return;
      this.get(set, i, true).catch(() => { /* not to be had now: it is asked for when it is needed */ });
    };
    for (const set of Object.keys(this.sets)) {
      const info = this.sets[set];
      if (!info.count) continue;
      if (info.kind === 'one') quietly(set, 0);
      else if (info.line) {
        // In a line: the entry that comes next, and the last one that is open if that lies in another part.
        quietly(set, Math.min(this.done(set), info.count - 1));
        quietly(set, this.reached(set));
      } else for (let part = 0; part < AHEAD_PARTS && part * info.batch < info.count; part++) quietly(set, part * info.batch);
    }
  }

  /** The page is being hidden or closed while results are still on their way: they go out in a way that survives it. */
  private reportLast(): void {
    if (!this.token || !this.unsent.length) return;
    try { for (const body of this.unsent) navigator.sendBeacon(this.url + '/result', new Blob([JSON.stringify({ ...body, token: this.token })], { type: 'text/plain' })); } catch { /* lost with the page */ }
  }

  /** A build that brings its content along: read it once, and what was reached from this device. */
  private async ownContent(): Promise<void> {
    try {
      const res = await fetch(new URL('content.json', location.href).href);
      if (!res.ok) return;
      const pack = (await res.json()) as { sets?: Record<string, SetInfo & { parts: unknown[] }> };
      if (!pack.sets) return;
      this.own = pack.sets;
      this.sets = pack.sets;
      try { const p = JSON.parse(store()?.getItem(LOCAL_PROGRESS) ?? 'null') as Progress | null; if (p && p.r && p.b) this.progress = p; } catch { /* starts new */ }
    } catch { /* no content with this build */ }
  }

  /**
   * One question that must be answered before the game can go on. It is asked until it is: the waiting screen
   * shows when it takes long, and offers to try again when it cannot be had. Only a mistake of the game itself
   * (asking for what does not exist, or is not open yet) comes back as an error.
   * A quiet question is put once: nothing is shown, the game is not held, and no answer is an error too.
   */
  private async ask(path: string, body: Record<string, unknown>, quiet = false): Promise<Record<string, unknown>> {
    if (!this.url) throw new Error('[mw] this game keeps content on the platform, but the place it is served from names no gate');
    let shown = false;
    const up = (line: string, again?: () => void) => {
      if (!shown) { shown = true; if (this.asking++ === 0) this.hold(true); }
      this.cover.show(line, again);
    };
    const tap = (line: string) => new Promise<void>((go) => up(line, go)).then(() => up(word('wait')));
    const late = quiet ? undefined : setTimeout(() => { if (!shown) up(word('wait')); }, WAIT_SHOWN_AFTER);
    try {
      for (let reopened = false; ;) {
        if (!this.token) await this.open();
        // An empty path asks for nothing but the start itself.
        if (!path && this.token) return {};
        const r = this.token && path ? await this.post(path, { ...body, token: this.token }, ASK_WAIT) : null;
        if (r && r.status === 200) { if (typeof r.body.token === 'string' && r.body.token) this.token = r.body.token; return r.body; }
        // The token ran out or its key was taken out of use: begin at the gate again, once, without a word.
        if (r && r.status === 401 && !reopened) { reopened = true; this.token = ''; continue; }
        if (r && (r.status === 400 || r.status === 404 || (r.status === 403 && r.body.error === 'locked'))) throw new Error(`[mw] the platform refused ${path} ${JSON.stringify(body)}: ${String(r.body.error)}`);
        if (r && r.status === 401) this.token = '';
        if (quiet) throw new Error(`[mw] no answer from the platform for ${path} ${JSON.stringify(body)} (asked quietly: try again later)`);
        await tap(word(r && r.status === 403 ? 'closed' : 'fail'));
        reopened = false;
      }
    } finally {
      clearTimeout(late);
      if (shown && --this.asking === 0) { this.hold(false); this.cover.hide(); }
    }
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

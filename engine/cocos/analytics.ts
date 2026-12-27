// Statistics of play. The engine notes what every game has in common without the game doing anything
// (opened, loading time, each change of scene, time played, slow drawing, faults), and the game adds its
// own moments through ctx.platform.event. Nothing here knows who the player is: a visit gets a random
// name that lives as long as the page, and no account, address or device name is read.
//
// Who receives the notes is decided by where the game runs, not by the game:
//   inside a page (the site's game page)  -> handed to that page as a message { mw: 'track', data }
//   inside the phone app                  -> handed to the app's channel, same message as text
//   on its own                            -> sent to the address config.json names, if it names one
// Notes are gathered and handed over in small batches.

import { GAME_ID } from './gameid';
import { playConfig } from './config';

export interface Note { n: string; t: number; s: string; d?: Record<string, string | number | boolean> }
export interface Batch { game: string; session: string; via: 'frame' | 'shell' | 'direct'; events: Note[] }

/** Names the engine uses itself. A game's own event of the same name is kept apart with a prefix. */
/** tools/mix.mjs writes here which mixed engine file this is ("<engine hash>.<number>"); in every other build it stays as it is. */
const MIX = ['mw:mix:none'];

const OWN = new Set(['open', 'loaded', 'scene', 'time', 'slow', 'error']);
const BATCH_EVERY = 10_000;     // ms between hand-overs
const BATCH_FULL = 20;          // notes that trigger a hand-over at once
const WAITING_MAX = 200;        // notes kept while nobody takes them
const TIME_EVERY = 30;          // seconds of play between two 'time' notes
const FAULTS_MAX = 5;           // faults noted per visit
const SLOW_BELOW = 20;          // frames per second, averaged over SLOW_WINDOW seconds
const SLOW_WINDOW = 10;

/** Keeps a note's facts small and plain: a few short texts, numbers and yes/no values. */
function plain(data: Record<string, unknown> | undefined): Note['d'] {
  if (!data) return undefined;
  const out: NonNullable<Note['d']> = {};
  let n = 0;
  for (const [k, v] of Object.entries(data)) {
    if (n >= 8) break;
    const key = k.slice(0, 24);
    if (typeof v === 'string') out[key] = v.slice(0, 80);
    else if (typeof v === 'number' && Number.isFinite(v)) out[key] = Math.round(v * 1000) / 1000;
    else if (typeof v === 'boolean') out[key] = v;
    else continue;
    n++;
  }
  return n ? out : undefined;
}

export class Analytics {
  private session = Array.from({ length: 16 }, () => Math.floor(Math.random() * 36).toString(36)).join('');
  private via: Batch['via'] = 'direct';
  private directUrl: string | null = null;
  private waiting: Note[] = [];
  private lastSend = now();
  private scene = '';
  private sceneSince = 0;
  private opened = false;
  private loadedSaid = false;
  private played = 0;           // seconds the game really ran: not paused, page visible
  private timeSaid = 0;
  private faults = 0;
  private slowSaid = false;
  private windowTime = 0;
  private windowFrames = 0;

  constructor() {
    if (typeof window === 'undefined') return;
    const shell = (window as { NendoryShell?: unknown }).NendoryShell;
    let framed = false;
    try { framed = window.parent !== window; } catch { framed = true; }
    this.via = framed ? 'frame' : shell ? 'shell' : 'direct';
    if (this.via === 'direct') void playConfig().then((c) => { const u = c.analytics?.url; if (typeof u === 'string' && u) this.directUrl = new URL(u, location.href).href; });
    window.addEventListener('error', (e) => this.fault(e.message || String(e.error)));
    window.addEventListener('unhandledrejection', (e) => this.fault(String((e as PromiseRejectionEvent).reason)));
    // The last chance to say how long the visit was: the page is hidden or closed.
    const leaving = () => { if (this.opened) { this.sayTime(); this.send(); } };
    window.addEventListener('pagehide', leaving);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') leaving(); });
  }

  /** A moment the game names itself (ctx.platform.event). */
  event(name: string, data?: Record<string, unknown>): void {
    let n = String(name).toLowerCase().replace(/[^a-z0-9_]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 40);
    if (!n) return;
    if (OWN.has(n)) n = 'game_' + n;
    this.note(n, data);
  }

  /** Something went wrong in the game's code. Only the first few of a visit are kept. */
  fault(message: string): void {
    if (this.faults >= FAULTS_MAX) return;
    this.faults++;
    // An engine file with short names says which one it is, so that the platform can read the names in the message back.
    const engine = MIX[0].slice(7);
    this.note('error', engine === 'none' ? { message: String(message).slice(0, 80) } : { message: String(message).slice(0, 80), engine });
    // At once: a game whose frames fail may never reach the regular hand-over.
    this.send();
  }

  /** Once per frame, with real time. `loaded` is 0 to 1, `scene` the running scene's name ('' before the first). */
  frame(rawDt: number, scene: string, loaded: number, paused: boolean): void {
    if (!this.opened) {
      this.opened = true;
      const touch = typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0;
      const small = Math.min(window.innerWidth, window.innerHeight) < 600;
      this.note('open', {
        device: touch ? (small ? 'phone' : 'tablet') : 'desktop',
        lang: (navigator.language || '').slice(0, 2),
        width: window.innerWidth, height: window.innerHeight,
      });
    }
    if (!this.loadedSaid && loaded >= 1) { this.loadedSaid = true; this.note('loaded', { ms: Math.round(now()) }); }
    if (scene !== this.scene) {
      const from = this.scene;
      this.scene = scene;
      this.note('scene', from ? { from, sec: Math.round(this.played - this.sceneSince) } : undefined);
      this.sceneSince = this.played;
    }
    const visible = typeof document === 'undefined' || document.visibilityState !== 'hidden';
    if (visible && !paused && scene) {
      const dt = Math.min(rawDt, 0.25);
      this.played += dt;
      this.windowTime += dt; this.windowFrames++;
      if (this.windowTime >= SLOW_WINDOW) {
        const fps = this.windowFrames / this.windowTime;
        if (fps < SLOW_BELOW && !this.slowSaid) { this.slowSaid = true; this.note('slow', { fps: Math.round(fps) }); }
        this.windowTime = 0; this.windowFrames = 0;
      }
      if (this.played - this.timeSaid >= TIME_EVERY) this.sayTime();
    }
    if (this.waiting.length && now() - this.lastSend >= BATCH_EVERY) this.send();
  }

  private sayTime() {
    if (this.played - this.timeSaid < 1) return;
    this.timeSaid = this.played;
    this.note('time', { sec: Math.round(this.played) });
  }

  private note(n: string, data?: Record<string, unknown>) {
    if (this.waiting.length >= WAITING_MAX) this.waiting.shift();
    const d = plain(data);
    this.waiting.push(d ? { n, t: Math.round(now()), s: this.scene, d } : { n, t: Math.round(now()), s: this.scene });
    if (this.waiting.length >= BATCH_FULL) this.send();
  }

  private send() {
    if (!this.waiting.length || typeof window === 'undefined') return;
    // On its own and nowhere to send to (yet): keep the notes, the list has an upper size.
    if (this.via === 'direct' && !this.directUrl) return;
    const batch: Batch = { game: GAME_ID, session: this.session, via: this.via, events: this.waiting };
    this.waiting = [];
    this.lastSend = now();
    try {
      if (this.via === 'frame') window.parent.postMessage({ mw: 'track', data: batch }, '*');
      else if (this.via === 'shell') (window as unknown as { NendoryShell: { postMessage(text: string): void } }).NendoryShell.postMessage(JSON.stringify({ mw: 'track', data: batch }));
      // Plain text so that the browser sends it without asking first, also while the page closes.
      else navigator.sendBeacon(this.directUrl!, new Blob([JSON.stringify(batch)], { type: 'text/plain' }));
    } catch { /* statistics must never disturb the game */ }
  }
}

/** Milliseconds since the page with the game was opened. */
function now(): number { return performance.now(); }

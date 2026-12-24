// The one clock of a ride: beats as the player hears them, read from the song itself and never from frames.
// A song file holds a little more than one round of its tune. Before it runs out, or when the speed changes, the next one
// is started without sound, laid exactly under the first, and only then takes over.
import type { Ctx, Track } from '../../../engine/api/core';
import { beatAt, paceAt, secondsAt, type Pace } from './rules';

/** Seconds the engine waits between "ready" and the first sample. */
const LEAD = 0.1;
/** What a file has over one round of its tune, in beats. */
const OVER = 28;
interface Next { track: Track; at: number; from: number; tries: number; ok: boolean; name: string; bpm: number; pos: number }

export class Rails {
  /** Seconds between handing a sound over and hearing it: found out while laying one song under another. */
  late = 0.03;
  private cur: Track | null = null; private base = 0; private end = Infinity; private bpm: number; private coming: Next[] = []; private vol = 1; private probed = false; private now = -1; private stopped = false;
  /** `round`: beats in one round of the tune. */
  constructor(private ctx: Ctx, private paces: Pace[], private round: number, private song: (bpm: number) => string) { this.bpm = paces[0].bpm; this.cur = ctx.audio.track(song(this.bpm), { trim: true }); this.end = secondsAt(paces, round + OVER); for (const p of paces) if (song(p.bpm) !== song(this.bpm)) ctx.audio.track(song(p.bpm), { volume: 0 }).stop(0); }
  /** Seconds since beat 0. */
  private get seconds(): number { return this.base + (this.cur ? this.cur.time : 0); }
  /** Below 0 before the first beat. */
  get beat(): number { return this.now; }
  get ready(): boolean { return this.cur !== null && this.cur.state !== 'loading'; }
  get speed(): number { return paceAt(this.paces, this.now); }
  /** How many beats before the ear the hand on the volume has to move. */
  get ahead(): number { return (this.late * this.speed) / 60; }
  set volume(v: number) { this.vol = v; if (this.cur && this.cur.volume !== v) this.cur.volume = v; }
  private lay(at: number, tries = 0, name?: string): Next {
    const bpm = paceAt(this.paces, at); let p = ((at % this.round) + this.round) % this.round; if (p < 5) p += this.round;
    const spb = 60 / bpm, from = Math.max(0, p * spb - (secondsAt(this.paces, at) - this.seconds) + LEAD + this.late), n = name ?? this.song(bpm);
    return { track: this.ctx.audio.track(n, { trim: true, volume: 0, from }), at, from, tries, ok: false, name: n, bpm, pos: p * spb };
  }
  /** `quiet`: nobody hears the song just now, so a new file may take over. */
  update(quiet: boolean): void {
    if (this.stopped || !this.cur) return; const sec = this.seconds; this.now = Math.max(this.now, beatAt(this.paces, sec));
    for (let i = 0; i < this.coming.length; i++) {
      const n = this.coming[i]; if (n.ok || n.track.state !== 'playing' || n.track.time < n.from) continue;
      const off = n.track.time - (n.pos - (secondsAt(this.paces, n.at) - sec)); if (Math.abs(off) < 0.003 || n.tries > 4) { n.ok = true; continue; }
      if (Math.abs(off) < 0.25 || n.tries > 1) this.late = Math.min(0.6, Math.max(0, this.late - off)); n.track.stop(0.01); this.coming[i] = this.lay(n.at, n.tries + 1, n.name);
    }
    const first = this.coming[0];
    if (first && this.now >= first.at - 0.12 && first.track.state === 'playing' && first.track.time >= first.from) {
      this.coming.shift(); { const old = this.cur; first.track.volume = this.vol; old.stop(0.09); this.base = sec - first.track.time; this.cur = first.track; this.bpm = first.bpm; this.end = secondsAt(this.paces, first.at) - first.pos + ((this.round + OVER) * 60) / first.bpm; }
    }
    // The second song is tried once during the first bars, only to learn how late the ear is.
    if (!this.probed && this.now > 1) { this.probed = true; if (!this.paces.some((p) => p.beat > 0 && p.beat < 12)) { const n = this.lay(Math.ceil(this.now) + 6); this.coming.push(n); } return; }
    const pace = this.paces.find((p) => p.beat > 0 && p.beat > this.now && p.beat < this.now + 6 && !this.coming.some((n) => n.at === p.beat)); if (pace) { this.coming.push(this.lay(pace.beat)); this.coming.sort((a, b) => a.at - b.at); return; }
    if (quiet && !this.coming.length && this.end - sec < (24 * 60) / this.bpm && !this.paces.some((p) => p.beat > this.now && p.beat < this.now + 12)) this.coming.push(this.lay(Math.ceil(this.now) + 5));
  }
  stop(fade = 0.4): void { this.stopped = true; this.cur?.stop(fade); for (const n of this.coming) n.track.stop(0.01); this.coming = []; }
}

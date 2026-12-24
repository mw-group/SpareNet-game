// How the echo learns and sings. Nothing here knows about pictures; check-nights.mjs plays all thirty nights with it.

/** Thickness of the line from sound a to sound b is w[a * 6 + b], 0 to 9. */
export type Lines = number[];
export const N = 6, TOP = 9, ADD = 3, TIRED = 3;
export const none = (): Lines => new Array(36).fill(0);

export type Way = 'shout' | 'whisper' | 'both';
/** What a shout does to the lines. `keep` is a line that does not thin tonight. */
export function shout(w: Lines, s: number[], way: Way = 'shout', keep = -1): Lines {
  const out = [...w], hit = new Set<number>();
  for (let i = 1; i < s.length; i++) {
    const a = s[i - 1] * 6 + s[i], b = s[i] * 6 + s[i - 1];
    out[a] = Math.min(TOP, out[a] + (way === 'whisper' ? 1 : way === 'both' ? 2 : ADD)); hit.add(a);
    if (way === 'both' && b !== a) { out[b] = Math.min(TOP, out[b] + 2); hit.add(b); }
  }
  if (way !== 'whisper') for (let i = 0; i < 36; i++) if (!hit.has(i) && i !== keep && out[i] > 0) out[i]--;
  return out;
}
export const overnight = (w: Lines): Lines => w.map((v) => Math.max(0, v - 1));

export interface Sung { notes: number[]; /** Where it stopped because two lines were equal (the two), or because no line was left (empty). */ stuck: number[] | null }
export function sing(w: Lines, first: number, length: number): Sung {
  const now = [...w], notes = [first];
  while (notes.length < length) {
    const a = notes[notes.length - 1]; let best = -1, most = 0, twin: number[] = [];
    for (let b = 0; b < 6; b++) { const v = now[a * 6 + b]; if (v > most) { most = v; best = b; twin = [b]; } else if (v === most && v > 0) twin.push(b); }
    if (best < 0) return { notes, stuck: [] }; if (twin.length > 1) return { notes, stuck: twin };
    now[a * 6 + best] = Math.max(0, now[a * 6 + best] - TIRED); notes.push(best);
  }
  return { notes, stuck: null };
}
/** How many notes come right before the first wrong one. */
export function right(w: Lines, song: number[]): number { const s = sing(w, song[0], song.length).notes; let i = 0; while (i < song.length && s[i] === song[i]) i++; return i; }
export const works = (w: Lines, songs: number[][]): boolean => songs.every((s) => right(w, s) === s.length);
export const wrongness = (w: Lines, songs: number[][]): number => songs.reduce((t, s) => t + s.length - right(w, s), 0);

/** The far echo remembers one shout only. */
export const far = (s: number[]): Lines => shout(none(), s);

/** Looks for a way to teach the songs in `n` shouts, a little at a time, so that the picture never stops. */
export class Search {
  found: number[][] | null = null; private at: number[][]; private bad: number; private same = 0; tries = 0;
  constructor(private w: Lines, private songs: number[][], private n: number, private lung: number, private sounds: number, private next: () => number) { this.at = this.fresh(); this.bad = this.cost(this.at); }
  private pick(k: number): number { return Math.floor(this.next() * k); }
  /** Pieces of the songs make better first guesses than noise. */
  private line(): number[] { const s = this.songs[this.pick(this.songs.length)], l = 2 + this.pick(this.lung - 1), a = this.pick(Math.max(1, s.length - 1)), out = s.slice(a, a + l); while (out.length < l) { if (this.next() < 0.6) { const q = this.songs[this.pick(this.songs.length)], b = this.pick(q.length); out.push(...q.slice(b, b + l - out.length)); } else out.push(this.pick(this.sounds)); } return out; }
  private fresh(): number[][] { return Array.from({ length: this.n }, () => this.line()); }
  private cost(p: number[][]): number {
    let w = this.w; for (const s of p) w = shout(w, s); let bad = 0;
    for (const song of this.songs) { const now = [...w]; for (let i = 1; i < song.length; i++) { const a = song[i - 1] * 6, b = song[i]; let rival = 0; for (let c = 0; c < 6; c++) if (c !== b && now[a + c] > rival) rival = now[a + c]; const gap = now[a + b] - rival; if (gap <= 0 || now[a + b] <= 0) bad += 1 + Math.min(4, 0.3 * (1 - gap)); now[a + b] = Math.max(0, now[a + b] - TIRED); } }
    return bad;
  }
  /** Tries `n` more. True when a way was found. */
  go(n: number): boolean {
    for (let i = 0; i < n && !this.found; i++) {
      this.tries++; const p = this.at.map((s) => [...s]), k = this.pick(this.n), r = this.next(), s = p[k];
      if (r < 0.15) p[k] = this.line(); else if (r < 0.6) s[this.pick(s.length)] = this.pick(this.sounds); else if (r < 0.72 && s.length < this.lung) s.splice(this.pick(s.length + 1), 0, this.pick(this.sounds)); else if (r < 0.8 && s.length > 2) s.splice(this.pick(s.length), 1); else if (r < 0.88 && this.n > 1) { const j = this.pick(this.n); [p[k], p[j]] = [p[j], p[k]]; } else { const a = this.pick(s.length), b = this.pick(s.length); [s[a], s[b]] = [s[b], s[a]]; }
      const c = this.cost(p); if (c === 0) { this.found = p; break; }
      if (c <= this.bad || this.next() < Math.exp((this.bad - c) * 3.2)) { if (c < this.bad) this.same = 0; this.at = p; this.bad = c; }
      if (++this.same > 900) { this.at = this.fresh(); this.bad = this.cost(this.at); this.same = 0; }
    }
    return !!this.found;
  }
}

const S = (t: string): number[] => [...t].map((c) => '甲乙丙丁戊己'.indexOf(c));
/** Thirty nights: the songs, how long a breath is, how many sounds there are, how few shouts can do it. */
export interface Night { songs: number[][]; lung: number; sounds: number; par: number; fog?: boolean }
const night = (songs: string, lung: number, sounds: number, par: number, fog = false): Night => ({ songs: songs.split('／').map(S), lung, sounds, par, fog });
export const NIGHTS: Night[] = [
  night('乙丙甲', 3, 3, 1), night('丙乙甲', 3, 3, 1), night('乙甲乙丙', 3, 3, 2), night('丙乙丙甲', 4, 3, 2), night('乙甲乙甲丙', 4, 3, 2), night('丙甲丙甲乙', 4, 3, 2),
  night('丁丙丁甲／乙甲乙丁', 4, 4, 2), night('乙丁乙丙／丙甲乙丁', 4, 4, 2), night('甲丙甲丁／丁丙甲', 4, 4, 3), night('丙乙丁乙／甲丁乙', 4, 4, 3), night('乙甲丁丙丙／丙丙乙甲', 4, 4, 3), night('甲丙丁乙丁／丁乙丁甲', 4, 4, 3),
  night('甲丁丙甲乙／戊乙戊丙', 5, 5, 3), night('丁戊乙丁戊／甲甲戊乙', 5, 5, 3), night('丙乙丙乙丁／丁戊戊乙', 5, 5, 3), night('丁乙丙甲戊／戊乙丙甲戊', 5, 5, 3), night('戊甲丙甲丁／丁乙甲丙', 5, 5, 3), night('甲丙甲戊丁乙／戊丁乙乙甲', 5, 5, 2),
  night('甲乙甲丙丁丁／丁丁戊甲乙', 6, 5, 3), night('甲戊甲丁乙丁／乙丁乙甲戊', 6, 5, 3), night('戊甲戊乙戊甲／甲戊甲丙丁', 6, 5, 3), night('己丙丙乙甲戊／乙甲戊乙乙', 6, 6, 3), night('甲丙甲己丙甲／乙丁己丙甲丙', 6, 6, 3), night('戊己乙乙己乙／甲丙丙戊己', 6, 6, 3),
  night('甲己甲己丙乙／丁丙乙乙丁', 6, 6, 3, true), night('乙丙乙甲己甲／戊丁戊丁丙', 6, 6, 3, true), night('丙乙甲甲丙乙／戊丁己丁甲', 6, 6, 3, true), night('甲丙甲丙甲乙／乙丁乙己己', 7, 6, 3), night('己甲戊己乙甲己／丁甲戊己甲己', 7, 6, 3), night('丁甲丁甲丁丙己／戊丙己戊戊丙己', 7, 6, 3),
];
export const starsFor = (used: number, par: number, slept: boolean): number => Math.min(slept ? 2 : 3, Math.max(1, 3 - Math.max(0, used - par)));

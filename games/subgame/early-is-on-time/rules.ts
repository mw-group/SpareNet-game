// The river as numbers: sound walks 340 metres a second, eight beats to drum, four to rest. Nothing here knows of pictures.
export const LONG = 1200, WIDE = 500, SOUND = 340, SOFT = 370, WIND = 15, BEATS = 8, CYCLE = 12, ROUNDS = 14, FULL = 4;
export type P = [number, number];
export interface Bank { x: number; y: 0 | 500; /** Lit beats, 1 to 8. */ on: number[]; /** Lit beats that are meant for a soft stroke. */ soft: number[] }
export interface Night { bpm: number; banks: Bank[]; /** Metres the boat is carried in a round, and where to (radians, 0 = east, y down). */ drift: number; way: number; wind: boolean; at: P }

const N = (bpm: number, banks: string, at: P, drift = 0, wind = false, way = 0): Night => ({ bpm, at, drift, wind, way, banks: banks.split(';').map((q) => { const [x, y, on, soft] = q.trim().split(/\s+/); return { x: +x, y: +y as 0 | 500, on: [...on, ...(soft ?? '')].map(Number), soft: [...(soft ?? '')].map(Number) }; }) });
/** The twenty-four nights: place of the bank, lit beats, beats for the soft stroke. `at` is one place where all agree. */
export const NIGHTS: Night[] = [
  N(100, '500 0 135', [510, 160]), N(100, '700 0 1345', [570, 150]), N(100, '620 0 1257', [880, 150]), N(90, '780 0 145', [280, 270]),
  N(100, '80 500 2467; 320 0 1356', [940, 280]), N(100, '1040 0 358; 280 500 136', [490, 360]), N(110, '780 500 1245; 940 0 2356', [210, 300]), N(90, '1080 0 2458; 780 500 1347', [910, 370]),
  N(100, '940 0 156', [1030, 120], 14), N(100, '180 0 12357; 1000 500 13457', [350, 240], 14, false, Math.PI), N(110, '720 500 146; 1080 0 368', [650, 340], 18), N(96, '240 500 1367; 900 500 1358', [250, 220], 20, false, 0.3),
  N(100, '620 0 246; 1100 500 135 8', [1000, 260]), N(110, '1180 0 1578; 400 0 1345 8', [150, 170]), N(100, '80 500 2458; 720 0 1257; 540 500 2368', [940, 200]), N(90, '580 0 256; 900 0 367; 300 500 145', [370, 340]),
  N(100, '200 0 1356; 520 500 2467', [250, 190], 0, true), N(110, '120 0 247; 1100 0 147 8', [910, 260], 0, true), N(100, '1000 0 1245; 600 0 2356; 180 0 4578', [960, 240], 10, true, Math.PI), N(96, '0 500 1356; 460 500 1347 8; 300 0 2458', [710, 320], 14),
  N(110, '880 500 378; 760 0 267; 360 500 156', [150, 130], 0, true), N(100, '520 0 23468; 640 500 12357; 0 500 24568', [800, 330], 6, true, Math.PI), N(120, '480 0 368; 340 500 147; 1100 500 146', [1100, 190], 16, false, Math.PI), N(100, '0 0 1246; 160 500 1358; 420 0 2478; 560 500 1367', [1090, 340], 12, true, Math.PI),
];
/** How far off the beat a sound may arrive, seconds; a little tighter every four nights. */
export const TOL = [0.11, 0.105, 0.098, 0.09, 0.084, 0.078];
export const tolOf = (n: number, mallet = 0): number => TOL[Math.min(5, Math.floor(n / 4))] * (1 + 0.12 * mallet);
export const beatOf = (n: Night): number => 60 / n.bpm;

/** Seconds until a stroke at `p` reaches `q`. With wind the whole ring is carried east while it grows. */
export function travel(p: P, q: P, wind: boolean): number {
  const dx = q[0] - p[0], dy = q[1] - p[1], w = wind ? WIND : 0, a = SOUND * SOUND - w * w, b = dx * w, c = dx * dx + dy * dy; return (-b + Math.sqrt(b * b + a * c)) / a;
}
/** Metres to a bank: what the soft stroke cannot pass. */
export const away = (p: P, b: Bank): number => Math.hypot(b.x - p[0], b.y - p[1]);
export type Heard = 'good' | 'early' | 'late' | 'dark' | 'rest';
/** Where in the round a moment lies: number of the round, nearest beat (0 to 11), seconds off it. */
export function place(t: number, beat: number): { round: number; beat: number; off: number } { const n = Math.round(t / beat); return { round: Math.floor(n / CYCLE), beat: ((n % CYCLE) + CYCLE) % CYCLE, off: t - n * beat }; }

/** One bank listening through a whole night. */
export class Ear {
  /** By round: which lamps were met, how many strokes were wrong. */ got: Record<number, { hit: Set<number>; bad: number }> = {};
  constructor(readonly bank: Bank, readonly beat: number, readonly tol: number) {}
  round(r: number): { hit: Set<number>; bad: number } { return (this.got[r] ??= { hit: new Set(), bad: 0 }); }
  /** A stroke arrives at time `t` (0 = first beat of round 0). */
  hear(t: number): { heard: Heard; beat: number; off: number; round: number } {
    const p = place(t, this.beat); if (p.beat >= BEATS) return { heard: 'rest', ...p }; const r = this.round(p.round), lit = this.bank.on.includes(p.beat + 1);
    if (lit && Math.abs(p.off) <= this.tol && !r.hit.has(p.beat)) { r.hit.add(p.beat); return { heard: 'good', ...p }; } r.bad++;
    if (lit && !r.hit.has(p.beat)) return { heard: p.off < 0 ? 'early' : 'late', ...p };
    // On a dark beat: said as early or late when the lit one it was meant for is the next or the last.
    const near = [1, -1].find((d) => this.bank.on.includes(p.beat + 1 + d) && !r.hit.has(p.beat + d)); return { heard: near === undefined ? 'dark' : Math.abs(p.off - near * this.beat) < this.beat * 0.75 ? (near > 0 ? 'early' : 'late') : 'dark', ...p };
  }
}
/** Three of four strokes right, over all banks together. */
export function share(ears: Ear[], round: number): number { let good = 0, all = 0; for (const e of ears) { const r = e.round(round); good += r.hit.size; all += e.bank.on.length + r.bad; } return good / Math.max(1, all); }
export const NEED = 0.75;

/** The strokes that would serve the banks best from `p`: moments in beats and whether soft, and what share they reach. */
export function plan(n: Night, p: P, tol: number): { strokes: { at: number; soft: boolean }[]; share: number; slack: number } {
  const beat = beatOf(n), D = n.banks.map((b) => travel(p, [b.x, b.y], n.wind) / beat), near = n.banks.map((b) => away(p, b) <= SOFT), want: { i: number; l: number; at: number }[] = []; n.banks.forEach((b, i) => { for (const l of b.on) want.push({ i, l: l - 1, at: l - 1 - D[i] }); });
  const left = new Set(want.map((_, i) => i)), strokes: { at: number; soft: boolean }[] = []; let good = 0, bad = 0, slack = 1; const all = want.length, T = tol / beat;
  const mod = (x: number): number => ((x % CYCLE) + CYCLE) % CYCLE;
  const test = (at: number, soft: boolean): { gain: number; hit: number[]; bad: number; off: number } => {
    const hit: number[] = []; let b = 0, off = 0; n.banks.forEach((bank, i) => { if (soft && !near[i]) return; const a = mod(at + D[i]), q = Math.round(a) % CYCLE, o = Math.abs(a - Math.round(a)); if (q >= BEATS) return; const w = want.findIndex((v, k) => left.has(k) && v.i === i && v.l === q); if (w >= 0 && o <= T) { hit.push(w); off = Math.max(off, o / T); } else b++; void bank; }); return { gain: hit.length - b * 0.8, hit, bad: b, off };
  };
  for (let guard = 0; guard < 24 && left.size; guard++) {
    let best: { at: number; soft: boolean; gain: number; hit: number[]; bad: number; off: number } | null = null;
    for (const k of left) for (const m of left) { const a = want[k].at, d = mod(want[m].at - a + CYCLE / 2) - CYCLE / 2; if (Math.abs(d) > 2 * T) continue; for (const soft of [false, true]) { const q = test(a + d / 2, soft); if (q.hit.length && (!best || q.gain - q.off * 0.1 > best.gain - best.off * 0.1)) best = { at: mod(a + d / 2), soft, ...q }; } }
    if (!best || best.gain <= 0) break; strokes.push({ at: best.at, soft: best.soft }); for (const h of best.hit) left.delete(h); good += best.hit.length; bad += best.bad; slack = Math.min(slack, 1 - best.off);
  }
  strokes.sort((a, b) => a.at - b.at); return { strokes, share: good / (all + bad), slack };
}
/** Every place on a grid of 20 metres where one drum can serve all banks. */
export function spots(n: Night, tol: number, step = 20, need = 0.999): { p: P; slack: number }[] { const out: { p: P; slack: number }[] = []; for (let x = 20; x < LONG; x += step) for (let y = 60; y <= 440; y += step) { const q = plan(n, [x, y], tol); if (q.share >= need) out.push({ p: [x, y], slack: q.slack }); } return out; }

// ───────── What wages buy ─────────
export type Tool = 'anchor' | 'oar' | 'float' | 'mallet';
export const TOOLS: Tool[] = ['anchor', 'oar', 'float', 'mallet'];
export const PRICE: Record<Tool, [number, number]> = { anchor: [35, 90], oar: [30, 80], float: [40, 100], mallet: [45, 110] };
export type Kit = Record<Tool, number>;
export const BARE: Kit = { anchor: 0, oar: 0, float: 0, mallet: 0 };
export const HOLD = [1, 0.55, 0.3], PAINTS = 16, PAINT = 10;
/** Coins for a night: more for every round before the twelfth. */
export const wages = (rounds: number): number => 16 + 2 * Math.max(0, 12 - rounds);
export const LOST = 8;

// ───────── A night of one's own ─────────
export interface Own { bpm: number; banks: { x: number; y: 0 | 500; on: number[] }[] }
export const ownNight = (o: Own): Night => ({ bpm: o.bpm, drift: 0, way: 0, wind: false, at: [600, 250], banks: o.banks.map((b) => ({ x: b.x, y: b.y, on: b.on, soft: [] })) });
const ABC = '0123456789abcdefghijklmnopqrstuvwxyz', two = (n: number): string => ABC[Math.floor(n / 36)] + ABC[n % 36], sum = (s: string): string => two([...s].reduce((a, c, i) => (a + (ABC.indexOf(c) + 1) * (i * 5 + 7)) % 1296, 3));
/** Letters for a friend: tempo, banks, and where one's own boat lay and how many rounds it took. */
export function pack(o: Own, best: { x: number; y: number; r: number } | null): string { const s = ABC[(o.bpm - 80) / 5] + ABC[o.banks.length] + o.banks.map((b) => two(b.x / 20 + (b.y ? 100 : 0)) + two(b.on.reduce((a, l) => a | (1 << (l - 1)), 0))).join('') + (best ? two(Math.round(best.x / 10)) + two(Math.round(best.y / 10)) + ABC[best.r] : ''); return s + sum(s); }
export function unpack(text: string): { own: Own; best: { x: number; y: number; r: number } | null } | null {
  const s = text.trim().toLowerCase().replace(/[^0-9a-z]/g, ''), body = s.slice(0, -2); if (s.length < 8 || sum(body) !== s.slice(-2)) return null; const v = [...body].map((c) => ABC.indexOf(c)), n = v[1], d = (i: number): number => v[i] * 36 + v[i + 1]; if (n < 1 || n > 4 || v[0] > 10 || (v.length !== 2 + n * 4 && v.length !== 7 + n * 4)) return null; const banks: Own['banks'] = [];
  for (let i = 0; i < n; i++) { const a = d(2 + i * 4), m = d(4 + i * 4), x = (a % 100) * 20; if (x > LONG || m < 1 || m > 255) return null; banks.push({ x, y: a >= 100 ? 500 : 0, on: [1, 2, 3, 4, 5, 6, 7, 8].filter((l) => m & (1 << (l - 1))) }); }
  const e = 2 + n * 4; return { own: { bpm: 80 + v[0] * 5, banks }, best: v.length > e ? { x: d(e) * 10, y: d(e + 2) * 10, r: v[e + 4] } : null };
}

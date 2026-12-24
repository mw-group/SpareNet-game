// The rules without a picture: one foot stands, the other swings; pressing puts it down. All lengths in squares, all times in seconds.

export const W = 11, H = 17, SPIN = (150 / 180) * Math.PI, SHORT = 2, LONG = 3.2, TAP = 0.15, GROW = 2, TRIP = 0.6, MUD = 1.6;
export interface Land { map: readonly string[]; bugs: [number, number][]; drops: [number, number][]; start: [number, number]; fin: [number, number]; /** Bits: beetles first, then ink, then the key. */ key: number; need: number }
export function parse(map: readonly string[]): Land {
  const L: Land = { map, bugs: [], drops: [], start: [0, 0], fin: [0, 0], key: 0, need: 0 };
  map.forEach((row, y) => [...row].forEach((c, x) => { if (c === 'b') L.bugs.push([x, y]); if (c === 'o') L.drops.push([x, y]); if (c === 'S') L.start = [x, y]; if (c === 'F') L.fin = [x, y]; })); L.key = 1 << (L.bugs.length + L.drops.length); L.need = map.some((l) => l.includes('k')) ? L.key * 2 - 1 : L.key - 1; return L;
}
/** What lies at a place. A wall that reaches the edge goes on outside, so that nobody swings round its end. */
export const at = (L: Land, x: number, y: number): string => { const i = Math.round(x), j = Math.round(y); if (j < 0 || j >= H) return '~'; if (i >= 0 && i < W) return L.map[j][i]; const c = L.map[j][i < 0 ? 0 : W - 1]; return c === '#' || c === 'D' ? c : '~'; };
const shut = (L: Land, c: string, got: number): boolean => c === '#' || (c === 'D' && !(got & L.key));
const firm = (L: Land, c: string, got: number): boolean => c !== '~' && !shut(L, c, got);
/** The ground on which a foot at x, y stands, or '' when it stands in the water. `sole`: how far beside the ground still counts. */
export function under(L: Land, x: number, y: number, got: number, sole = 0): string {
  const c = at(L, x, y); if (shut(L, c, got)) return ''; if (c !== '~') return c; if (!sole) return ''; const i = Math.round(x), j = Math.round(y); let best = '', far = sole + 1e-6;
  for (let b = j - 1; b <= j + 1; b++) for (let a = i - 1; a <= i + 1; a++) { const q = at(L, a, b); if (!firm(L, q, got)) continue; const d = Math.hypot(Math.max(0, Math.abs(x - a) - 0.5), Math.max(0, Math.abs(y - b) - 0.5)); if (d <= far) { far = d; best = q; } } return best;
}
/** What is collected after a foot came down at x, y; null when that is a slip. */
export function plant(L: Land, x: number, y: number, got: number, sole = 0): number | null {
  const c = under(L, x, y, got, sole); if (!c) return null; for (let k = 0; k < L.bugs.length; k++) if (!((got >> k) & 1) && Math.hypot(L.bugs[k][0] - x, L.bugs[k][1] - y) < 0.7) return null;
  let m = got; L.drops.forEach((b, k) => { if (Math.hypot(b[0] - x, b[1] - y) < 0.75) m |= 1 << (L.bugs.length + k); }); if (c === 'k') m |= L.key; return m;
}
export const home = (L: Land, x: number, y: number, got: number): boolean => Math.hypot(L.fin[0] - x, L.fin[1] - y) < 1 && (got & L.need) === L.need;

export type Event = 'down' | 'ripple' | 'step' | 'slip' | 'lift' | 'wall' | 'bug' | 'ink' | 'key' | 'home' | 'sink' | 'ready';
/** One map being walked. The hand calls press and release, the clock calls tick; `say` hears what happens. */
export class Walk {
  /** The standing foot, and the angle, length and turning of the swinging one. */
  px: number; py: number; a = 0; r = SHORT; d = 1; x: number; y: number; got = 0; steps = 0; time = 0; slips = 0; state: 'spin' | 'press' | 'long' | 'trip' | 'home' = 'spin'; wait = 0; mud = 0; private lead = 0; private from = SHORT; private since = 9; private good: number | null = null; prints: [number, number][] = []; readonly L: Land; readonly sole: number; private say: (e: Event, x: number, y: number) => void;
  constructor(L: Land, sole: number, say: (e: Event, x: number, y: number) => void = () => undefined) { this.L = L; this.sole = sole; this.say = say; [this.px, this.py] = L.start; this.x = this.px + SHORT; this.y = this.py; this.prints.push([this.px, this.py]); }
  press(): void { if (this.state !== 'spin') return; this.good = plant(this.L, this.x, this.y, this.got, this.sole); this.state = 'press'; this.wait = 0; this.say(this.good === null ? 'ripple' : 'down', this.x, this.y); }
  release(): void { if (this.state === 'press') { this.land(this.good, this.wait); return; } if (this.state === 'long') this.land(plant(this.L, this.x, this.y, this.got, this.sole), 0); }
  private land(m: number | null, late: number): void {
    if (m === null) { this.slip('slip'); return; } const L = this.L, was = this.got; this.got = m; this.steps++; L.drops.forEach((q, k) => { if ((m & ~was) >> (L.bugs.length + k) & 1) this.say('ink', q[0], q[1]); }); if (m & ~was & L.key) this.say('key', this.x, this.y);
    const ox = this.px, oy = this.py; this.px = this.x; this.py = this.y; this.x = ox; this.y = oy; this.a = Math.atan2(oy - this.py, ox - this.px); this.r = this.from = Math.hypot(ox - this.px, oy - this.py); this.since = 0; this.mud = 0; this.prints.push([this.px, this.py]); this.say('step', this.px, this.py);
    if (home(L, this.px, this.py, m)) { this.state = 'home'; this.say('home', this.px, this.py); return; } this.state = 'spin'; this.lead = late; if (this.r < 0.5) { this.r = SHORT; this.from = SHORT; this.x = this.px + SHORT; this.y = this.py; this.a = 0; }
  }
  private slip(e: Event): void { this.slips++; this.state = 'trip'; this.wait = 0; this.mud = 0; this.from = this.r; this.since = 0; this.say(e, this.x, this.y); }
  tick(dt: number): void {
    if (this.state === 'home') return; this.time += dt; if (this.state === 'trip') { if ((this.wait += dt) >= TRIP) { this.state = 'spin'; this.lead = this.wait - TRIP; this.say('ready', this.px, this.py); } return; }
    if (at(this.L, this.px, this.py) === 'm' && (this.mud += dt) > MUD) { this.slip('sink'); return; }
    if (this.state === 'press') { if ((this.wait += dt) > TAP) { this.state = 'long'; this.say('lift', this.x, this.y); dt = this.wait - TAP; } else return; }
    // What passed while the finger was still down is made up for within three frames.
    if (this.lead > 0) { const q = Math.min(this.lead, Math.max(TAP / 3, dt)); this.lead -= q; dt += q; } this.turn(dt);
  }
  private turn(dt: number): void {
    const L = this.L; for (let left = dt; left > 1e-9;) { const h = Math.min(1 / 120, left); left -= h; this.since += h; const r = this.state === 'long' ? Math.min(LONG, Math.max(this.r, SHORT) + GROW * h) : Math.max(SHORT, this.from - (this.from - SHORT) * Math.min(1, this.since / 0.3)), free = (a: number, l: number): boolean => !shut(L, at(L, this.px + Math.cos(a) * l, this.py + Math.sin(a) * l), this.got);
      let a = this.a + this.d * SPIN * h, l = this.state !== 'long' && this.from < SHORT ? SHORT : r; if (!free(a, l)) { this.d = -this.d; this.say('wall', this.x, this.y); a = this.a + this.d * SPIN * h; if (!free(a, l)) { a = this.a; if (!free(a, l)) { l = this.r; if (this.state !== 'long') this.from = this.r; if (!free(a, l)) l = Math.hypot(this.x - this.px, this.y - this.py); } } }
      this.a = a; this.r = l; this.x = this.px + Math.cos(a) * l; this.y = this.py + Math.sin(a) * l; L.bugs.forEach((b, k) => { if (!((this.got >> k) & 1) && Math.hypot(b[0] - this.x, b[1] - this.y) < 0.7) { this.got |= 1 << k; this.say('bug', b[0], b[1]); } }); }
  }
}

// ───────── The shop, the pay, the stamps ─────────
export const SOLE = [0, 0.06, 0.12, 0.18, 0.24], SOLE_PRICE = [60, 150, 300, 480], PANTS_PRICE = [110, 360], SLIPS = 3;
export const pay = (road: number, won: boolean, again: boolean): number => Math.floor((won ? 20 + 5 * road : 5 + road) / (again && won ? 2 : 1));

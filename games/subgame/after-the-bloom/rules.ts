// A year on the flower road without any drawing. One turn is five days; a year has 36 of them, from early March to the end of August and on to the first snow.
// Every decision is a small piece of data: go to a field, take so much honey, divide the hives, part or join, let five days pass.

export type Field = 'rape' | 'vetch' | 'orange' | 'locust' | 'meadow' | 'jujube' | 'alfalfa' | 'sun' | 'linden' | 'buck' | 'heath' | 'salt' | 'mine';
export interface Place { id: Field; km: number; from: number; to: number; yield: number; price: number; cap: number }
const p = (id: Field, km: number, from: number, to: number, yields: number, price: number, cap: number): Place => ({ id, km, from, to, yield: yields, price, cap });
export const PLACES: Place[] = [p('rape', 0, 1, 6, 0.9, 8, 60), p('vetch', 90, 4, 8, 0.8, 12, 40), p('orange', 160, 6, 9, 1, 16, 30), p('locust', 330, 10, 13, 1.5, 20, 45), p('meadow', 420, 9, 28, 0.45, 14, 25), p('jujube', 520, 13, 17, 0.9, 18, 40), p('alfalfa', 640, 16, 23, 0.8, 9, 90), p('sun', 700, 22, 27, 0.8, 10, 80), p('linden', 760, 20, 23, 1.4, 26, 35), p('buck', 860, 26, 31, 0.9, 15, 60), p('heath', 980, 30, 35, 0.75, 28, 40), p('salt', 1080, 34, 36, 0.6, 24, 30)];
export const FIELDS: Field[] = PLACES.map((q) => q.id);
export const TURNS = 36;
/** What can be sown on one's own land: two of these. */
export type Seed = 'willow' | 'clover' | 'phacelia' | 'aster';
export const SEEDS: Record<Seed, [number, number]> = { willow: [2, 5], clover: [10, 14], phacelia: [18, 22], aster: [28, 32] };
/** Where the land lies: between meadow and jujube, or beyond the heath. */
export const LANDS = [470, 1030];

export type Gear = 'box2' | 'spin' | 'truck' | 'tarp' | 'phone' | 'box3' | 'motor' | 'trailer' | 'queen';
export const GEARS: { id: Gear; price: number }[] = [{ id: 'box2', price: 200 }, { id: 'spin', price: 400 }, { id: 'truck', price: 650 }, { id: 'tarp', price: 900 }, { id: 'phone', price: 1300 }, { id: 'box3', price: 1900 }, { id: 'motor', price: 2800 }, { id: 'trailer', price: 4000 }, { id: 'queen', price: 5500 }];
export const LOANS = [1000, 2200, 3600, 4800, 5600, 9500];
export const MOST = [16, 22, 31, 43, 50, 50, 56];
export const FLOW = 4.2, EAT = 0.9, STORE = 11, LOOSE = 0.55, JAR = 0.9, COMB = 30, CROWD = 1, READY = 0.62;

export type Sky = 'clear' | 'cloud' | 'rain';
export const hash = (...n: number[]): number => { let h = 2166136261; for (const v of n) { h = Math.imul(h ^ (v | 0), 16777619); h ^= h >>> 13; h = Math.imul(h, 1540483477); h ^= h >>> 15; } return (h >>> 0) / 4294967296; };
/** The setting of a year: how many years since the start, which of the six it is, and for free play another order of the fields. */
export interface World { year: number; stage: number; order?: number[]; land?: { km: number; seeds: Seed[] }; free?: boolean }
export const skyOf = (w: World, t: number): Sky => { const v = hash(w.year, t, 77); if (t <= 3 && w.year === 1) return 'clear'; return v < 0.6 ? 'clear' : v < 0.85 ? 'cloud' : 'rain'; };
/** The fields as they are this year: every one blooms a turn sooner or later, and each of the six years has its own story. */
export function placesOf(w: World): Place[] {
  const l = PLACES.map((q, k) => {
    const v = hash(w.year, k, 5), shift = w.year === 1 ? 0 : v < 0.3 ? -1 : v > 0.7 ? 1 : 0, r = { ...q, from: Math.max(1, q.from + shift), to: Math.min(TURNS, q.to + shift) }; if (w.order) { r.km = PLACES[w.order[k]].km; return r; } if (w.free) return r;
    if (w.stage === 2 && q.id === 'orange') { r.from = 90; r.to = 91; } if (w.stage === 3 && q.id === 'alfalfa') r.to = r.from + 4; if (w.stage === 5) { r.from = Math.max(1, r.from - 1); r.to -= 1; } if (w.stage === 6 && q.id === 'linden') r.yield *= 1.2; if (w.stage === 6 && q.id === 'heath') { r.from = Math.min(33, r.from + 1); r.to = Math.min(TURNS, r.to + 1); } return r;
  });
  if (w.land) l.push(p('mine', w.land.km, 1, TURNS, 1, 22, 50)); return l;
}
/** How full a field stands, 0 to 1. */
export function bloom(q: Place, t: number, w: World): number {
  if (q.id === 'mine') { let best = 0; for (const k of w.land?.seeds ?? []) { const [a, b] = SEEDS[k]; if (t >= a && t <= b) best = Math.max(best, Math.sin((Math.PI * (t - a + 0.5)) / (b - a + 1))); } return best; }
  if (t < q.from || t > q.to) return 0; const u = Math.sin((Math.PI * (t - q.from + 0.5)) / (q.to - q.from + 1)); return q.id === 'meadow' ? Math.sqrt(u) : Math.max(0.15, u);
}
/** What can be seen of a field: nothing, buds, opening, full, fading, over. */
export type Look = 0 | 1 | 2 | 3 | 4 | 5;
export function lookOf(q: Place, t: number, w: World): Look {
  const b = bloom(q, t, w), n = bloom(q, t + 1, w); if (b <= 0) { if (q.id === 'mine') return n > 0 || bloom(q, t + 2, w) > 0 ? 1 : 0; return t > q.to ? 5 : t >= q.from - 2 ? 1 : 0; } if (b > 0.72) return 3; return n >= b ? 2 : 4;
}
export const span = (w: World, a: Place, b: Place): number => { let d = Math.abs(a.km - b.km); if (w.stage === 4 && !w.free && !w.order && Math.min(a.km, b.km) <= 330 && Math.max(a.km, b.km) >= 420) d += 150; return d; };
/** 0 = over night, else whole turns on the road. */
export const turnsFor = (km: number): number => (km <= 300 ? 0 : km <= 700 ? 1 : 2);

export interface Layer { f: Field; kg: number }
/** A truck with its hives. Honey is counted per hive, the newest on top. */
export interface Van { boxes: number; s: number; honey: Layer[]; at: Field; to: Field | null; left: number; night: boolean; /** The turn of the last division. */ split: number; lent?: boolean }
export interface Order { kinds: Field[]; kg: number; got: number[]; done: boolean }
export interface Year { w: World; t: number; vans: Van[]; money: number; gears: Gear[]; earned: number; /** Turns seen in bloom, by field: [first, last]. */ seen: Partial<Record<Field, [number, number]>>; orders: Order[]; jars: Field[]; fuel: number; start: number }
export const held = (v: Van): number => v.honey.reduce((a, q) => a + q.kg, 0);
export const roomOf = (g: Gear[]): number => (g.includes('box3') ? 38 : g.includes('box2') ? 28 : 18);
export const loadOf = (g: Gear[]): number => (g.includes('trailer') ? 48 : g.includes('truck') ? 28 : 16);
export const spinOf = (g: Gear[]): number => (g.includes('motor') ? 220 : g.includes('spin') ? 130 : 70);
export const trips = (g: Gear[], boxes: number): number => Math.ceil(boxes / loadOf(g));
export const fuelFor = (g: Gear[], boxes: number, km: number): number => Math.round(km * 0.16 * trips(g, boxes) + 15);
export const total = (y: Year): number => y.vans.reduce((a, v) => a + v.boxes, 0);
export const placeOf = (y: Year, id: Field): Place => placesOf(y.w).find((q) => q.id === id)!;

export function newYear(w: World, boxes: number, money: number, gears: Gear[], s = 0.5): Year {
  const from: Field = w.order ? PLACES[w.order.indexOf(0)].id : 'rape', orders: Order[] = [];
  if (w.stage >= 4 || w.free) { const pool = [...FIELDS]; for (let k = 0; k < 3; k++) { const kinds: Field[] = []; while (kinds.length < 3) { const f = pool[Math.floor(hash(w.year, k, kinds.length, pool.length, 9) * pool.length)]; if (!kinds.includes(f)) kinds.push(f); pool.splice(pool.indexOf(f), 1); if (!pool.length) break; } orders.push({ kinds, kg: 20 + 10 * k + 5 * Math.min(4, w.stage - 4), got: kinds.map(() => 0), done: false }); } }
  return { w, t: 1, vans: [{ boxes, s, honey: [{ f: from, kg: 5 }], at: from, to: null, left: 0, night: false, split: 0 }], money, gears: [...gears], earned: 0, seen: {}, orders, jars: [], fuel: 0, start: boxes };
}
export type Told = { what: 'moved' | 'arrived' | 'full' | 'hungry' | 'order' | 'end' | 'first'; f?: Field; van?: number };

/** Leaves for another field. Near ones are reached the same night. */
export function go(y: Year, k: number, to: Field): boolean {
  const v = y.vans[k]; if (v.left > 0 || v.at === to) return false; const km = span(y.w, placeOf(y, v.at), placeOf(y, to)), cost = fuelFor(y.gears, v.boxes, km), n = turnsFor(km); y.money -= cost; y.fuel += cost;
  if (n === 0) { v.at = to; v.night = true; v.to = null; } else { v.to = to; v.left = n; v.night = false; } return true;
}
/** Takes honey from the top of every hive; returns what it brought. */
export function take(y: Year, k: number, perBox: number): { kg: number; pay: number; kinds: Field[] } {
  const v = y.vans[k]; let want = Math.min(perBox, held(v), spinOf(y.gears) / v.boxes), kg = 0, pay = 0; const kinds: Field[] = [];
  while (want > 1e-6 && v.honey.length) { const top = v.honey[v.honey.length - 1], q = Math.min(want, top.kg), m = q * v.boxes, price = PLACES.find((z) => z.id === top.f)?.price ?? 22; top.kg -= q; want -= q; kg += m; if (top.kg < 1e-6) v.honey.pop(); if (!kinds.includes(top.f)) kinds.push(top.f); let rest = m; for (const o of y.orders) { const i = o.kinds.indexOf(top.f); if (o.done || i < 0) continue; const g = Math.min(rest, o.kg - o.got[i]); if (g <= 0) continue; o.got[i] += g; rest -= g; } pay += rest * price * LOOSE; }
  for (const o of y.orders) if (!o.done && o.got.every((g) => g >= o.kg - 1e-6)) { o.done = true; pay += o.kinds.reduce((a, f) => a + (PLACES.find((z) => z.id === f)?.price ?? 22), 0) * o.kg * JAR * 1.15; }
  for (const f of kinds) if (!y.jars.includes(f)) y.jars.push(f); y.money += pay; y.earned += pay; return { kg, pay, kinds };
}
export const SPLITS = [9, 15, 21];
export const windowOf = (t: number): number => SPLITS.find((q) => t >= q && t <= q + 1) ?? 0;
export function splitMost(y: Year, k: number): number {
  const v = y.vans[k], u = windowOf(y.t); if (!u || v.left > 0 || v.s < READY || v.split === u) return 0; const cap = MOST[Math.min(6, y.w.stage - 1)]; return Math.max(0, Math.min(cap - total(y), Math.floor(v.boxes * (y.gears.includes('queen') ? 0.52 : 0.35)), Math.floor(y.money / COMB)));
}
export function divide(y: Year, k: number): number { const n = splitMost(y, k), v = y.vans[k]; if (n < 1) return 0; const old = v.boxes; v.boxes += n; for (const q of v.honey) q.kg *= old / v.boxes; v.s *= 1 - 0.22 * Math.min(1, n / (old * 0.35)); v.split = windowOf(y.t); y.money -= n * COMB; return n; }
export const vansMost = (w: World): number => (w.free ? 2 : w.stage >= 6 ? 3 : w.stage >= 4 ? 2 : 1);
export function part(y: Year, k: number, boxes: number): boolean { const v = y.vans[k]; if (y.vans.length >= vansMost(y.w) || v.left > 0 || boxes < 4 || v.boxes - boxes < 4) return false; v.boxes -= boxes; y.vans.splice(k + 1, 0, { ...v, boxes, honey: v.honey.map((q) => ({ ...q })) }); return true; }
export function joinUp(y: Year, k: number): boolean {
  const v = y.vans[k], o = y.vans.findIndex((q, i) => i !== k && !q.left && !v.left && q.at === v.at); if (o < 0) return false; const b = y.vans[o], n = v.boxes + b.boxes, all: Layer[] = []; for (const [q, m] of [[v, v.boxes], [b, b.boxes]] as [Van, number][]) for (const l of q.honey) { const e = all.find((z) => z.f === l.f); if (e) e.kg += (l.kg * m) / n; else all.push({ f: l.f, kg: (l.kg * m) / n }); } v.s = (v.s * v.boxes + b.s * b.boxes) / n; v.boxes = n; v.honey = all; v.split = Math.max(v.split, b.split); v.night = v.night || b.night; y.vans.splice(o, 1); return true;
}
/** What one hive would bring in this turn, before it eats. */
export function flow(y: Year, k: number, t = y.t): number {
  const v = y.vans[k]; if (v.left > 0) return 0; const q = placeOf(y, v.at), here = y.vans.reduce((a, z) => a + (!z.left && z.at === v.at ? z.boxes : 0), 0), sky = skyOf(y.w, t); let w = sky === 'clear' ? 1 : sky === 'cloud' ? 0.65 : q.id === 'locust' ? 0.1 : 0.3; if (sky !== 'clear' && y.gears.includes('tarp')) w += (1 - w) * 0.35; return FLOW * v.s * bloom(q, t, y.w) * q.yield * w * Math.min(1, q.cap / here) * (v.night ? 0.5 : 1);
}
export function pass(y: Year): Told[] {
  const news: Told[] = [], room = roomOf(y.gears);
  y.vans.forEach((v, k) => {
    const b = v.left > 0 ? 0 : bloom(placeOf(y, v.at), y.t, y.w), got = flow(y, k), before = held(v); let kg = got - EAT * v.s; if (b > 0) { const e = y.seen[v.at]; if (!e) { y.seen[v.at] = [y.t, y.t]; news.push({ what: 'first', f: v.at, van: k }); } else y.seen[v.at] = [Math.min(e[0], y.t), Math.max(e[1], y.t)]; }
    if (kg > 0) { kg = Math.min(kg, room - before); const top = v.honey[v.honey.length - 1]; if (kg > 0) { if (top?.f === v.at) top.kg += kg; else v.honey.push({ f: v.at, kg }); } if (before < room - 0.01 && before + kg >= room - 0.01) news.push({ what: 'full', van: k }); } else { let need = -kg; while (need > 1e-6 && v.honey.length) { const top = v.honey[v.honey.length - 1], q = Math.min(need, top.kg); top.kg -= q; need -= q; if (top.kg < 1e-6) v.honey.pop(); } if (need > 1e-3) { v.s = Math.max(0.12, v.s - 0.1); news.push({ what: 'hungry', van: k }); } }
    v.s = Math.max(0.1, Math.min(1, v.s + 0.17 * v.s * (1 - v.s) * (b > 0.1 ? (v.at === 'vetch' ? 1.7 : 1) : 0.25) * (v.night ? 0.6 : 1) - 0.012)); v.night = false; if (v.left > 0 && --v.left === 0) { v.at = v.to!; v.to = null; news.push({ what: 'arrived', f: v.at, van: k }); }
  });
  y.t++; if (y.t > TURNS) news.push({ what: 'end' }); return news;
}
/** Winter: how many hives are still humming in spring. */
export function winter(y: Year): { before: number; after: number; store: number } { let before = 0, after = 0, kg = 0; for (const v of y.vans) { before += v.boxes; kg += held(v) * v.boxes; after += v.boxes * (0.55 + 0.45 * Math.min(1, held(v) / STORE)); } for (const o of y.orders) if (!o.done) o.got.forEach((g, i) => { const m = g * (PLACES.find((z) => z.id === o.kinds[i])?.price ?? 22) * LOOSE; y.money += m; y.earned += m; o.got[i] = 0; }); return { before, after: Math.max(8, Math.round(after)), store: kg / before }; }

// ───────── Computer travellers, for the checking script ─────────
export interface Mind { ahead: number; blur: number; keep: number; /** What growing bees are worth to him. */ grow: number; /** How full he lets the hives get. */ full: number }
/** The best next field for a van, seen some turns ahead with a blurred calendar. Null = stay. */
export function plan(y: Year, k: number, m: Mind): Field | null {
  const v = y.vans[k], l = placesOf(y.w), end = Math.min(TURNS, y.t + m.ahead), blur = l.map((q, i) => (lookOf(q, y.t, y.w) ? 0 : Math.round((hash(y.w.year, i, 41) - 0.5) * 2 * m.blur))), memo = new Map<number, [number, number]>(), others = y.vans.filter((_, i) => i !== k);
  const gain = (i: number, t: number): number => { const q = l[i], here = v.boxes + others.reduce((a, z) => a + ((z.to ?? z.at) === q.id ? z.boxes : 0), 0); return FLOW * Math.min(1, v.s + 0.02 * (t - y.t)) * bloom(q, t - blur[i], y.w) * q.yield * (t <= y.t + 1 ? (skyOf(y.w, t) === 'clear' ? 1 : skyOf(y.w, t) === 'cloud' ? 0.65 : 0.3) : 0.82) * Math.min(1, q.cap / here) * q.price * LOOSE + (bloom(q, t - blur[i], y.w) > 0.1 ? m.grow * (t < 9 ? 1 : t < 15 ? 0.5 : 0.15) * (q.id === 'vetch' ? 1.7 : 1) : 0); };
  const best = (i: number, t: number): [number, number] => { if (t > end) return [0, i]; const key = t * 20 + i, c = memo.get(key); if (c) return c; let r: [number, number] = [gain(i, t) + best(i, t + 1)[0], i]; memo.set(key, r); for (let j = 0; j < l.length; j++) { if (j === i) continue; const km = span(y.w, l[i], l[j]), n = turnsFor(km); if (t + n > end) continue; const u = (n ? 0 : gain(j, t) * 0.5) + best(j, t + Math.max(1, n))[0] - fuelFor(y.gears, v.boxes, km) / v.boxes; if (u > r[0] + 1e-6) r = [u, j]; } memo.set(key, r); return r; };
  for (let t = end; t > y.t; t--) for (let i = 0; i < l.length; i++) best(i, t); const i0 = l.findIndex((q) => q.id === v.at), r = best(i0, y.t); return r[1] === i0 ? null : l[r[1]].id;
}
/** One traveller's turn: go, take honey, divide. */
export function act(y: Year, m: Mind): void {
  if (y.vans.length < Math.min(2, vansMost(y.w)) && total(y) > 30) part(y, 0, Math.floor(y.vans[0].boxes / 2));
  y.vans.forEach((v, k) => { if (v.left > 0) return; const to = plan(y, k, m), late = y.t >= 27, room = roomOf(y.gears), keep = late ? m.keep : 3.5; if (to || held(v) > room * m.full || y.t === TURNS) { const n = held(v) - keep; if (n > 0.5) take(y, k, n); } if (splitMost(y, k) > 0 && y.money > 150) divide(y, k); if (to) go(y, k, to); });
}

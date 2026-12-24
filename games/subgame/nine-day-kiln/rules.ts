// The kiln without any drawing: heat, ash and closeness of every place, the seventeen colours, prices, orders, themes.
// There is no chance in here. The same pots in the same places with the same nine days give the same colours, always.

export type Fire = 'pine' | 'hard' | 'shut' | 'rest';
export const FIRES: Fire[] = ['pine', 'hard', 'shut', 'rest'];
export const FIRE: Record<Fire, { heat: number; ash: number; cost: number }> = { pine: { heat: 10, ash: 1.2, cost: 4 }, hard: { heat: 18, ash: 0.3, cost: 6 }, shut: { heat: -2, ash: 0.1, cost: 0 }, rest: { heat: -12, ash: 0, cost: 0 } };
export type Glaze = 'bare' | 'wood' | 'iron' | 'stone';
export const GLAZES: Glaze[] = ['bare', 'wood', 'iron', 'stone'];
export type Shape = 'cup' | 'bowl' | 'vase' | 'jar' | 'gift';
export const PRICE: Record<Shape, number> = { cup: 8, bowl: 11, vase: 17, jar: 26, gift: 0 };
export interface Tone { id: string; glaze: Glaze; low: number; high: number; ash?: [number, number]; close?: [number, number]; worth: number }
const ANY: [number, number] = [0, 99];
export const TONES: Tone[] = [
  { id: 'plain', glaze: 'bare', low: 1150, high: 1300, ash: [0, 1.5], worth: 1 }, { id: 'peach', glaze: 'bare', low: 1190, high: 1300, ash: [1.5, 4], worth: 1.6 }, { id: 'bark', glaze: 'bare', low: 1190, high: 1300, ash: [4, 6], worth: 2.2 }, { id: 'jade', glaze: 'bare', low: 1235, high: 1300, ash: [6, 99], worth: 4 },
  { id: 'milk', glaze: 'wood', low: 1150, high: 1190, worth: 1.1 }, { id: 'honey', glaze: 'wood', low: 1190, high: 1300, close: [0, 1.5], worth: 1.4 }, { id: 'green', glaze: 'wood', low: 1190, high: 1230, close: [1.5, 99], worth: 2 }, { id: 'water', glaze: 'wood', low: 1230, high: 1300, close: [1.5, 99], worth: 3.2 },
  { id: 'tea', glaze: 'iron', low: 1150, high: 1200, worth: 1.2 }, { id: 'oil', glaze: 'iron', low: 1225, high: 1255, close: [2, 99], worth: 4.5 }, { id: 'black', glaze: 'iron', low: 1200, high: 1255, worth: 1.7 }, { id: 'persimmon', glaze: 'iron', low: 1255, high: 1300, close: [0, 1.5], worth: 2.8 }, { id: 'rust', glaze: 'iron', low: 1255, high: 1300, close: [1.5, 99], worth: 2 },
  { id: 'shell', glaze: 'stone', low: 1150, high: 1190, worth: 1.2 }, { id: 'blush', glaze: 'stone', low: 1190, high: 1220, ash: [0, 3], close: [0, 1], worth: 2.6 }, { id: 'snow', glaze: 'stone', low: 1220, high: 1300, close: [0, 2.5], worth: 1.9 }, { id: 'mist', glaze: 'stone', low: 1225, high: 1300, close: [2.5, 99], worth: 5 },
];
export const TONE = Object.fromEntries(TONES.map((t) => [t.id, t])) as Record<string, Tone>;
/** What else can become of a pot: too cold, too hot, no name for it, cracked. */
export const OTHER: Record<string, number> = { raw: 0.2, slump: 0.1, nameless: 0.8, crack: 0.1 };
export const worthOf = (tone: string): number => TONE[tone]?.worth ?? OTHER[tone];

export interface Kiln { cols: number; rows: number; brick: boolean }
export interface Pot { shape: Shape; glaze: Glaze }
/** Places are numbered column by column: place = col × 3 + row, row 0 is the floor. */
export type Load = Record<number, Pot>;
export const at = (c: number, r: number): number => c * 3 + r;
export const colOf = (p: number): number => Math.floor(p / 3);
export const rowOf = (p: number): number => p % 3;
export interface Air { heat: number; ash: number; close: number }
export interface Baked extends Pot { place: number; tone: string; air: Air; hint: Hint | null }
/** So little was missing: which way, how much, and what it would have been. */
export interface Hint { what: 'hotter' | 'cooler' | 'ashier' | 'cleaner' | 'closer' | 'airier'; by: number; tone: string }

const round1 = (v: number): number => Math.round(v * 10) / 10;
export function airOf(k: Kiln, days: Fire[], place: number, load: Load = {}): Air {
  const c = colOf(place), r = rowOf(place), sum = (f: (d: Fire, i: number) => number): number => days.reduce((a, d, i) => a + f(d, i), 0);
  const heat = 1150 + sum((d) => FIRE[d].heat) - 22 * c + 14 * r + (k.brick ? 10 : 0);
  const before = c > 0 && [load[at(c - 1, r)], r > 0 ? load[at(c - 1, r - 1)] : undefined].some((p, i) => p?.shape === 'jar' && (i === 0 || true));
  const ash = Math.max(0, sum((d) => FIRE[d].ash) - 1.2 * c - (r === 2 ? 1 : 0) - (before ? 2 : 0));
  const close = Math.max(0, sum((d, i) => (d === 'shut' && i >= 4 ? 1 : 0)) - 0.3 * Math.abs(c - 2));
  return { heat, ash: round1(ash), close: round1(close) };
}
const inside = (t: Tone, a: Air): boolean => a.heat >= t.low && a.heat < t.high && a.ash >= (t.ash ?? ANY)[0] && a.ash < (t.ash ?? ANY)[1] && a.close >= (t.close ?? ANY)[0] && a.close < (t.close ?? ANY)[1];
export function toneOf(glaze: Glaze, a: Air): string {
  if (a.heat < 1150) return 'raw'; if (a.heat >= 1300) return 'slump';
  return TONES.find((t) => t.glaze === glaze && inside(t, a))?.id ?? 'nameless';
}
export function hintOf(glaze: Glaze, a: Air): Hint | null {
  const now = toneOf(glaze, a), list: [number, Hint][] = [];
  const probe = (key: keyof Air, step: number, most: number, up: Hint['what'], down: Hint['what']): void => { for (const s of [1, -1]) for (let v = step; v <= most + 1e-9; v += step) { const b = { ...a, [key]: round1(a[key] + s * v) }; if (b[key] < 0) break; const t = toneOf(glaze, b); if (t !== now) { if (TONE[t]) list.push([v / most, { what: s > 0 ? up : down, by: round1(v), tone: t }]); break; } } };
  probe('heat', 1, 8, 'hotter', 'cooler'); probe('ash', 0.1, 0.6, 'ashier', 'cleaner'); probe('close', 0.1, 0.4, 'closer', 'airier');
  return list.sort((x, y) => x[0] - y[0])[0]?.[1] ?? null;
}
/** Two days of hard wood at the very start are too quick for whatever stands in front. */
export const cracked = (days: Fire[], place: number): boolean => { const n = days.slice(0, 2).filter((d) => d === 'hard').length; return colOf(place) === 0 && ((n >= 1 && rowOf(place) === 0) || (n >= 2 && rowOf(place) === 2)); };
export const places = (k: Kiln): number[] => { const l: number[] = []; for (let c = 0; c < k.cols; c++) for (let r = 0; r < k.rows; r++) l.push(at(c, r)); return l; };
export function fire(k: Kiln, days: Fire[], load: Load): Baked[] {
  return places(k).filter((p) => load[p]).map((p) => { const pot = load[p], air = airOf(k, days, p, load), tone = cracked(days, p) ? 'crack' : toneOf(pot.glaze, air); return { ...pot, place: p, tone, air, hint: tone === 'crack' ? null : hintOf(pot.glaze, air) }; });
}
export const cost = (days: Fire[], load: Load): number => days.reduce((a, d) => a + FIRE[d].cost, 0) + Math.round(Object.values(load).filter((p) => p.shape !== 'gift').length * 1.5);
/** May a pot of this shape stand here? A jar needs the place above it too. */
export function fits(k: Kiln, load: Load, place: number, shape: Shape): boolean {
  const c = colOf(place), r = rowOf(place);
  if (c >= k.cols || r >= k.rows) return false;
  if (shape === 'jar') return r + 1 < k.rows && load[at(c, r + 1)] === undefined;
  return true;
}
export const covered = (load: Load, place: number): boolean => rowOf(place) > 0 && load[place - 1]?.shape === 'jar';

// ───────── What can be bought ─────────
export interface Ware { id: string; price: number }
export const WARES: Ware[] = [['wood', 70], ['row4', 150], ['iron', 240], ['cones', 330], ['loft', 450], ['stone', 600], ['brick', 720], ['row5', 850], ['pupil', 900], ['name', 980], ['saggar', 1080], ['rebuild', 1280]].map(([id, price]) => ({ id: id as string, price: price as number }));
export const kilnOf = (own: string[]): Kiln => ({ cols: 3 + (own.includes('row4') ? 1 : 0) + (own.includes('row5') ? 1 : 0), rows: own.includes('loft') ? 3 : 2, brick: own.includes('brick') });
export const glazesOf = (own: string[]): Glaze[] => GLAZES.filter((g) => g === 'bare' || own.includes(g));
export const shapesOf = (own: string[]): Shape[] => ['cup', 'bowl', ...(own.includes('loft') ? ['vase' as const] : []), ...(own.includes('saggar') ? ['jar' as const] : [])];
/** Seconds a firing takes: the first ones are short, the long ones are for whoever goes away. */
export const longOf = (n: number, own: string[]): number => (n < 1 ? 30 : n < 2 ? 60 : own.includes('row5') ? 3600 : own.includes('loft') ? 1800 : n < 5 ? 120 : n < 9 ? 300 : 720);
export const TRIAL = 25;
export const makes = (own: string[]): number => 0.55 * (own.includes('name') ? 1.2 : 1) * (own.includes('rebuild') ? 1.2 : 1);
export const priceOf = (p: { shape: Shape; tone: string }, own: string[]): number => PRICE[p.shape] * worthOf(p.tone) * makes(own);

// ───────── Orders ─────────
export interface Want { shape: Shape; tone: string; n: number; have: number }
export interface Order { who: number; want: Want[]; together: boolean; id: number }
export function hash(x: number, y = 0): number { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
const seenBy = new Map<string, Set<string>[]>();
/** The sets of colours that one firing can bring, for a kiln: every mixture of days, tried once. */
function mixes(k: Kiln, glazes: Glaze[]): Set<string>[] {
  const key = `${k.cols}${k.rows}${k.brick}${glazes.length}`, had = seenBy.get(key); if (had) return had;
  const out = new Map<string, Set<string>>();
  for (let h = 0; h <= 9; h++) for (let p = 0; p + h <= 9; p++) for (let s = 0; s <= Math.min(5, 9 - h - p); s++) {
    const days: Fire[] = [...Array(p).fill('pine'), ...Array(9 - h - p - s).fill('rest'), ...Array(h).fill('hard'), ...Array(s).fill('shut')], tones = new Set<string>();
    if (days[0] === 'hard' && h > 7) continue;
    for (const pl of places(k)) for (const g of glazes) { const t = toneOf(g, airOf(k, days, pl)); if (TONE[t]) tones.add(t); }
    out.set([...tones].sort().join(), tones);
  }
  const l = [...out.values()]; seenBy.set(key, l); return l;
}
export const reachable = (own: string[]): string[] => { const all = new Set<string>(); for (const m of mixes(kilnOf(own), glazesOf(own))) for (const t of m) all.add(t); return TONES.map((t) => t.id).filter((t) => all.has(t)); };
/** Order number `id`: always the same one for the same kiln and glazes. */
export function orderFor(id: number, own: string[], n: number): Order {
  const can = reachable(own), shapes = shapesOf(own), who = Math.floor(hash(id, 3) * 3), sets = own.includes('name') && hash(id, 9) < 0.45, k = kilnOf(own), room = k.cols * k.rows;
  const tone = (q: number, from: string[]): string => { const s = [...from].sort((a, b) => TONE[a].worth - TONE[b].worth), lean = who === 0 ? hash(id, q) ** 1.5 : who === 2 ? hash(id, q) ** 0.7 : hash(id, q); return s[Math.min(s.length - 1, Math.floor(lean * s.length))]; };
  const shape = (q: number): Shape => (who === 0 && hash(id, q + 40) < 0.7 ? 'bowl' : shapes[Math.floor(hash(id, q + 20) * shapes.length)]);
  if (sets) {
    const all = mixes(k, glazesOf(own)).filter((m) => m.size >= 3), m = [...all[Math.floor(hash(id, 11) * all.length)]], sh = hash(id, 12) < 0.5 ? 'cup' : 'bowl', pick: string[] = [];
    while (pick.length < 3) { const t = tone(30 + pick.length, m.filter((x) => !pick.includes(x))); pick.push(t); }
    return { who, id, together: true, want: pick.map((t) => ({ shape: sh, tone: t, n: 1, have: 0 })) };
  }
  const t = n < 1 ? 'bark' : n < 3 && own.includes('wood') ? 'honey' : tone(1, can.filter((c) => c !== 'plain' || n < 4)), most = Math.max(1, Math.min(4, Math.floor(room / 4)));
  const sh = shape(2), many = sh === 'jar' ? 1 : 1 + Math.floor(hash(id, 5) * most);
  return { who, id, together: false, want: [{ shape: sh, tone: t, n: many, have: 0 }] };
}
export const payOf = (o: Order, own: string[]): number => Math.round(o.want.reduce((a, w) => a + w.n * PRICE[w.shape] * TONE[w.tone].worth * makes(own) * (o.together ? 2.6 : 2.2), 0));

export interface Sale { delivered: { order: Order; pay: number }[]; sold: { pot: Baked; pay: number; half: boolean }[]; fresh: string[]; total: number; kept: Baked[] }
/** What becomes of a firing: orders first, everything else onto the stall; the fourth of one colour in two firings costs half. */
export function sell(baked: Baked[], orders: Order[], own: string[], last: Record<string, number>, seen: string[]): Sale & { counts: Record<string, number>; orders: Order[] } {
  const left = baked.filter((b) => b.shape !== 'gift'), kept = baked.filter((b) => b.shape === 'gift'), delivered: Sale['delivered'] = [], open: Order[] = [];
  const take = (w: Want, much: number): Baked[] => { const l: Baked[] = []; for (let i = left.length - 1; i >= 0 && l.length < much; i--) if (left[i].shape === w.shape && left[i].tone === w.tone) l.push(left[i]); return l; };
  for (const o of orders) {
    const c: Order = { ...o, want: o.want.map((w) => ({ ...w })) };
    if (c.together) { const got = c.want.map((w) => take(w, w.n)); if (got.every((g, i) => g.length >= c.want[i].n)) { for (const g of got.flat()) left.splice(left.indexOf(g), 1); delivered.push({ order: c, pay: payOf(c, own) }); } else open.push(c); continue; }
    for (const w of c.want) for (const g of take(w, w.n - w.have)) { left.splice(left.indexOf(g), 1); w.have++; }
    if (c.want.every((w) => w.have >= w.n)) delivered.push({ order: c, pay: payOf(c, own) }); else open.push(c);
  }
  const counts: Record<string, number> = {}, sold = left.map((pot) => { const n = (counts[pot.tone] = (counts[pot.tone] ?? 0) + 1), half = !!TONE[pot.tone] && n + (last[pot.tone] ?? 0) > 3; return { pot, half, pay: priceOf(pot, own) * (half ? 0.5 : 1) }; });
  const fresh = [...new Set(baked.map((b) => b.tone))].filter((t) => TONE[t] && !seen.includes(t));
  const total = Math.max(6, Math.round(delivered.reduce((a, d) => a + d.pay, 0) + sold.reduce((a, d) => a + d.pay, 0) + fresh.length * 12));
  return { delivered, sold, fresh, total, kept, counts, orders: open };
}

// ───────── The hundred-year show ─────────
export interface Theme { id: string; ok: (b: Baked[], days: Fire[], k: Kiln) => boolean }
const named = (b: Baked[]): Baked[] => b.filter((x) => TONE[x.tone]), full = (b: Baked[], k: Kiln, n = 12): boolean => named(b).length >= Math.min(n, k.cols * k.rows);
const LIGHT = ['snow', 'shell', 'milk', 'blush', 'peach', 'honey', 'plain', 'water', 'green', 'mist', 'persimmon', 'jade', 'bark', 'rust', 'tea', 'oil', 'black'];
export const THEMES: Theme[] = [
  { id: 'nine', ok: (b) => new Set(named(b).map((x) => x.tone)).size >= 9 },
  { id: 'pine', ok: (b, d, k) => d.every((x) => x === 'pine') && full(b, k) },
  { id: 'jadeRow', ok: (b, _, k) => [...Array(k.cols).keys()].some((c) => { const l = b.filter((x) => colOf(x.place) === c); return l.length === 3 && l.every((x) => x.tone === 'jade'); }) },
  { id: 'fade', ok: (b, _, k) => [0, 1, 2].some((r) => { const l = b.filter((x) => rowOf(x.place) === r).sort((p, q) => p.place - q.place).map((x) => LIGHT.indexOf(x.tone)); return l.length === k.cols && l.every((v, i) => v >= 0 && (i === 0 || v > l[i - 1])) && l[0] <= 5 && l[l.length - 1] >= 13; }) },
  { id: 'one', ok: (b, _, k) => full(b, k) && new Set(b.map((x) => x.tone)).size === 1 },
  { id: 'four', ok: (b) => GLAZES.every((g) => named(b).filter((x) => x.glaze === g).length >= 3) },
  { id: 'idle', ok: (b, d, k) => d.filter((x) => x === 'rest').length >= 2 && full(b, k) && named(b).length === b.length },
  { id: 'cheap', ok: (b, d) => cost(d, {}) <= 24 && b.some((x) => x.tone === 'water') && b.some((x) => x.tone === 'mist') },
  { id: 'rare', ok: (b) => ['jade', 'water', 'oil', 'mist'].filter((t) => b.some((x) => x.tone === t)).length >= 3 },
  { id: 'jars', ok: (b) => new Set(b.filter((x) => x.shape === 'jar' && TONE[x.tone]).map((x) => x.tone)).size >= 4 },
  { id: 'autumn', ok: (b, _, k) => full(b, k) && b.every((x) => ['persimmon', 'honey', 'bark', 'peach', 'rust', 'tea'].includes(x.tone)) && new Set(b.map((x) => x.tone)).size >= 4 },
  { id: 'sea', ok: (b, _, k) => full(b, k) && b.every((x) => ['water', 'green', 'milk', 'snow', 'mist'].includes(x.tone)) && new Set(b.map((x) => x.tone)).size >= 4 },
];

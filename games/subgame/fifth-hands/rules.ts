// The rules of the five generations: months, what grows on the twelve plots, crafts that are handed on, stones that walk down.
// Nothing is drawn here. A family is one plain object that can be saved at any moment; every step is a small piece of data.

export type Kind = 'small' | 'arm' | 'ball' | 'slab' | 'ridge';
/** hard: what it takes; power: what it knocks away in a turn; steps a turn (0.5: every other turn); houses it pushes over. */
export const STONES: Record<Kind, { hard: number; power: number; steps: number; houses: number }> = { small: { hard: 5, power: 2, steps: 1, houses: 1 }, arm: { hard: 9, power: 3, steps: 1, houses: 1 }, ball: { hard: 6, power: 4, steps: 2, houses: 2 }, slab: { hard: 18, power: 4, steps: 1, houses: 2 }, ridge: { hard: 44, power: 8, steps: 0.5, houses: 5 } };
/** Every twenty-five years the frost has made them harder, and they come closer together: how many in odd and in even turns. */
export const GROW = [1.3, 2, 2.5, 3.4, 3.4], PACE: [number, number][] = [[1, 1], [1, 2], [2, 2], [2, 2], [2, 3]];
export const hardOf = (f: { gen: number }, k: Kind): number => Math.round(STONES[k].hard * GROW[f.gen]);
export type Craft = 'arrow' | 'gong' | 'rope' | 'fire' | 'pile';
export const CRAFTS: Craft[] = ['arrow', 'gong', 'rope', 'fire', 'pile'];
export type Temper = 'plain' | 'quick' | 'steady' | 'careful';
export type Thing = 'tree' | 'wall' | 'hive' | 'ditch';
export const THINGS: Thing[] = ['tree', 'wall', 'hive', 'ditch'];
/** by: the generation that put it there. */
export interface Plot { k: Thing; age: number; hp: number; by: number }
export type Land = 'even' | 'stony' | 'wet' | 'sunny' | 'shady';
export const LANDS: Land[] = ['stony', 'wet', 'sunny', 'shady'];
/** Plots are numbered road * 4 + place; place 0 lies up at the mountain, 3 before the village. */
export const ROADS = 3, PLACES = 4, HOUSES = 10, GENERATIONS = 5, TOP = 5;
const TREE = [0, 10, 24, 40, 60], HIVE = [2, 5, 8, 10, 12];

export type Act = { t: 'put'; k: Thing; at: number } | { t: 'clear'; at: number } | { t: 'cut'; at: number } | { t: 'teach'; c: number } | { t: 'learn'; c: number };
export interface Stone { id: number; k: Kind; road: number; pos: number; hp: number; held: number; mud: boolean }
export interface Pile { road: number; pos: number; hp: number }
export interface Battle { turn: number; stones: Stone[]; queue: [Kind, number][]; made: number; rest: boolean[]; used: number[]; tired: boolean[]; piles: Pile[]; open: boolean[]; houses: number; over: boolean; slabs: number }
export interface Family {
  no: number; land: Land; mixed: number; gen: number; season: number; month: number; months: number; lv: number[]; taught: number[]; temper: Temper; /** Which child took over, generation by generation. */ heirs: number[];
  plots: (Plot | null)[]; sum: number; bonus: number; tablets: number; learned: boolean; battle: Battle | null; /** Houses left after each of the fifteen. */ left: number[]; log: { gen: number; t: string; n: number }[]; words: number[]; again: number; end: '' | 'held' | 'way' | 'half';
}

const K: Record<string, Kind> = { 小: 'small', 长: 'arm', 滚: 'ball', 驮: 'slab', 翻: 'ridge' }, R: Record<string, number> = { 左: 0, 中: 1, 右: 2 };
const read = (t: string): [Kind, number][] => t.split(' ').map((v) => [K[v[0]], R[v[1]]]);
/** The fifteen times they come: first family, all later ones. Written as in the plan: which stone, which road. */
export const COMING: [[Kind, number][], [Kind, number][]][] = ([
  ['小左 小中 小左', '小中 小中 小中'], ['小右 滚左 小右 小中 小左', '小中 小右 小中 小右 滚中'], ['长中 长左 小中 小左 小中 小左 长右', '小左 长左 小中 长左 小中 长中 小左'],
  ['滚中 小中 小左 小左 滚右 小左 小左', '滚中 小左 小右 滚中 小右 小左 小右'], ['滚中 长中 长右 滚中 长中 滚右 长左', '长右 长右 长中 滚中 滚中 长中 滚中'], ['小中 小中 驮左 小左 长右 长左 长中 长中 小中 驮左', '长中 长右 长中 小右 小右 小中 驮中 小中 长右 驮右'],
  ['滚中 滚中 滚右 长右 长右 驮右 长右 长左 长左', '长中 长右 滚左 长左 长右 滚左 长右 驮左 滚中'], ['长右 驮右 长左 长中 长中 长右 驮左 驮中', '长右 长中 驮右 长右 驮右 长左 长左 驮中'], ['滚左 长左 滚左 驮中 滚中 驮左 长右 滚左 长右 驮中 长左 长中', '长左 滚右 驮右 长中 长右 驮中 长中 长右 驮左 滚左 滚右 滚中'],
  ['长左 长右 长左 驮左 长中 驮中 长中 长右 驮左 长左 长右 长左', '长右 长右 长右 长右 长中 驮左 长右 驮右 长中 驮左 长中 长右'], ['驮右 滚左 滚左 驮中 驮左 驮左 滚右 滚左 滚左 滚中 驮左', '滚右 驮右 驮左 滚左 滚中 驮中 滚左 滚右 滚中 驮中 驮左'], ['长左 长右 翻左 长中 驮中 驮中 长右 长中 驮中 驮中 长左', '长右 长右 长右 驮右 驮中 翻左 驮右 长左 长中 长左 驮中'],
  ['滚左 驮中 驮左 滚左 驮右 滚中 滚左 滚左 滚中 滚左 驮右 驮中', '滚左 驮左 驮右 滚中 滚右 驮中 驮右 滚中 滚左 滚左 滚中 驮中'], ['长右 驮中 长右 长左 长中 长中 长中 长右 驮右 驮中 驮中 长左 驮右 长中 驮左 长左', '长左 驮左 长中 长中 长右 长左 长左 长左 长左 驮中 驮中 驮左 长左 驮右 长中 驮左'], ['长中 驮左 长中 驮右 滚右 长中 翻右 长左 长左 驮左 滚左 驮右 翻中 长左 滚右 长左 滚左 滚右', '滚右 驮右 翻右 翻右 驮左 滚左 长中 滚中 驮左 长左 长右 长中 长中 长右 滚左 长左 驮左 滚右'],
] as [string, string][]).map(([a, b]) => [read(a), read(b)]);
export const coming = (f: Family): [Kind, number][] => COMING[f.gen * 3 + f.season][f.no ? 1 : 0];

/** The two children of each generation: their tempers in the first family. */
export const CHILDREN: [Temper, Temper][] = [['quick', 'steady'], ['careful', 'quick'], ['steady', 'careful'], ['quick', 'steady']];
/** In later families the tempers are dealt anew: mixed is any number. */
export function tempers(f: Family, gen = f.gen): [Temper, Temper] { const a = CHILDREN[gen]; if (!f.mixed) return a; const all: Temper[] = ['quick', 'steady', 'careful'], i = Math.floor(f.mixed / 3 ** gen) % 3; return [all[i], all[(i + 1) % 3]]; }
export function family(no = 0, land: Land = 'even', mixed = 0): Family { return { no: no, land: land, mixed: mixed, gen: 0, season: 0, month: 0, months: 4, lv: [1, 1, 0, 0, 0], taught: [0, 0, 0, 0, 0], temper: 'plain', heirs: [], plots: Array(12).fill(null), sum: 0, bonus: 0, tablets: 0, learned: false, battle: null, left: [], log: [], words: [], again: 0, end: '' }; }

// ───────── months ─────────

const more = (f: Family, land: Land): number => f.land === land ? 1.1 : 1;
export const wallOf = (f: Family): number => Math.round((8 + f.gen) * more(f, 'stony'));
export const treeOf = (f: Family, age: number): number => Math.round(TREE[Math.min(4, age)] * more(f, 'shady'));
export const hiveOf = (f: Family, age: number): number => HIVE[Math.min(4, age)] * more(f, 'sunny');
/** What a thing is worth in so many generations from now: 0 is nothing (any more). */
export function later(f: Family, k: Thing, ages: number): number { return k === 'tree' ? treeOf(f, ages) : k === 'hive' ? hiveOf(f, ages) : k === 'ditch' ? Math.min(1, ages + (f.land === 'wet' ? 1 : 0)) : ages > 2 ? 0 : Math.max(0, wallOf(f) - 3 * ages); }
export function can(f: Family, a: Act): boolean {
  if (f.battle || f.month >= f.months) return false; if (a.t === 'teach') return f.gen < GENERATIONS - 1 && f.taught[a.c] <= f.lv[a.c] && (f.lv[a.c] < TOP || !f.taught[a.c]); if (a.t === 'learn') return !f.learned && f.lv[a.c] === 0 && f.tablets > 0 && f.gen > 1; const p = f.plots[a.at];
  if (a.t === 'put') return !p || a.k === 'wall' && p.k === 'wall' && p.hp < wallOf(f); if (a.t === 'cut') return p?.k === 'tree' && p.age >= 3; return !!p;
}
/** Does one thing; a month has gone by, but not for felling an old tree: that gives wood and hands for two things more. */
export function act(f: Family, a: Act): boolean {
  if (!can(f, a)) return false; if (a.t === 'teach') f.taught[a.c]++; else if (a.t === 'learn') { f.lv[a.c] = 1; f.learned = true; } else if (a.t === 'put') f.plots[a.at] = { k: a.k, age: 0, hp: a.k === 'wall' ? wallOf(f) : 0, by: f.gen }; else { f.plots[a.at] = null; if (a.t === 'cut') { f.months += 2; f.log.push({ gen: f.gen, t: 'cut', n: a.at }); return true; } }
  if (a.t === 'put' && a.k === 'tree') f.log.push({ gen: f.gen, t: 'tree', n: a.at }); f.month++; return true;
}

// ───────── the stones ─────────

const paces = (f: Family, turn: number): number => PACE[f.gen][turn % 2 ? 0 : 1];
/** What stands in the way there: how much is still to be knocked away. */
export const block = (f: Family, b: Battle, i: number): number => { const p = f.plots[i]; return !p || b.open[i] ? 0 : p.k === 'tree' || p.k === 'wall' ? p.hp : 0; };
export function begin(f: Family): Battle { for (const p of f.plots) if (p?.k === 'tree') p.hp = treeOf(f, p.age); const b: Battle = { turn: 0, stones: [], queue: coming(f).slice(), made: 0, rest: [false, false, false, false, false], used: [], tired: [false, false, false, false, false], piles: [], open: Array(12).fill(false), houses: HOUSES, over: false, slabs: 0 }; f.battle = b; enter(f, b); return b; }
function enter(f: Family, b: Battle): void { b.turn++; b.used = []; b.rest = b.tired; b.tired = [false, false, false, false, false]; for (let n = paces(f, b.turn); n > 0; n--) { const q = b.queue.shift(); if (q) b.stones.push({ id: b.made++, k: q[0], road: q[1], pos: -1, hp: hardOf(f, q[0]), held: 0, mud: false }); } }
export const hands = (f: Family, b: Battle): number => f.temper === 'steady' && b.turn === 1 ? 1 : 2;
const by = (f: Family): number => f.temper === 'quick' ? 0.9 : f.temper === 'steady' ? 1.2 : 1;
/** The number of a craft: damage, places back, turns held, damage, what the heap takes. */
export function worth(f: Family, c: number, lv = f.lv[c]): number { const q = by(f); return c === 0 ? Math.round((3 + 2 * lv) * q) : c === 1 ? Math.max(1, Math.round(lv * q)) : c === 2 ? Math.max(1, Math.round((1 + lv) * q)) : c === 3 ? Math.round((1 + 1.5 * lv) * q * 2) / 2 : Math.round((3 + 3 * lv) * q); }
export const front = (b: Battle, road: number): Stone | null => { let s: Stone | null = null; for (const v of b.stones) if (v.road === road && (!s || v.pos > s.pos)) s = v; return s; };
export function able(f: Family, b: Battle, c: number, road: number): boolean { if (b.over || b.used.length >= hands(f, b) || b.used.includes(c) || b.rest[c] || f.lv[c] < 1) return false; const s = front(b, road); if (!s) return false; if (c === 1) return b.stones.some((v) => v.road === road && v.k !== 'ridge' && v.pos > -1); if (c === 4) return s.pos < PLACES - 1; return true; }
/** Whom a craft would reach. */
export function reach(b: Battle, c: number, road: number): Stone[] { const s = front(b, road); if (!s) return []; return c === 1 ? b.stones.filter((v) => v.road === road && v.k !== 'ridge') : c === 3 ? b.stones.filter((v) => v.pos === s.pos) : [s]; }
function fell(b: Battle): Stone[] { const gone = b.stones.filter((v) => v.hp <= 0); if (gone.length) { b.slabs += gone.filter((v) => v.k === 'slab').length; b.stones = b.stones.filter((v) => v.hp > 0); } return gone; }
/** Uses a craft on a road; gives the stones that fell. */
export function use(f: Family, b: Battle, c: number, road: number): Stone[] {
  if (!able(f, b, c, road)) return []; const n = worth(f, c), all = reach(b, c, road), s = front(b, road)!; if (c === 0) s.hp -= n; else if (c === 1) for (const v of all) { v.pos = Math.max(-1, v.pos - n); v.mud = false; } else if (c === 2) s.held = Math.max(s.held, n); else if (c === 3) for (const v of all) v.hp -= n; else { const at = b.piles.find((p) => p.road === road && p.pos === s.pos + 1); if (at) at.hp += n; else b.piles.push({ road: road, pos: s.pos + 1, hp: n }); }
  if (!(c === 0 && !b.used.length) && !(f.temper === 'quick' && b.turn <= 3)) b.tired[c] = true; b.used.push(c); return fell(b);
}
/** What happened while the stones walked, in order, for the screen. */
export type Event = { t: 'walk'; id: number; to: number } | { t: 'knock'; id: number; at: number; left: number; pile: boolean } | { t: 'house'; id: number; n: number } | { t: 'sting'; id: number; n: number; gone: boolean } | { t: 'wait'; id: number };
const ditch = (f: Family, s: Stone): boolean => { const p = f.plots[s.road * PLACES + s.pos]; return p?.k === 'ditch' && (p.age > 0 || f.land === 'wet'); };
export function walk(f: Family, b: Battle): Event[] {
  const out: Event[] = []; for (const s of b.stones.slice().sort((a, c) => c.pos - a.pos || a.id - c.id)) {
    const q = STONES[s.k]; if (s.held > 0) { s.held--; out.push({ t: 'wait', id: s.id }); } else if (!s.mud && (q.steps < 1 || s.pos >= 0 && ditch(f, s))) { s.mud = true; out.push({ t: 'wait', id: s.id }); } else {
      s.mud = false; for (let n = Math.max(1, q.steps); n > 0; n--) {
        const to = s.pos + 1; if (to >= PLACES) { b.houses = Math.max(0, b.houses - q.houses); if (s.k === 'slab') b.slabs++; b.stones = b.stones.filter((v) => v !== s); out.push({ t: 'house', id: s.id, n: q.houses }); break; }
        const p = b.piles.find((v) => v.road === s.road && v.pos === to && v.hp > 0), i = s.road * PLACES + to; if (p) { p.hp -= q.power; if (p.hp <= 0) b.piles = b.piles.filter((v) => v !== p); out.push({ t: 'knock', id: s.id, at: i, left: Math.max(0, p.hp), pile: true }); break; }
        if (block(f, b, i) > 0) { const w = f.plots[i]!; w.hp -= q.power; if (w.hp <= 0) { w.hp = 0; b.open[i] = true; } out.push({ t: 'knock', id: s.id, at: i, left: w.hp, pile: false }); break; }
        s.pos = to; out.push({ t: 'walk', id: s.id, to: to }); if (ditch(f, s)) break;
      }
    }
    if (s.pos >= 0 && b.stones.includes(s)) { const p = f.plots[s.road * PLACES + s.pos]; if (p?.k === 'hive') { const n = hiveOf(f, p.age); s.hp -= n; out.push({ t: 'sting', id: s.id, n: n, gone: s.hp <= 0 }); } }
    if (!b.houses) break;
  }
  fell(b); if (!b.houses || !b.stones.length && !b.queue.length) b.over = true; else enter(f, b); return out;
}
/** Who comes in the turns after this one. */
export function next(f: Family, b: Battle, turns: number): [Kind, number][][] { const out: [Kind, number][][] = []; let at = 0; for (let t = 1; t <= turns; t++) { const n = paces(f, b.turn + t); out.push(b.queue.slice(at, at + n)); at += n; } return out; }

/** After the stones: what was knocked over, houses put up again, the next season. True if a generation is over. */
export function settle(f: Family): boolean {
  const b = f.battle!; f.plots = f.plots.map((p, i) => !p || !b.open[i] ? p : p.k === 'tree' ? { ...p, age: Math.max(0, p.age - 1), hp: 0 } : null); f.left[f.gen * 3 + f.season] = b.houses; f.sum += b.houses; if (b.houses < HOUSES) f.log.push({ gen: f.gen, t: 'house', n: HOUSES - b.houses }); f.tablets = Math.min(10, f.tablets + (b.slabs ? 1 : 0)); f.battle = null; f.season++; f.month = 0; f.months = 4 + (f.bonus > f.season ? 1 : 0); return f.season > 2;
}
export const nextLevel = (lv: number, taught: number, c: number): number => taught > lv ? Math.min(TOP, lv + 1) : taught ? lv : Math.max(c ? 0 : 1, lv - 1);
/** Twenty-five years: the child takes over. */
export function hand(f: Family, child: number): void {
  const t = tempers(f)[child], up = f.lv.map((v, i) => nextLevel(v, f.taught[i], i)); up.forEach((v, i) => { if (!v && f.lv[i]) f.log.push({ gen: f.gen, t: 'lost', n: i }); }); f.lv = up; f.taught = [0, 0, 0, 0, 0]; f.temper = t; f.heirs.push(child); f.gen++; f.season = 0; f.month = 0; f.bonus = Math.min(3, Math.floor(f.sum / 10)); f.months = 4 + (f.bonus > 0 ? 1 : 0); f.sum = 0; f.learned = false;
  f.plots = f.plots.map((p) => { if (!p) return p; const q = { ...p, age: p.age + 1 }; if (q.k === 'wall') { q.hp -= 3; return q.age > 2 || q.hp <= 0 ? null : q; } return q; });
}
/** The last winter once more, from the autumn on: neighbours have heard of it, two more pairs of hands each time. */
export function retry(f: Family, n: number): void { f.again = n; f.months += Math.min(6, 2 * n); }
/** The road the stones could take in the last winter: 0 nothing stands on it, 1 one single thing does. */
export function clearRoad(f: Family): { road: number; left: number } | null { let best: { road: number; left: number } | null = null; for (let r = 0; r < ROADS; r++) { const n = f.plots.slice(r * 4, r * 4 + 4).filter((p) => p).length; if (n < 2 && (!best || n < best.left)) best = { road: r, left: n }; } return best; }
export function dice(seed: number): () => number { let a = seed | 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** The measure of the plan: crafts and what stands on the ground. */
export const strength = (f: Family): number => 10 * (f.lv.reduce((a, v, c) => a + (v ? worth(f, c) * 1.5 + 2 : 0), 0) + f.plots.reduce((a, p) => a + (!p ? 0 : p.k === 'tree' ? treeOf(f, p.age) / 3 : p.k === 'wall' ? p.hp / 3 : p.k === 'hive' ? hiveOf(f, p.age) : p.age ? 3 : 0), 0));

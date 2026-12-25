// The rules of Where the Shadow Falls, no drawing. A field of 9 by 6; what hits is the shadow, and the sun says how long it is and where it points.

export const W = 9, H = 6, ROUNDS = 13, SIZE = W * H;
export type Item = 'hat' | 'pad' | 'clogs' | 'coat' | 'cape';
export const ITEMS: Item[] = ['hat', 'pad', 'clogs', 'coat', 'cape'];
export const PRICE: Record<Item, number> = { hat: 40, pad: 40, clogs: 30, coat: 20, cape: 50 };
export interface Kind { hp: number; walk: number; long: number; wide: boolean; hurt: number }
const kind = (hp: number, walk: number, long: number, wide: boolean, hurt: number): Kind => ({ hp, walk, long, wide, hurt });
export type Hero = 'yan' | 'chun' | 'geng' | 'mo';
export type Foe = 'tile' | 'pole' | 'door' | 'lamp' | 'tower' | 'brolly' | 'dial';
export const HEROES: Hero[] = ['yan', 'chun', 'geng', 'mo'];
export const KIND: Record<Hero | Foe, Kind> = {
  yan: kind(10, 2, 0, false, 3), chun: kind(8, 3, 0, false, 2), geng: kind(8, 2, 1, false, 2), mo: kind(13, 1, 0, true, 2),
  tile: kind(4, 1, 0, false, 2), pole: kind(4, 1, 2, false, 2), door: kind(8, 1, 0, true, 2), lamp: kind(5, 3, 0, false, 2), tower: kind(14, 0, 2, true, 3), brolly: kind(7, 2, 0, true, 3), dial: kind(26, 1, 2, true, 4),
};
/** Where the shadows point and how long they are, round by round. North is up; y grows southwards. */
export const SUN: [dx: number, dy: number, long: number][] = [[-1, 0, 4], [-1, 0, 4], [-1, 0, 3], [-1, -1, 2], [-1, -1, 2], [0, -1, 1], [0, -1, 1], [0, -1, 1], [1, -1, 2], [1, -1, 2], [1, 0, 3], [1, 0, 4], [1, 0, 4]];

export interface Field { heroes: [Hero, number][]; foes: [Foe, number][]; trees: number[]; /** The lamp of a night, or −1. */ lamp: number; from: number; pay: number; /** Rings within which the second seal is won. */ quick: number }
const at = (s: string): number => s.charCodeAt(0) - 65 + (+s[1] - 1) * W;
const field = (heroes: string, foes: string, trees: string, pay: number, quick: number, lamp = '', from = 0): Field => ({ heroes: heroes.split(' ').map((s) => [({ y: 'yan', c: 'chun', g: 'geng', m: 'mo' } as const)[s[0] as 'y'], at(s.slice(1))]), foes: foes.split(' ').map((s) => { const [n, c] = s.split(':'); return [n as Foe, at(c)]; }), trees: trees ? trees.split(' ').map(at) : [], lamp: lamp ? at(lamp) : -1, from: from, pay: pay, quick: quick });
export const FIELDS: Field[] = [
  field('yB1', 'tile:G2', 'F1 C6', 20, 11, '', 5), field('yC4 cB3', 'tile:H2 tile:H3 tile:E2', 'G2 C5 F2', 22, 9), field('yB5 cC5', 'pole:H1 tile:H2 tile:I2', 'D4 H5 C4 F3', 24, 9), field('yG2 cG3', 'door:B3 pole:C1 tile:A3', 'D4 E4 B6 C4', 24, 5),
  field('yC1 cA5 gB6', 'lamp:F1 lamp:F4 tile:F5', 'C2 E4 H6 F2', 28, 10), field('yI6 cH4 gH6', 'door:D2 pole:E3 lamp:B2 tile:D6', 'C6 F1 E1 E2 D4', 28, 5), field('yB1 cB4 gA1', 'pole:G4 pole:F1 door:G6', '', 30, 7, 'E6'), field('yC4 cB1 gA6', 'tower:E3 lamp:F4 tile:F6', 'H5 G2 H4 H2 E6', 34, 9),
  field('yI5 cH1 gH5 mH2', 'brolly:C4 door:D1 pole:A5 lamp:A1', 'F5 D2 B5 C1 E5', 36, 5), field('yA2 cC1 gC5 mA1', 'brolly:H4 lamp:H6 lamp:E1 door:G2', '', 38, 8, 'E5'), field('yB5 cA1 gA4 mA3', 'pole:H4 pole:E2 brolly:E1 brolly:G4 tile:E4', 'F1 G3 C2 F3 D6 H2', 40, 10), field('yB5 cC5 gA2 mC2', 'tower:E1 tower:H5 lamp:I3 lamp:E3', 'H3 G4 G6 H6 G1', 44, 13),
  field('yA6 cA5 gB5 mA3', 'brolly:F4 brolly:G1 door:E3 door:H2 pole:E5', 'E6 G6 D5 D1 E1 C2', 46, 11), field('yB5 cC1 gA4 mC2', 'tower:E5 brolly:G1 lamp:F1 pole:I3 pole:I4', '', 50, 6, 'D1'), field('yB1 cA6 gA2 mA1', 'tower:E3 door:H1 brolly:H3 brolly:E6 lamp:I2 lamp:H2', 'G6 F1 C2 H6 E4 C5', 70, 12), field('yA6 cC5 gB1 mB5', 'dial:H6 brolly:I3 pole:F5 lamp:E5', 'F6 H5 F1 H4 H1', 70, 10),
];
/** Under the winter sun everything reaches further, and the shadow folk are tougher. */
export const FROST = 1.7;
export const LOST = 8, UNDOS = 3;
/** Who has come along by which field. */
export const joined = (n: number): Hero[] => HEROES.slice(0, n < 1 ? 1 : n < 4 ? 2 : n < 8 ? 3 : 4);

export interface One extends Kind { who: Hero | Foe; at: number; full: number }
export type Gear = Partial<Record<Hero, Item[]>>;
export interface Game { n: number; heroes: One[]; foes: One[]; trees: number[]; lamp: number; round: number; winter: boolean; done: '' | 'won' | 'dusk' | 'fallen'; rings: number }
/** A person with everything they wear. */
export function dressed(who: Hero, gear: Item[] = []): Kind { const k = KIND[who]; return { hp: k.hp + (gear.includes('coat') ? 4 : 0), walk: k.walk + (gear.includes('clogs') ? 1 : 0), long: k.long + (gear.includes('hat') ? 1 : 0), wide: k.wide || gear.includes('cape'), hurt: k.hurt + (gear.includes('pad') ? 1 : 0) }; }
export const begin = (n: number, gear: Gear = {}, winter = false): Game => { const f = FIELDS[n]; return { n: n, heroes: f.heroes.map(([w, a]) => { const k = dressed(w, gear[w]); return { ...k, who: w, at: a, full: k.hp }; }), foes: f.foes.map(([w, a]) => { const k = KIND[w], hp = winter ? Math.round(k.hp * FROST) : k.hp; return { ...k, hp: hp, hurt: k.hurt + (winter ? 1 : 0), who: w, at: a, full: hp }; }), trees: f.trees, lamp: f.lamp, round: f.from, winter: winter, done: '', rings: 0 }; };
export const copy = (g: Game): Game => ({ ...g, heroes: g.heroes.map((o) => ({ ...o })), foes: g.foes.map((o) => ({ ...o })) });
export const xy = (c: number): [number, number] => [c % W, Math.floor(c / W)];
const cell = (x: number, y: number): number => x < 0 || y < 0 || x >= W || y >= H ? -1 : x + y * W;

/** Which way the light throws a shadow at a cell, and how far. */
export function light(g: Game, c: number, round = g.round): [dx: number, dy: number, long: number] {
  if (g.lamp < 0) { const [dx, dy, n] = SUN[Math.min(ROUNDS - 1, round)]; return [dx, dy, n + (g.winter ? 1 : 0)]; }
  const [x, y] = xy(c), [lx, ly] = xy(g.lamp), dx = x - lx, dy = y - ly, a = Math.abs(dx), b = Math.abs(dy); if (!a && !b) return [0, 0, 0]; return [a * 2 < b ? 0 : Math.sign(dx), b * 2 < a ? 0 : Math.sign(dy), Math.min(4, Math.max(a, b)) + (g.winter ? 1 : 0)];
}
/** The shade behind the trees: whoever stands there casts nothing and is not reached. */
export function shade(g: Game, round = g.round): Set<number> { const s = new Set<number>(); if (g.lamp >= 0) return s; const [dx, dy, n] = light(g, 0, round); for (const t of g.trees) { const [x, y] = xy(t); for (let i = 1; i <= Math.min(2, n); i++) { const c = cell(x + dx * i, y + dy * i); if (c < 0 || g.trees.includes(c)) break; s.add(c); } } return s; }
/** All cells a shadow lies on when somebody stands at c. */
export function shadow(g: Game, k: Kind, c: number, round = g.round, dark = shade(g, round)): number[] {
  if (dark.has(c)) return []; const [dx, dy, n] = light(g, c, round); if (!dx && !dy) return []; const [x, y] = xy(c), all: number[] = [], free = (q: number): boolean => q >= 0 && !g.trees.includes(q), put = (q: number): void => { if (!dark.has(q)) all.push(q); };
  for (let i = 1; i <= n + k.long; i++) { const q = cell(x + dx * i, y + dy * i); if (!free(q)) break; put(q); if (i === 1 && k.wide) for (const s of dx && dy ? [cell(x + dx, y), cell(x, y + dy)] : [cell(x + dx + dy, y + dy + dx), cell(x + dx - dy, y + dy - dx)]) if (free(s)) put(s); } return all;
}
/** Cells within reach on foot: straight steps, through one's own people, not through the others. */
export function reach(g: Game, o: One, own: One[], others: One[]): Map<number, number> {
  const stop = new Set([...g.trees, ...others.filter((v) => v.hp > 0).map((v) => v.at)]), took = new Set(own.filter((v) => v !== o && v.hp > 0).map((v) => v.at)), far = new Map([[o.at, 0]]), q = [o.at]; while (q.length) { const c = q.shift()!, d = far.get(c)!; if (d >= o.walk) continue; const [x, y] = xy(c); for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const n = cell(x + a, y + b); if (n < 0 || stop.has(n) || far.has(n)) continue; far.set(n, d + 1); q.push(n); } } for (const c of took) far.delete(c); return far;
}
const apart = (a: number, b: number): number => { const [x, y] = xy(a), [u, v] = xy(b); return Math.abs(x - u) + Math.abs(y - v); };
/** The shadow folk go first, one after the other: where the shadow covers most people; then nearest to somebody. */
export function foesGo(g: Game): Game {
  const n = copy(g), dark = shade(n), alive = n.heroes.filter((h) => h.hp > 0), spots = new Map(alive.map((h) => [h.at, 1])); if (!alive.length) return n;
  for (const f of n.foes) { if (f.hp <= 0 || !f.walk) continue; let best = -1e9, to = f.at; for (const [c, d] of reach(n, f, n.foes, n.heroes)) { const hits = shadow(n, f, c, n.round, dark).filter((q) => spots.has(q)).length, near = Math.min(...alive.map((h) => apart(h.at, c))), v = hits * 1000 - near * 10 - d; if (v > best) { best = v; to = c; } } f.at = to; } return n;
}
/** What everybody will lose when the bell is rung now. */
export function count(g: Game): { heroes: number[]; foes: number[] } { const dark = shade(g), hit = (by: One[], on: One[]): number[] => { const n = on.map(() => 0); for (const o of by) if (o.hp > 0) for (const c of shadow(g, o, o.at, g.round, dark)) on.forEach((v, i) => { if (v.hp > 0 && v.at === c) n[i] += o.hurt; }); return n; }; return { heroes: hit(g.foes, g.heroes), foes: hit(g.heroes, g.foes) }; }
/** Whether anybody could reach somebody this hour, from any place in reach. */
export const chance = (g: Game): boolean => { const dark = shade(g), at = new Set(g.foes.filter((f) => f.hp > 0).map((f) => f.at)); return g.lamp >= 0 || g.heroes.some((h) => h.hp > 0 && [...reach(g, h, g.heroes, g.foes).keys()].some((c) => shadow(g, h, c, g.round, dark).some((q) => at.has(q)))); };
/** The bell: all shadows count at once, the sun moves on, the shadow folk walk. */
export function ring(g: Game): Game { const n = copy(g), c = count(g); n.heroes.forEach((o, i) => { o.hp = Math.max(0, o.hp - c.heroes[i]); }); n.foes.forEach((o, i) => { o.hp = Math.max(0, o.hp - c.foes[i]); }); n.round++; n.rings++; n.done = n.foes.every((o) => o.hp <= 0) ? 'won' : n.heroes.every((o) => o.hp <= 0) ? 'fallen' : n.round >= ROUNDS ? 'dusk' : ''; return n.done ? n : foesGo(n); }
export const start = (n: number, gear: Gear = {}, winter = false): Game => foesGo(begin(n, gear, winter));
export const LAMP = 2;
export const lampReach = (g: Game, from: number): number[] => g.lamp < 0 ? [] : Array.from({ length: SIZE }, (_, c) => c).filter((c) => apart(c, from) <= LAMP);
/** Seals: nobody fell; done by the wanted ring (the rounds are counted by the sun, as the sky shows them). */
export const seals = (g: Game): [boolean, boolean] => [g.done === 'won' && g.heroes.every((h) => h.hp > 0), g.done === 'won' && g.round <= FIELDS[g.n].quick];
export const worth = (gear: Gear, n: number): number => joined(n).reduce((s, w) => { const k = dressed(w, gear[w]); return s + k.hurt * (2 + k.long + (k.wide ? 1 : 0)) * k.hp * (1 + 0.1 * k.walk); }, 0);

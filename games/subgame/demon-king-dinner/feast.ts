// The rules without a picture: twenty-four people to beat or to hear out, twenty-one days, one dinner of seven dishes.
// check.mjs lets stand-ins live through whole years with this file; the picture only shows what stands here.

/** Savoury, loud, heartfelt. */
export type Taste = 'a' | 'b' | 'c';
export const TASTES: Taste[] = ['a', 'b', 'c'];
/** What a thing does on the road, and what a friend does there. */
export type Boon = 'hit' | 'guard' | 'life';
export type Help = 'first' | 'shield' | 'ear' | 'soup';
export interface Guest { id: string; life: number; /** His blows, over and over; 0 is a pause. */ moves: number[]; words: number; thing: { taste: Taste; n: number; boon: Boon; by: number }; friend: { taste: Taste; n: number; help: Help } }
const G = (id: string, life: number, moves: number[], words: number, t: [Taste, number, Boon, number], f: [Taste, number, Help]): Guest => ({ id, life, moves, words, thing: { taste: t[0], n: t[1], boon: t[2], by: t[3] }, friend: { taste: f[0], n: f[1], help: f[2] } });
export const GUESTS: Guest[] = [
  G('goose', 31, [4, 0], 5, ['a', 5, 'guard', 1], ['b', 3, 'ear']), G('tanuki', 39, [3, 3, 0], 7, ['a', 6, 'life', 4], ['b', 3, 'soup']), G('grinder', 43, [7, 0, 0], 7, ['a', 5, 'hit', 1], ['c', 5, 'first']), G('well', 35, [0, 5], 8, ['c', 5, 'life', 4], ['c', 5, 'shield']),
  G('melon', 47, [3, 4, 3], 8, ['b', 6, 'life', 4], ['b', 4, 'first']), G('clay', 51, [5, 0, 3], 7, ['b', 6, 'hit', 1], ['a', 5, 'shield']), G('mill', 39, [4, 4, 0], 8, ['a', 6, 'guard', 1], ['c', 5, 'ear']), G('dog', 27, [5, 0], 4, ['a', 4, 'life', 4], ['b', 3, 'soup']),
  G('bear', 61, [9, 0, 0], 8, ['a', 8, 'life', 5], ['b', 4, 'shield']), G('snake', 45, [5, 5, 0], 12, ['b', 8, 'hit', 1], ['c', 6, 'ear']), G('woodman', 52, [7, 4], 12, ['a', 7, 'hit', 1], ['b', 4, 'first']), G('knight', 65, [8, 0, 5], 8, ['c', 7, 'guard', 2], ['c', 6, 'shield']),
  G('troupe', 48, [4, 4, 4], 9, ['b', 9, 'hit', 1], ['b', 5, 'soup']), G('cloud', 44, [0, 7, 7], 8, ['c', 8, 'life', 5], ['c', 6, 'soup']), G('peddler', 46, [8, 3, 0], 13, ['c', 8, 'hit', 1], ['b', 4, 'ear']), G('river', 68, [10, 0, 0], 9, ['a', 10, 'life', 5], ['a', 6, 'soup']),
  G('porter', 78, [10, 0, 7], 10, ['c', 9, 'guard', 2], ['c', 7, 'shield']), G('cook', 85, [8, 8, 0], 12, ['a', 13, 'hit', 1], ['a', 7, 'soup']), G('tailor', 64, [7, 7, 7], 12, ['c', 11, 'guard', 2], ['c', 7, 'ear']), G('hounds', 88, [9, 9, 0], 10, ['b', 11, 'hit', 1], ['b', 5, 'first']),
  G('harper', 71, [0, 12], 12, ['b', 12, 'hit', 1], ['b', 6, 'soup']), G('chair', 82, [5, 10, 0], 9, ['c', 10, 'life', 6], ['b', 5, 'shield']), G('shade', 95, [12, 0, 12], 13, ['c', 12, 'hit', 1], ['c', 7, 'first']), G('sister', 92, [13, 0, 0], 12, ['a', 12, 'life', 6], ['c', 8, 'ear']),
];
export const DAYS = 21, CHAIRS = 5, TABLE = 10, PATIENCE = 10, GIFT = 14;
/** How many of one help count. */
export const CAP: Record<Help, number> = { first: 2, shield: 2, ear: 3, soup: 24 };
export const FIRST = 3, SOUP = 2, NIGHT = 7;
export interface Dish { taste: Taste; need: number }
const D = (s: string): Dish[] => s.split(' ').map((q) => ({ taste: q[0] as Taste, need: Number(q.slice(1)) }));
/** The menus of the three years: the same seven dishes in another order. */
export const MENUS: Dish[][] = [D('a18 b14 c18 a24 b20 c24 b28'), D('b20 c18 b14 a18 c24 a24 b28'), D('c18 a24 b20 a18 b14 c24 b28')];

/** What one owns in this year, by number of the guest. */
export interface Year { year: number; day: number; hp: number; top: number; things: number[]; friends: number[]; /** Lost to them so far. */ lost: number[] }
export const spring = (year: number): Year => ({ year, day: 1, hp: 20, top: 20, things: [], friends: [], lost: [] });
export const sum = (y: Year, b: Boon): number => y.things.reduce((n, i) => n + (GUESTS[i].thing.boon === b ? GUESTS[i].thing.by : 0), 0);
export const helps = (y: Year, h: Help): number => Math.min(CAP[h], y.friends.filter((i) => GUESTS[i].friend.help === h).length);
export const power = (y: Year): { hit: number; guard: number } => ({ hit: 4 + sum(y, 'hit'), guard: 3 + sum(y, 'guard') });
export const heal = (y: Year): number => NIGHT + SOUP * helps(y, 'soup');
/** Who has a lamp lit today: eight more every week, whoever has not been settled. */
export const awake = (y: Year): number[] => GUESTS.map((_, i) => i).filter((i) => i < 8 * Math.ceil(Math.min(y.day, DAYS) / 7) && !y.things.includes(i) && !y.friends.includes(i));

export type Act = 'hit' | 'listen' | 'block';
export interface Blow { act: Act; /** What the act did: life taken or words won. */ did: number; /** His blow in this turn, what of it arrived, whether a friend stepped in. */ blow: number; hurt: number; friend: boolean; double: boolean; first: boolean }
/** Two people on a road. Nobody is in a hurry. */
export class Meeting {
  life: number; words = 0; turn = 0; double = false; shields: number; first: number; over: '' | 'thing' | 'friend' | 'lost' = ''; readonly guest: Guest; readonly me: { hit: number; guard: number };
  readonly y: Year; readonly i: number;
  constructor(y: Year, i: number) { this.y = y; this.i = i; this.guest = GUESTS[i]; this.life = this.guest.life; this.me = power(y); this.words = helps(y, 'ear'); this.shields = helps(y, 'shield'); this.first = helps(y, 'first') * FIRST; }
  move(k = 0): number { const m = this.guest.moves; return m[(this.turn + k) % m.length]; }
  act(a: Act): Blow {
    const blow = this.move(), b: Blow = { act: a, did: 0, blow, hurt: 0, friend: false, double: this.double, first: false }, k = this.double ? 2 : 1;
    if (a === 'hit') { b.did = (this.me.hit + this.first) * k; b.first = this.first > 0; this.first = 0; this.life = Math.max(0, this.life - b.did); this.double = false; if (!this.life) { this.over = 'thing'; return b; } }
    if (a === 'listen') { b.did = (blow ? 1 : 2) * k; this.words = Math.min(this.guest.words, this.words + b.did); this.double = false; if (this.words >= this.guest.words) { this.over = 'friend'; return b; } }
    if (blow) { if (this.shields) { this.shields--; b.friend = true; } else b.hurt = Math.max(0, blow - (a === 'block' ? this.me.guard : 0)); }
    if (a === 'block') this.double = true; this.y.hp = Math.max(0, this.y.hp - b.hurt); this.turn++; if (!this.y.hp) this.over = 'lost'; return b;
  }
}
/** The least one can lose on the way to this end, whoever plays; and the acts that lead there. */
export function least(y: Year, i: number, want: 'hit' | 'listen', from?: Meeting): { hurt: number; acts: Act[] } {
  const g = GUESTS[i], p = from?.me ?? power(y), L = g.moves.length, goal = want === 'hit' ? (from?.life ?? g.life) : g.words - (from?.words ?? helps(y, 'ear')), t0 = (from?.turn ?? 0) % L; if (goal <= 0) return { hurt: 0, acts: [want] };
  type S = { t: number; left: number; dbl: number; sh: number; fi: number; hurt: number; n: number; from: S | null; act: Act | null }; const seen = new Set<number>(), key = (s: S): number => (((s.t * 128 + s.left) * 2 + s.dbl) * 4 + s.sh) * 2 + (s.fi ? 1 : 0), box: S[][] = []; const put = (s: S): void => { (box[s.hurt] ??= []).push(s); }; put({ t: t0, left: goal, dbl: from?.double ? 1 : 0, sh: from?.shields ?? helps(y, 'shield'), fi: from?.first ?? helps(y, 'first') * FIRST, hurt: 0, n: 0, from: null, act: null });
  for (let c = 0; c < box.length && c < 400; c++) { const q = box[c]; if (!q) continue; for (let j = 0; j < q.length; j++) { const s = q[j], k = key(s); if (s.left <= 0) { const acts: Act[] = []; for (let e: S | null = s; e?.act; e = e.from) acts.unshift(e.act); return { hurt: s.hurt, acts }; } if (seen.has(k)) continue; seen.add(k); const m = g.moves[s.t]; for (const a of [want, 'block'] as Act[]) { const did = a === 'block' ? 0 : (a === 'hit' ? p.hit + s.fi : m ? 1 : 2) * (s.dbl ? 2 : 1), left = Math.max(0, s.left - did); if (a === 'block' && s.dbl) { if (!m) continue; } const safe = left <= 0 || !m || s.sh > 0; put({ t: (s.t + 1) % L, left, dbl: a === 'block' ? 1 : 0, sh: m && s.sh && left > 0 ? s.sh - 1 : s.sh, fi: a === 'hit' ? 0 : s.fi, hurt: s.hurt + (safe ? 0 : Math.max(0, m - (a === 'block' ? p.guard : 0))), n: s.n + 1, from: s, act: a }); } } }
  return { hurt: 999, acts: [want] };
}
/** After a meeting: the thing or the friend, or a walk home. */
export function settle(y: Year, m: Meeting): void { if (m.over === 'thing') { y.things.push(m.i); if (m.guest.thing.boon === 'life') { y.top += m.guest.thing.by; y.hp += m.guest.thing.by; } } else if (m.over === 'friend') y.friends.push(m.i); else { y.top += 2; y.hp = Math.ceil(y.top / 2); y.lost.push(m.i); } }
/** The night; `rested` when the whole day was spent at home. */
export function sleep(y: Year, rested = false): number { const n = Math.min(y.top - y.hp, heal(y) * (rested ? 2 : 1)); y.hp += n; y.day++; return n; }

// ───────── The dinner ─────────
/** Who sits, and which things lie at which dish. Things of the king himself have numbers from 100 on, their taste is in `gifts`. */
export interface Plan { seats: number[]; dishes: number[][] }
export const tasteOf = (id: number, gifts: readonly Taste[]): Taste => (id >= 100 ? gifts[id - 100] : GUESTS[id].thing.taste);
export const worth = (id: number): number => (id >= 100 ? GIFT : GUESTS[id].thing.n);
export const seated = (seats: readonly number[], t: Taste): number => seats.reduce((n, i) => n + (GUESTS[i].friend.taste === t ? GUESTS[i].friend.n : 0), 0);
export const amount = (p: Plan, menu: readonly Dish[], k: number, gifts: readonly Taste[]): number => seated(p.seats, menu[k].taste) + p.dishes[k].reduce((n, id) => n + (tasteOf(id, gifts) === menu[k].taste ? worth(id) : 0), 0);
export const short = (p: Plan, menu: readonly Dish[], gifts: readonly Taste[]): number[] => menu.map((d, k) => Math.max(0, d.need - amount(p, menu, k, gifts)));
/** Own things on the table; what the king brings lies beside it. */
export const laid = (p: Plan): number => p.dishes.flat().filter((id) => id < 100).length;
/** The best table one could set, for stand-ins and for the hint of the kitchen. */
export function table(y: Year, menu: readonly Dish[], gifts: readonly Taste[] = []): { plan: Plan; short: number } {
  const by = (t: Taste): number[] => y.friends.filter((i) => GUESTS[i].friend.taste === t).sort((a, b) => GUESTS[b].friend.n - GUESTS[a].friend.n), who = { a: by('a'), b: by('b'), c: by('c') }, memo = new Map<string, { miss: number; sets: number[][] }[]>();
  // For one taste and one sum of guests: the least that is missing with at most k own things.
  const line = (t: Taste, base: number): { miss: number; sets: number[][] }[] => {
    const key = t + base, old = memo.get(key); if (old) return old; const ids = [...y.things.filter((i) => GUESTS[i].thing.taste === t), ...gifts.map((g, i) => (g === t ? 100 + i : -1)).filter((i) => i >= 0)].sort((a, b) => worth(b) - worth(a)).slice(0, 9), ds = menu.map((d, k) => ({ k, need: d.need - base })).filter((d) => menu[d.k].taste === t), out: { miss: number; sets: number[][] }[] = Array.from({ length: 7 }, () => ({ miss: 1e9, sets: [] }));
    const pick: number[][] = [[]]; ids.forEach((_, i) => { pick.push([i]); for (let j = i + 1; j < ids.length; j++) pick.push([i, j]); }); const go = (n: number, used: number, own: number, miss: number, sets: number[][]): void => { if (miss >= out[own].miss) return; if (n === ds.length) { out[own] = { miss, sets: sets.map((s) => s.map((i) => ids[i])) }; return; } const need = Math.max(0, ds[n].need); let fit = 1e9; for (const s of pick) { if (s.some((i) => used & (1 << i))) continue; const v = s.reduce((q, i) => q + worth(ids[i]), 0); if (v >= need) { if (v > fit + 3) continue; fit = Math.min(fit, v); } const mine = own + s.filter((i) => ids[i] < 100).length; if (mine > 6) continue; go(n + 1, s.reduce((q, i) => q | (1 << i), used), mine, miss + Math.max(0, need - v), [...sets, s]); } }; go(0, 0, 0, 0, []); for (let k = 1; k < 7; k++) if (out[k - 1].miss <= out[k].miss) out[k] = out[k - 1]; memo.set(key, out); return out;
  };
  let best = 1e9, plan: Plan = { seats: [], dishes: menu.map(() => []) }; for (let a = 0; a <= Math.min(CHAIRS, who.a.length); a++) for (let b = 0; b <= Math.min(CHAIRS - a, who.b.length); b++) { const c = Math.min(CHAIRS - a - b, who.c.length), seats = [...who.a.slice(0, a), ...who.b.slice(0, b), ...who.c.slice(0, c)], l = TASTES.map((t) => line(t, seated(seats, t))); for (let i = 0; i < 7; i++) for (let j = 0; i + j <= TABLE && j < 7; j++) { const k = Math.min(6, TABLE - i - j), m = l[0][i].miss + l[1][j].miss + l[2][k].miss; if (m < best) { best = m; plan = { seats, dishes: menu.map(() => []) }; TASTES.forEach((t, q) => { const ks = menu.map((d, z) => (d.taste === t ? z : -1)).filter((z) => z >= 0); l[q][[i, j, k][q]].sets.forEach((s, z) => { plan.dishes[ks[z]] = s; }); }); } } } return { plan, short: best };
}
/** Which taste he missed most: that is what he brings next time. */
export function gift(p: Plan, menu: readonly Dish[], gifts: readonly Taste[]): Taste { const s = short(p, menu, gifts), n = TASTES.map((t) => s.reduce((q, v, k) => q + (menu[k].taste === t ? v : 0), 0)); return TASTES[n.indexOf(Math.max(...n))]; }

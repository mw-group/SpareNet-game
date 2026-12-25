// The rules of the table: every card is a basket. How heavy it is only its bearer knows; what its label is worth only the others see.
// Nobody may look at more than `look` hands out, the computer's people included. A step is a small piece of data (Act).
import type { Line } from './words';

export type Sheet = 'plain' | 'bitter' | 'wild';
export const SHEETS: Record<Sheet, number[]> = { plain: [-4, -3, -2, -1, 0, 1, 1, 2, 2, 3, 3, 4, 5], bitter: [-5, -4, -3, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6], wild: [-6, -4, -2, 0, 0, 0, 1, 1, 2, 3, 5, 7, 8] };
/** light: the lightest wins. last: what the last round counts. same: three more for every further one of a colour. low: who laid the lightest calls next. two: two people are called at once. */
export interface Rules { sheet: Sheet; light?: boolean; last?: number; same?: boolean; low?: boolean; two?: boolean; /** The first table: nobody claims anything yet. */ mute?: boolean }
export interface Table { name: Line; h: number; rules: Rules; /** Who sits there: number of the person and how often the hand slips, in percent. */ folk: [who: number, slip: number][] }
const T = (en: string, ja: string, zh: string, h: number, rules: Rules, folk: [number, number][]): Table => ({ name: [en, ja, zh], h: h, rules: rules, folk: folk });
/** 0 to 3 are beginners, 4 to 7 old hands. */
export const TABLES: Table[] = [
  T('Three at a small table', '三人の小さな席', '三个人的小桌', 4, { sheet: 'plain', mute: true }, [[0, 40], [3, 40]]), T('Bitter gourd, sweet melon', 'にがうりとメロン', '苦瓜和蜜瓜', 5, { sheet: 'plain' }, [[0, 30], [1, 20]]), T('A full table', '四人そろった', '四个人坐满', 5, { sheet: 'plain' }, [[2, 35], [1, 25], [3, 25]]), T('The light one wins', '軽いが勝ち', '轻的赢', 5, { sheet: 'plain', light: true }, [[0, 30], [2, 20], [3, 20]]), T('A bitter load', 'にがい荷', '苦的多', 5, { sheet: 'bitter' }, [[1, 25], [0, 15], [2, 15]]),
  T('Last round twice', '最後は二倍', '末趟加倍', 5, { sheet: 'plain', last: 2 }, [[3, 20], [1, 15], [0, 10]]), T('Birds of a colour', '同じ色なら三つ', '同色加三', 5, { sheet: 'plain', same: true }, [[2, 20], [3, 15], [1, 10]]), T('The lightest calls', '軽い人が指す', '最轻的来点', 5, { sheet: 'plain', low: true }, [[0, 15], [1, 10], [2, 10]]), T('Two at a time', '一度にふたつ', '一次点两件', 6, { sheet: 'plain', two: true }, [[3, 15], [0, 10], [4, 50]]), T('Great highs, deep lows', '山あり谷あり', '大起大落', 5, { sheet: 'wild' }, [[1, 10], [2, 10], [5, 50]]),
  T('Five on one bench', '五人でぎゅうぎゅう', '五个人挤一桌', 4, { sheet: 'plain' }, [[3, 15], [0, 10], [2, 10], [6, 50]]), T('A feather at the end', '最後の羽', '轻飘飘的末趟', 5, { sheet: 'plain', light: true, last: 2 }, [[1, 10], [3, 10], [7, 40]]), T('Two spoons of bitter water', 'にがい水を二さじ', '苦水两勺', 6, { sheet: 'bitter', two: true }, [[2, 10], [0, 5], [4, 40]]), T('One green, one grey', '新人ひとり、古株ひとり', '一个新手一个老手', 6, { sheet: 'wild', last: 2 }, [[3, 10], [5, 30]]), T('All the colours', '色とりどり', '花花绿绿', 6, { sheet: 'plain', same: true, low: true }, [[1, 10], [6, 40], [7, 40]]),
  T('Five bowls of bitter tea', 'にがいお茶を五杯', '五碗苦茶', 5, { sheet: 'bitter' }, [[0, 5], [2, 5], [4, 40], [5, 40]]), T('Feathers and cloth', '羽と布', '羽毛和布', 6, { sheet: 'wild', light: true, same: true }, [[3, 5], [6, 30], [7, 30]]), T('All on the last', '大とり', '压轴', 6, { sheet: 'plain', last: 3 }, [[4, 30], [5, 30], [6, 30]]), T('The eve of the fair', '市の前の晩', '赶集前夜', 5, { sheet: 'wild', two: true, last: 2 }, [[1, 0], [7, 30], [4, 20], [5, 20]]), T('The old table on the pass', '峠の古い席', '山口的老桌', 7, { sheet: 'plain' }, [[5, 10], [6, 10], [7, 10]]),
];
export const MARKS = 4, BELLS = 6;
export type Skill = 'mirror' | 'swap' | 'rope' | 'let' | 'stone';
export const SKILLS: { id: Skill; after: number; cost: number }[] = [{ id: 'mirror', after: 1, cost: 8 }, { id: 'swap', after: 3, cost: 10 }, { id: 'rope', after: 5, cost: 10 }, { id: 'let', after: 7, cost: 12 }, { id: 'stone', after: 9, cost: 12 }];
export const BASKETS: { id: string; after: number }[] = [{ id: 'cloth', after: 11 }, { id: 'reed', after: 13 }, { id: 'lacquer', after: 15 }, { id: 'vine', after: 16 }, { id: 'indigo', after: 17 }, { id: 'bells', after: 18 }], BASKET_COST = 6, TEA_COST = 4;
/** What a table asks: people times baskets, half as much again for every rule, four more for every old hand. */
export const asks = (t: Table): number => (t.folk.length + 1) * t.h * (1 + 0.5 * ((t.rules.light ? 1 : 0) + (t.rules.last ? 1 : 0) + (t.rules.same ? 1 : 0) + (t.rules.low ? 1 : 0) + (t.rules.two ? 1 : 0) + (t.rules.sheet !== 'plain' ? 1 : 0))) + 4 * t.folk.filter(([w]) => w > 3).length;

// ───────── one match ─────────

/** w weight, p price, c colour, out: already put down, seen: the bearer knows the price, chalk: how often it was pointed at and stayed. */
export interface Basket { w: number; p: number; c: number; out: boolean; seen: boolean; chalk: number }
export interface Down { seat: number; k: number }
/** How somebody called: which one or two baskets of a person, and what stood there to choose from. Everybody saw it. */
export interface Called { by: number; seat: number; ks: number[]; left: boolean[][] }
/** What a caller says: one of these. The bearer decides which of them comes down. */
export interface Point { seat: number; ks: number[] }
export type Phase = 'swap' | 'call' | 'pick' | 'lay' | 'let' | 'show' | 'pause' | 'over';
export interface Match { n: number; h: number; rules: Rules; hands: number; hand: number; round: number; phase: Phase; caller: number; turn: number; order: number[]; points: Point[]; down: Down[]; bags: Basket[][]; rest: { p: number; c: number }[]; now: number[]; sum: number[]; skill: (Skill | null)[]; used: boolean[]; /** Whether somebody has claimed a basket in this hand, and what came of it. */ claimed: number[]; calls: Called[]; /** What the hand mirror shows: the worst of the own ones. */ worst: number | null; seed: number; /** What the round that was just shown did. */ end: { win: number; worth: number; got: number; why: '' | 'rope' | 'let' | 'stone' } | null }
export type Act = { t: 'swap'; k: number } | { t: 'call'; to: Point[] } | { t: 'lay'; k: number } | { t: 'claim'; k: number } | { t: 'let'; yes: boolean } | { t: 'on' };

const next = (m: { seed: number }): number => { m.seed = (m.seed + 0x6d2b79f5) | 0; let t = Math.imul(m.seed ^ (m.seed >>> 15), 1 | m.seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const mixed = <V>(m: { seed: number }, a: V[]): V[] => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(next(m) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
export function open(n: number, h: number, rules: Rules, skill: (Skill | null)[], seed: number): Match {
  const m: Match = { n: n, h: h, rules: rules, hands: n === 5 ? 5 : 4, hand: 0, round: 0, phase: 'call', caller: 0, turn: 0, order: [], points: [], down: [], bags: [], rest: [], now: [], sum: Array(n).fill(0), skill: skill, used: [], claimed: [], calls: [], worst: null, seed: seed, end: null }; deal(m); return m;
}
function deal(m: Match): void {
  const all = m.n * m.h, sheets = Math.ceil(all / 13), tags: { p: number; c: number }[] = []; for (let i = 0; i < sheets; i++) SHEETS[m.rules.sheet].forEach((p, j) => tags.push({ p: p, c: (i * 13 + j) % 5 })); const cs = mixed(m, tags.map((t) => t.c)); tags.forEach((t, i) => { t.c = cs[i]; }); mixed(m, tags); const w = mixed(m, Array.from({ length: all }, (_, i) => i + 1));
  m.bags = Array.from({ length: m.n }, (_, s) => Array.from({ length: m.h }, (_, k) => { const t = tags[s * m.h + k]; return { w: w[s * m.h + k], p: t.p, c: t.c, out: false, seen: false, chalk: 0 }; })); m.rest = tags.slice(all).sort((a, b) => a.p - b.p);
  m.round = 0; m.now = Array(m.n).fill(0); m.used = Array(m.n).fill(false); m.claimed = Array(m.n).fill(0); m.points = []; m.down = []; m.calls = []; m.end = null; m.caller = (m.hand + 1) % m.n; m.worst = null; const glass = m.skill.indexOf('mirror'); if (glass >= 0) { const p = m.bags[glass].map((b) => b.p); m.worst = p.indexOf(Math.min(...p)); }
  const s = m.skill.indexOf('swap'); if (s >= 0) { m.phase = 'swap'; m.turn = s; } else { m.phase = 'call'; m.turn = m.caller; }
}
export const lastRound = (m: { round: number; h: number }): boolean => m.round === m.h - 1;
export function worth(m: Match, down: Down[] = m.down): number { let v = 0; const c = [0, 0, 0, 0, 0]; for (const d of down) { const b = m.bags[d.seat][d.k]; v += b.p; c[b.c]++; } if (m.rules.same) for (const q of c) if (q > 1) v += (q - 1) * 3; return lastRound(m) && m.rules.last ? v * m.rules.last : v; }
const ranked = (m: Match): Down[] => [...m.down].sort((a, b) => (m.bags[b.seat][b.k].w - m.bags[a.seat][a.k].w) * (m.rules.light ? -1 : 1));

/** What a wrong claim costs. A right one gives as many as there are other baskets still on the back. */
export const MISS = 2;
/** Once a hand, on the own turn: this one is the dearest of all I still carry and cannot read. The others can see it, so the answer comes at once. */
const dim = (b: Basket): boolean => !b.out && !b.seen;
export const canClaim = (m: Match, s: number): boolean => !m.rules.mute && m.turn === s && (m.phase === 'call' || m.phase === 'pick' || m.phase === 'lay') && !m.claimed[s] && m.bags[s].filter(dim).length > 1;
/** Two baskets of one person, or the last one; at a table for two calls the same at two people. */
export function fair(m: Match, to: Point[]): boolean { const need = m.rules.two ? 2 : 1; return to.length === need && (need === 1 || to[0].seat !== to[1].seat) && to.every((p) => { const g = m.bags[p.seat]; if (!g || p.seat === m.turn) return false; return p.ks.length === Math.min(2, g.filter((b) => !b.out).length) && p.ks.every((k, i) => g[k] && !g[k].out && p.ks.indexOf(k) === i); }); }
/** One step. What is not allowed does nothing. */
export function act(m: Match, a: Act): boolean {
  const s = m.turn;
  if (a.t === 'swap' && m.phase === 'swap') {
    const j = (s + 1) % m.n, mine = m.bags[s], theirs = m.bags[j]; if (!mine[a.k]) return false; const q = theirs.reduce((b, v, i) => v.p > theirs[b].p ? i : b, 0), x = mine[a.k], y = theirs[q]; x.seen = y.seen = true; mine[a.k] = y; theirs[q] = x; m.phase = 'call'; m.turn = m.caller; return true;
  }
  if (a.t === 'claim') { if (!canClaim(m, s) || !m.bags[s][a.k] || !dim(m.bags[s][a.k])) return false; const left = m.bags[s].filter(dim), top = Math.max(...left.map((b) => b.p)), ok = m.bags[s][a.k].p === top; m.claimed[s] = ok ? left.length - 1 : -MISS; m.now[s] += m.claimed[s]; if (ok) m.bags[s][a.k].seen = true; return true; }
  if (a.t === 'call' && m.phase === 'call') {
    if (!fair(m, a.to)) return false; for (const p of a.to) m.calls.push({ by: s, seat: p.seat, ks: [...p.ks], left: m.bags.map((g) => g.map((b) => !b.out)) }); m.points = a.to.map((p) => ({ seat: p.seat, ks: [...p.ks] }));
    m.order = a.to.map((p) => p.seat); const from = m.rules.two ? s : a.to[0].seat; for (let i = 1; i <= m.n; i++) { const q = (from + i) % m.n; if (!m.order.includes(q)) m.order.push(q); } m.phase = 'pick'; m.turn = m.order[0]; return true;
  }
  if (a.t === 'lay' && (m.phase === 'pick' || m.phase === 'lay')) {
    const b = m.bags[s][a.k]; if (!b || b.out) return false; if (m.phase === 'pick') { const ks = m.points[m.down.length].ks; if (!ks.includes(a.k)) return false; for (const k of ks) if (k !== a.k) m.bags[s][k].chalk++; }
    b.out = true; m.down.push({ seat: s, k: a.k }); m.order.shift(); if (m.order.length) { m.turn = m.order[0]; m.phase = m.down.length < m.points.length ? 'pick' : 'lay'; return true; } settle(m); return true;
  }
  if (a.t === 'let' && m.phase === 'let') { m.used[s] = m.used[s] || a.yes; finish(m, a.yes ? ranked(m)[1].seat : s, a.yes ? 'let' : ''); return true; }
  if (a.t === 'on' && m.phase === 'show') {
    const lay = m.rules.low ? [...m.down].sort((u, v) => m.bags[u.seat][u.k].w - m.bags[v.seat][v.k].w)[0].seat : m.end!.win; m.down = []; m.end = null; m.round++; m.caller = lay; if (m.round < m.h) { m.phase = 'call'; m.turn = lay; } else { m.sum = m.sum.map((v, i) => v + m.now[i]); m.phase = m.hand + 1 < m.hands ? 'pause' : 'over'; } return true;
  }
  if (a.t === 'on' && m.phase === 'pause') { m.hand++; deal(m); return true; }
  return false;
}
function settle(m: Match): void {
  const [a, b] = ranked(m), v = worth(m), A = m.bags[a.seat][a.k].w, B = m.bags[b.seat][b.k].w; if (m.skill[b.seat] === 'stone' && !m.used[b.seat] && Math.abs(A - B) === 1 && v >= 4) { m.used[b.seat] = true; finish(m, b.seat, 'stone'); return; }
  if (m.skill[a.seat] === 'let' && !m.used[a.seat] && v <= -3) { m.phase = 'let'; m.turn = a.seat; return; } finish(m, a.seat, '');
}
function finish(m: Match, win: number, why: '' | 'let' | 'stone'): void { const v = worth(m), rope = m.skill[win] === 'rope' && v < 0, got = rope ? Math.min(0, v + 3) : v; m.now[win] += got; m.phase = 'show'; m.end = { win: win, worth: v, got: got, why: rope ? 'rope' : why }; }
/** Marks of a finished match: three for the first, two for the second, one for everybody else; equal sums, equal marks. */
export const marks = (m: Match, seat: number): number => { const more = m.sum.filter((v) => v > m.sum[seat]).length; return more === 0 ? 3 : more === 1 ? 2 : 1; };

// ───────── what one of them may know ─────────

export interface Seen { w: number | null; p: number | null; c: number | null; out: boolean }
export interface Look { me: number; bags: Seen[][]; /** The prices still on the own back, without order. */ mine: number[]; /** Weights nobody has shown yet. */ heavy: number[] }
export function look(m: Match, me: number): Look {
  const shown = m.phase === 'show' || m.phase === 'pause' || m.phase === 'over' || m.phase === 'let', on = (s: number, k: number): boolean => m.down.some((d) => d.seat === s && d.k === k); const mine: number[] = [], heavy: number[] = [];
  const bags = m.bags.map((g, s) => g.map((b, k): Seen => { const open = b.out && (shown || !on(s, k)), w = s === me || open, p = s !== me || open || b.seen; if (!p) mine.push(b.p); if (!w) heavy.push(b.w); return { w: w ? b.w : null, p: p ? b.p : null, c: p ? b.c : null, out: b.out }; })); return { me: me, bags: bags, mine: mine.sort((a, b) => a - b), heavy: heavy.sort((a, b) => a - b) };
}

// ───────── the people of the computer ─────────

/** old: thinks through some possibilities; slip: how often the hand just takes anything; blind: does not ask what the calls say about its own back. */
export interface Hand { old: boolean; slip: number; blind?: boolean; fixed?: 'heavy' | 'light' | 'any' }
const free = (g: { out: boolean }[]): number[] => g.flatMap((b, k) => b.out ? [] : [k]);
/** The quick way of a beginner: worth two or more, then as strong as possible, else as weak as possible; calls what is dearest. */
function quick(m: Match, roll: () => number): Act {
  const s = m.turn;
  if (m.phase === 'call') { const all: [number, Point][] = []; m.bags.forEach((g, q) => { if (q === s) return; const ks = free(g).sort((a, b) => g[b].p - g[a].p).slice(0, 2); all.push([ks.reduce((t, k) => t + g[k].p, 0) + roll() * 0.1, { seat: q, ks: ks }]); }); all.sort((a, b) => b[0] - a[0]); return { t: 'call', to: all.slice(0, m.rules.two ? 2 : 1).map(([, p]) => p) }; }
  if (m.phase === 'pick') { const g = m.bags[s], k = [...m.points[m.down.length].ks].sort((a, b) => g[a].w - g[b].w); return { t: 'lay', k: m.rules.light ? k[0] : k[k.length - 1] }; }
  if (m.phase === 'lay') { const g = m.bags[s], k = free(g).sort((a, b) => g[a].w - g[b].w), v = m.down.reduce((t, d) => t + (d.seat === s ? 0 : m.bags[d.seat][d.k].p), 0), strong = v >= 2; return { t: 'lay', k: strong !== !!m.rules.light ? k[k.length - 1] : k[0] }; }
  if (m.phase === 'let') return { t: 'let', yes: true }; if (m.phase === 'swap') { const g = m.bags[s], k = free(g).sort((a, b) => g[a].w - g[b].w); return { t: 'swap', k: m.rules.light ? k[k.length - 1] : k[0] }; } return { t: 'on' };
}
const copy = (m: Match): Match => ({ ...m, bags: m.bags.map((g) => g.map((b) => ({ ...b }))), down: [...m.down], order: [...m.order], now: [...m.now], sum: m.sum, used: [...m.used], calls: [], claimed: m.claimed, points: m.points, end: m.end });
/** A table as it might be: own prices and other people's weights are dealt anew from what this one knows. */
function maybe(m: Match, me: number, L: Look, roll: () => number, blind: boolean): Match {
  const w = copy(m); w.skill = m.skill.map((v, i) => i === me ? v : null); const deck = <V>(a: V[]): V[] => { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(roll() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }, open: Basket[] = []; const at: number[] = []; w.bags[me].forEach((b, k) => { if (L.bags[me][k].p === null) { open.push(b); at.push(k); } });
  // Own prices: many deals, and one of them drawn by how well it fits to the way the others have pointed.
  const tries = blind ? 1 : 24, deals: number[][] = [], fit: number[] = []; for (let i = 0; i < tries; i++) { const p = deck(L.mine), mine = (k: number): number => { const j = at.indexOf(k); return j >= 0 ? p[j] : m.bags[me][k].p; }; let v = 1; if (!blind) { for (const c of m.calls) if (c.by !== me) { const worth = (s: number, k: number): number => s === me ? mine(k) : m.bags[s][k].p, own = c.left[me].flatMap((on, k) => on ? [mine(k)] : []).sort((a, b) => b - a); if (c.seat === me) { const low = Math.min(...c.ks.map(mine)); v *= 0.4 ** c.left[me].filter((on, k) => on && !c.ks.includes(k) && mine(k) > low).length; } else if (own[0] + (own[1] ?? 0) > c.ks.reduce((t, k) => t + worth(c.seat, k), 0) + 1) v *= 0.55; } if (m.worst !== null && m.skill[me] === 'mirror') { const u = m.bags[me].map((_, k) => mine(k)); if (u[m.worst] > Math.min(...u)) v *= 0.001; } } deals.push(p); fit.push(v); }
  let at0 = roll() * fit.reduce((a, b) => a + b, 0), pick = 0; while (pick < tries - 1 && (at0 -= fit[pick]) > 0) pick++; const best = deals[pick]; open.forEach((b, i) => { b.p = best[i]; });
  const heavy = deck(L.heavy); let q = 0; w.bags.forEach((g, s) => { if (s !== me) g.forEach((b, k) => { if (L.bags[s][k].w === null) b.w = heavy[q++]; }); }); return w;
}
const playOut = (w: Match, me: number, roll: () => number): number => { let guard = 0; while (w.phase !== 'pause' && w.phase !== 'over' && guard++ < 99) { if (w.phase === 'lay' && w.turn !== me) { // the others do not sort by weight in a dealt-anew table
      const g = w.bags[w.turn], k = free(g).sort((a, b) => g[a].w - g[b].w), v = w.down.reduce((t, d) => t + w.bags[d.seat][d.k].p, 0); act(w, { t: 'lay', k: (v >= 2) !== !!w.rules.light ? k[k.length - 1] : k[0] }); } else act(w, w.phase === 'show' ? { t: 'on' } : quick(w, roll)); } const mine = w.now[me]; return mine - (w.now.reduce((a, b) => a + b, 0) - mine) / (w.n - 1); };
/** The basket this one would claim now, if the chance is good enough. */
export function claim(m: Match, s: number, L: Look, roll: () => number, blind: boolean): number | null { const left = free(m.bags[s]).filter((k) => !m.bags[s][k].seen), hits = new Map<number, number>(), runs = 30; for (let i = 0; i < runs; i++) { const g = maybe(m, s, L, roll, blind).bags[s], top = Math.max(...left.map((k) => g[k].p)); for (const k of left) if (g[k].p === top) hits.set(k, (hits.get(k) ?? 0) + 1 / runs); } const [k, p] = [...hits].sort((a, b) => b[1] - a[1])[0], gain = p * (left.length - 1) - (1 - p) * MISS; return gain > 0.45 ? k : null; }
/** What the one whose turn it is does. */
export function decide(m: Match, hand: Hand, roll: () => number, worlds = 12): Act {
  const s = m.turn; if (m.phase === 'show' || m.phase === 'pause' || m.phase === 'over') return { t: 'on' }; const L = look(m, s), all: Act[] = [], pairs = (q: number): Point[] => { const k = free(m.bags[q]); return k.length < 2 ? [{ seat: q, ks: k }] : k.flatMap((a, i) => k.slice(i + 1).map((b) => ({ seat: q, ks: [a, b] }))); };
  if (hand.old && !hand.fixed && canClaim(m, s)) { const c = claim(m, s, L, roll, !!hand.blind); if (c !== null && roll() * 100 >= hand.slip) return { t: 'claim', k: c }; } else if (!hand.old && !hand.fixed && canClaim(m, s)) { const g = m.bags[s], k = free(g).find((i) => g[i].chalk > 1 && !g[i].seen); if (k !== undefined && roll() < 0.6) return { t: 'claim', k: k }; }
  if (m.phase === 'call') { const one = m.bags.flatMap((_, q) => q === s ? [] : pairs(q)); if (!m.rules.two) for (const p of one) all.push({ t: 'call', to: [p] }); else { const v = (p: Point): number => p.ks.reduce((t, k) => t + m.bags[p.seat][k].p, 0), few = m.bags.flatMap((_, q) => q === s ? [] : pairs(q).sort((a, b) => v(b) - v(a)).filter((_, i, a) => i < 2 || i === a.length - 1)); for (const a of few) for (const b of few) if (a.seat < b.seat) all.push({ t: 'call', to: [a, b] }); } } else if (m.phase === 'pick') for (const k of m.points[m.down.length].ks) all.push({ t: 'lay', k: k }); else if (m.phase === 'lay') for (const k of free(m.bags[s])) all.push({ t: 'lay', k: k }); else if (m.phase === 'let') all.push({ t: 'let', yes: true }, { t: 'let', yes: false }); else m.bags[s].forEach((_, k) => all.push({ t: 'swap', k: k }));
  if (hand.fixed && m.phase === 'lay') { const g = m.bags[s], k = free(g).sort((a, b) => g[a].w - g[b].w); return { t: 'lay', k: hand.fixed === 'heavy' ? k[k.length - 1] : hand.fixed === 'light' ? k[0] : k[Math.floor(roll() * k.length)] }; }
  if (hand.fixed || roll() * 100 < hand.slip) return all[Math.floor(roll() * all.length)]; if (!hand.old) return quick(m, roll);
  // Many ways to call two: only the dearest and the worst few are thought through.
  let few = all; if (all.length > 14) { const v = (a: Act): number => a.t === 'call' ? a.to.reduce((t, d) => t + d.ks.reduce((u, k) => u + m.bags[d.seat][k].p, 0), 0) : 0; const by = [...all].sort((a, b) => v(b) - v(a)); few = [...by.slice(0, 9), ...by.slice(-5)]; }
  const sum = few.map(() => 0); for (let i = 0; i < worlds; i++) { const w = maybe(m, s, L, roll, !!hand.blind); few.forEach((a, j) => { const c = copy(w); act(c, a); sum[j] += playOut(c, s, roll); }); } let b = 0; sum.forEach((v, j) => { if (v > sum[b]) b = j; }); return few[b];
}

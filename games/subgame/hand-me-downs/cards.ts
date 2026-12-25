// Hand-Me-Downs: the rules. 36 cards, three hands, up to four seasons; what you win in one season is your hand in the next.
// Whole numbers only and no pictures. Every move is a small object, so that a trip over a line could carry it later.
export type Seat = 0 | 1 | 2; export type Season = 0 | 1 | 2 | 3;
export const SWEATER = 0, HAND = 12;
/** Card 0..35: kind 0 sweater, 1 scarf, 2 glove, 3 boot; number 1..9. */
export const kindOf = (c: number): number => (c / 9) | 0; export const size = (c: number): number => (c % 9) + 1;
export type Move = { t: 'play'; c: number; pin?: boolean } | { t: 'bid'; n: number } | { t: 'keep'; cards: number[] } | { t: 'take'; cards: number[] } | { t: 'swap'; yes: boolean };
export type Phase = 'swap' | 'bid' | 'play' | 'keep' | 'take' | 'end';
export interface Laid { w: number; c: number; up: number }
export interface Game {
  seasons: Season[]; at: number; phase: Phase; hand: number[][]; pile: number[][]; won: number[]; trick: Laid[]; turn: number; lead: number; bid: number[]; pool: number[];
  score: number[][]; /** things of the first seat: 0 pin, 1 chest, 2 tape */ gifts: number[]; pin: boolean; /** how many seasons a card has been with its owner */ age: number[]; dealer: number; queue: number[]; /** who is known to hold a card, -1 nobody knows */ seen: number[]; no: boolean[][];
}
export const season = (g: Game): Season => g.seasons[Math.min(g.at, g.seasons.length - 1)];
export const next = (g: Game): Season | -1 => (g.at + 1 < g.seasons.length ? g.seasons[g.at + 1] : -1);
const sum = (a: number[]): number => a.reduce((x, c) => x + size(c), 0);
/** Shuffled until no hand is more than eight ahead of another. */
export function deal(rnd: () => number): number[][] { for (;;) { const d = Array.from({ length: 36 }, (_, i) => i); for (let i = 35; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [d[i], d[j]] = [d[j], d[i]]; } const h = [0, 1, 2].map((w) => d.slice(w * 12, w * 12 + 12)), s = h.map(sum); if (Math.max(...s) - Math.min(...s) <= 8) return h; } }
export function open(hands: number[][], seasons: Season[], dealer: number, gifts: number[] = []): Game {
  const g: Game = { seasons, at: 0, phase: 'play', hand: hands.map((h) => h.slice()), pile: [[], [], []], won: [0, 0, 0], trick: [], turn: (dealer + 1) % 3, lead: (dealer + 1) % 3, bid: [-1, -1, -1], pool: [], score: [], gifts, pin: false, age: Array(36).fill(0), dealer, queue: [], seen: Array(36).fill(-1), no: [[], [], []].map(() => [false, false, false, false]) }; begin(g); return g;
}
export const copy = (g: Game): Game => ({ ...g, hand: g.hand.map((h) => h.slice()), pile: g.pile.map((h) => h.slice()), won: g.won.slice(), trick: g.trick.map((l) => ({ ...l })), bid: g.bid.slice(), pool: g.pool.slice(), score: g.score.map((s) => s.slice()), age: g.age.slice(), queue: g.queue.slice(), seen: g.seen.slice(), no: g.no.map((n) => n.slice()) });
function begin(g: Game): void { const s = season(g); g.won = [0, 0, 0]; g.pile = [[], [], []]; g.trick = []; g.bid = [-1, -1, -1]; g.no = [0, 1, 2].map(() => [false, false, false, false]); if (s === 1 && g.gifts.includes(1) && g.hand[0].some((c) => kindOf(c) === SWEATER)) { g.phase = 'swap'; g.queue = [0]; return; } if (s === 3) { g.phase = 'bid'; g.queue = [0, 1, 2]; return; } g.phase = 'play'; g.queue = []; }
/** Whose answers the table is waiting for. */
export const waiting = (g: Game): number[] => (g.phase === 'play' ? [g.turn] : g.phase === 'end' ? [] : g.phase === 'take' ? g.queue.slice(0, 1) : g.queue);
export function legal(g: Game, w: number): number[] { const h = g.hand[w]; if (!g.trick.length) return h; const k = kindOf(g.trick[0].c), same = h.filter((c) => kindOf(c) === k); return same.length ? same : h; }
/** Which of the cards on the table takes the trick. A pinned card also beats its equal. */
export function best(t: Laid[]): number { let b = 0; for (let i = 1; i < t.length; i++) if (kindOf(t[i].c) === kindOf(t[0].c) && size(t[i].c) + t[i].up * 1.5 > size(t[b].c) + t[b].up * 1.5) b = i; return b; }
export function points(s: Season, won: number, sweaters: number, bid: number, tape = false): number { if (s === 0) return won; if (s === 1) return Math.max(0, 6 - sweaters); if (s === 2) return won <= 3 ? 6 - won : 0; const d = Math.abs(won - bid); return d === 0 ? 10 : d === 1 ? (tape ? 8 : 6) : d === 2 ? 3 : 0; }
export const total = (g: Game): number[] => [0, 1, 2].map((w) => g.score.reduce((a, s) => a + s[w], 0));
/** The two that change places through the chest: the biggest two sweaters against the left neighbour's smallest two of other kinds. */
export function chest(g: Game): [number[], number[]] { const a = g.hand[0].filter((c) => kindOf(c) === SWEATER).sort((x, y) => size(y) - size(x)).slice(0, 2), b = g.hand[1].filter((c) => kindOf(c) !== SWEATER).sort((x, y) => size(x) - size(y)).slice(0, a.length); return [a.slice(0, b.length), b]; }
export function move(g: Game, w: number, m: Move): void {
  if (m.t === 'play') { const h = g.hand[w]; h.splice(h.indexOf(m.c), 1); if (g.trick.length && kindOf(m.c) !== kindOf(g.trick[0].c)) g.no[w][kindOf(g.trick[0].c)] = true; if (m.pin) g.pin = true; g.trick.push({ w, c: m.c, up: m.pin ? 1 : 0 }); g.turn = (w + 1) % 3; return; }
  if (m.t === 'swap') { if (m.yes) { const [a, b] = chest(g); g.hand[0] = g.hand[0].filter((c) => !a.includes(c)).concat(b); g.hand[1] = g.hand[1].filter((c) => !b.includes(c)).concat(a); for (const c of a) { g.seen[c] = 1; g.age[c] = 0; } for (const c of b) { g.seen[c] = 0; g.age[c] = 0; } } g.phase = 'play'; g.queue = []; return; }
  g.queue = g.queue.filter((q) => q !== w);
  if (m.t === 'bid') { g.bid[w] = m.n; if (!g.queue.length) g.phase = 'play'; return; }
  if (m.t === 'keep') { const out = g.pile[w].filter((c) => !m.cards.includes(c)); g.pool.push(...out); for (const c of out) g.seen[c] = -2; g.hand[w] = m.cards.slice(); if (!g.queue.length) takers(g); return; }
  g.pool = g.pool.filter((c) => !m.cards.includes(c)); for (const c of m.cards) { g.seen[c] = w; g.age[c] = 0; } g.hand[w].push(...m.cards); if (!g.queue.length) turnOver(g);
}
/** Three cards lie there: who takes them. Call it when the trick is full. */
export function sweep(g: Game): Laid { const l = g.trick[best(g.trick)]; for (const t of g.trick) { g.pile[l.w].push(t.c); g.age[t.c] = t.w === l.w ? g.age[t.c] + 1 : 0; g.seen[t.c] = l.w; } g.won[l.w]++; g.trick = []; g.lead = g.turn = l.w; if (!g.hand[0].length && !g.hand[1].length && !g.hand[2].length) finish(g); return l; }
export const sweaters = (p: number[]): number => p.reduce((a, c) => a + (kindOf(c) === SWEATER ? 1 : 0), 0);
function finish(g: Game): void { const s = season(g); g.score.push([0, 1, 2].map((w) => points(s, g.won[w], sweaters(g.pile[w]), g.bid[w], w === 0 && g.gifts.includes(2)))); if (g.at + 1 >= g.seasons.length) { g.phase = 'end'; return; } g.pool = []; g.hand = g.pile.map((p) => (p.length <= HAND ? p.slice() : [])); g.queue = [0, 1, 2].filter((w) => g.pile[w].length > HAND); g.phase = 'keep'; if (!g.queue.length) takers(g); }
function takers(g: Game): void { g.queue = [0, 1, 2].filter((w) => g.hand[w].length < HAND).sort((a, b) => g.won[a] - g.won[b] || ((a - g.dealer + 2) % 3) - ((b - g.dealer + 2) % 3)); g.phase = 'take'; if (!g.queue.length) turnOver(g); }
function turnOver(g: Game): void { let f = 0; for (let k = 0; k < 3; k++) { const w = (g.dealer + 1 + k) % 3; if (k === 0 || g.won[w] < g.won[f]) f = w; } g.lead = g.turn = f; g.at++; g.pool = []; begin(g); }

// ---- the others at the table ----
export interface Mind { /** how often a card goes down without a thought */ slip: number; /** how many cards it remembers, 0..1 */ memo: number; /** looks one season on, 0..1 */ far: number; /** counts the last tricks through */ last: number; /** likes tricks in spring */ grab: number; /** keeps out of trouble in summer and autumn */ dodge: number; /** only ever says 3 or 4 */ flat: boolean; /** leads small sweaters */ wool: boolean; /** misses its own number by this much */ vague: number; /** in winter plays against the highest number */ spite: boolean; /** keeps low cards */ low: boolean }
/** Tuned by thousands of games, so that the number means what it says: +162 against two others takes first place 56 times in 100. */
const LADDER = [[650, 0], [790, 0.19], [886, 0.377], [1010, 0.566], [1097, 0.755], [1160, 1]]; const skill = (p: number): number => { for (let i = 1; i < LADDER.length; i++) if (p < LADDER[i][0]) { const [a, x] = LADDER[i - 1], [b, y] = LADDER[i]; return Math.max(0, x + ((p - a) / (b - a)) * (y - x)); } return 1; };
export const mind = (power: number, x: Partial<Mind> = {}): Mind => { const k = skill(power), t = Math.max(0, Math.min(1, (power - 1165) / 85)); return { slip: 0.8 * (1 - k) ** 1.2, memo: k * 0.6 + t * 0.4, far: k * 0.5 + t * 0.5, last: power < 1185 ? 0 : power < 1220 ? 3 : 5, grab: 0, dodge: 0, flat: false, wool: false, vague: 1.6 * (1 - k) + 0.5 * (1 - t), spite: false, low: false, ...x }; };
/** How welcome a card is in the season s. */
export function welcome(c: number, s: Season, low = false): number { const n = size(c), k = kindOf(c); if (s === 0) return n; if (s === 1) return (k === SWEATER ? 3.2 - n * 1.25 : 4 - n * 0.55) + (low ? -n * 0.2 : 0); if (s === 2) return 5 - n; return low ? 5 - n : Math.abs(n - 4.6) * 1.1 + n * 0.12; }
const EXPECT = [0, 0, 0.02, 0.05, 0.1, 0.2, 0.36, 0.56, 0.77, 0.95];
export const expect = (h: number[]): number => { let a = 0; for (let k = 0; k < 4; k++) { const mine = h.filter((c) => kindOf(c) === k).sort((x, y) => x - y); for (const c of mine) a += EXPECT[size(c)]; if (mine.length > 5) a += (mine.length - 5) * 0.35; } return a; };
/** How much seat w wants this trick now: above nought to take it. */
function wish(g: Game, w: number, m: Mind, lies: Laid[]): number {
  const s = season(g), n = next(g); let v = 0;
  if (s === 0) { v = 1 + m.grab; if (n >= 0) for (const l of lies) v += m.far * 0.07 * welcome(l.c, n as Season); }
  else if (s === 1) { let bad = 0; for (const l of lies) if (kindOf(l.c) === SWEATER) bad++; const left = 6 - sweaters(g.pile[w]); v = -Math.min(bad, Math.max(0, left)) * (1 + m.dodge) - 0.12 - m.far * 0.12; if (left <= 0) v = 0.05; }
  else if (s === 2) { v = g.won[w] < 3 ? -1 - m.dodge : g.won[w] === 3 ? -3 : 0.02; }
  else { const need = g.bid[w] - g.won[w], left = g.hand[w].length; v = need > 0 ? (need >= left ? 1.6 : 1) : need === 0 ? -1.3 : need > -3 ? -0.8 : 0.02; if (m.spite && need !== 0 && lies.length) { const top = g.bid.indexOf(Math.max(...g.bid)); if (top !== w && lies[best(lies)].w === top) v += 0.4; } }
  return v;
}
/** One look at the table: the best card by simple reckoning. `holds(c, who)` = how likely who has c. */
function quick(g: Game, w: number, m: Mind, holds: (c: number, who: number) => number): number {
  const can = legal(g, w), s = season(g); if (can.length === 1) return can[0]; let top = -1e9, pick = can[0]; const after = 2 - g.trick.length;
  for (const c of can) {
    const lies = g.trick.concat({ w, c, up: 0 }), k = kindOf(lies[0].c); let p = lies[best(lies)].w === w ? 1 : 0;
    if (p) for (let j = 1; j <= after; j++) { const o = (w + j) % 3; let none = 1; for (let n = size(c) + 1; n <= 9; n++) none *= 1 - holds(k * 9 + n - 1, o); p *= none + (1 - none) * 0.12; }
    const v = wish(g, w, m, lies); let x = v * p; const n = size(c);
    if (s === 0) x -= n * 0.035 * (p > 0.5 ? 0.6 : 1); else if (s === 1) { x += (1 - p) * (kindOf(c) === SWEATER ? 0.35 + n * 0.05 : n * 0.045); if (!g.trick.length && kindOf(c) === SWEATER && n <= 3) x += m.wool ? 0.5 : 0.12; } else if (s === 2) x += (1 - p) * n * 0.06; else x += v > 0 ? -(1 - p) * n * 0.05 : (1 - p) * n * 0.06;
    if (x > top) { top = x; pick = c; }
  }
  return pick;
}
const real = (g: Game) => (c: number, o: number): number => (g.hand[o].includes(c) ? 1 : 0);
/** What seat w may believe: cards seen going to somebody are remembered with the chance memo (the same card always the same way in a season). */
function belief(g: Game, w: number, m: Mind): (c: number, o: number) => number { const gone = new Set<number>(); for (const p of g.pile) for (const c of p) gone.add(c); for (const l of g.trick) gone.add(l.c); for (const c of g.hand[w]) gone.add(c); const know = (c: number): boolean => g.seen[c] >= 0 && ((c * 7919 + g.at * 104729 + w * 613 + 37) % 101) / 101 < m.memo; return (c, o) => { if (gone.has(c) || (m.memo > 0.3 && g.no[o][kindOf(c)])) return 0; if (know(c)) return g.seen[c] === o ? 1 : 0; const p = (o + 1) % 3 === w ? (o + 2) % 3 : (o + 1) % 3, a = g.hand[o].length, b = g.hand[p].length; return m.memo > 0.3 && g.no[p][kindOf(c)] ? 1 : a / Math.max(1, a + b); }; }
/** A way the hidden cards could lie. */
function guess(g: Game, w: number, hold: (c: number, o: number) => number, rnd: () => number): Game { const q = copy(g), o = (w + 1) % 3, p = (w + 2) % 3, all = [...g.hand[o], ...g.hand[p]], a: number[] = [], b: number[] = []; const free: number[] = []; for (const c of all) { const x = hold(c, o); if (x >= 1) a.push(c); else if (x <= 0) b.push(c); else free.push(c); } for (let i = free.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [free[i], free[j]] = [free[j], free[i]]; } for (const c of free) (a.length < g.hand[o].length ? a : b).push(c); while (a.length > g.hand[o].length) b.push(a.pop()!); while (b.length > g.hand[p].length) a.push(b.pop()!); q.hand[o] = a; q.hand[p] = b; return q; }
export const PLAIN = mind(1165, { slip: 0 });
/** Plays the season to its end with everybody reckoning simply. */
function runOut(g: Game): void { const at = g.at; while (g.phase === 'play' && g.at === at) { if (g.trick.length === 3) { sweep(g); continue; } move(g, g.turn, { t: 'play', c: quick(g, g.turn, PLAIN, real(g)) }); } }
export function think(g: Game, w: number, m: Mind, rnd: () => number): Move {
  if (g.phase === 'swap') return { t: 'swap', yes: sweaters(g.hand[w]) >= 3 || g.hand[w].some((c) => kindOf(c) === SWEATER && size(c) > 6) };
  if (g.phase === 'bid') { let n = expect(g.hand[w]) + (rnd() + rnd() - 1) * m.vague * 1.6; if (m.flat) n = Math.max(3, Math.min(4, n)); return { t: 'bid', n: Math.max(0, Math.min(12, Math.round(n))) }; }
  if (g.phase === 'keep' || g.phase === 'take') { const s = next(g) as Season, from = g.phase === 'keep' ? g.pile[w] : g.pool, n = g.phase === 'keep' ? HAND : HAND - g.hand[w].length, list = from.map((c) => ({ c, v: (rnd() < m.slip ? (rnd() < 0.5 ? size(c) : rnd() * 9) : welcome(c, s, m.low)) + rnd() * 0.3 })).sort((a, b) => b.v - a.v).slice(0, n).map((x) => x.c); return { t: g.phase, cards: list }; }
  const can = legal(g, w); let c: number;
  if (can.length === 1) c = can[0];
  else if (rnd() < m.slip) c = can[Math.floor(rnd() * can.length)];
  else { const hold = belief(g, w, m); if (m.last >= g.hand[w].length) { const val = can.map(() => 0); for (let i = 0; i < 14; i++) { const q = guess(g, w, hold, rnd); can.forEach((x, j) => { const z = copy(q), at = z.at; move(z, w, { t: 'play', c: x }); runOut(z); const p = z.score[at], o = Math.max(p[(w + 1) % 3], p[(w + 2) % 3]); val[j] += p[w] - o * 0.25; }); } c = can[val.indexOf(Math.max(...val))]; } else c = quick(g, w, m, hold); }
  if (w === 0 && season(g) === 3 && g.gifts.includes(0) && !g.pin && g.trick.length === 2 && g.won[0] < g.bid[0]) { const t = g.trick, b = t[best(t)], up = can.filter((x) => kindOf(x) === kindOf(t[0].c)).find((x) => size(x) < size(b.c) && size(x) + 1 >= size(b.c)); if (up !== undefined && !can.some((x) => kindOf(x) === kindOf(t[0].c) && size(x) > size(b.c))) return { t: 'play', c: up, pin: true }; }
  return { t: 'play', c };
}
/** Lets the minds play on until the end. */
export function finishOff(g: Game, minds: Mind[], rnd: () => number): Game { while (g.phase !== 'end') { if (g.phase === 'play' && g.trick.length === 3) { sweep(g); continue; } const w = waiting(g)[0]; move(g, w, think(g, w, minds[w], rnd)); } return g; }
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---- the road: fourteen tables ----
/** Everybody who may sit there: 0 little sister, 1 Beans, 2 big sister, 3 Beans's brother, 4 the postman, 5 the tailor, 6 his prentice, 7 and 8 two cousins, 9 and 10 the tea-house twins, 11 the book-keeper, 12 uncle, 13 aunt, 14 Grandma. */
export interface Place { who: [number, number]; seasons: Season[]; power: [number, number]; ways: [Partial<Mind>, Partial<Mind>] }
const t = (a: number, b: number, pa: number, pb: number, wa: Partial<Mind> = {}, wb: Partial<Mind> = {}, seasons: Season[] = [0, 1, 2, 3]): Place => ({ who: [a, b], seasons, power: [pa, pb], ways: [wa, wb] });
export const TABLES: Place[] = [
  t(0, 1, 890, 910, { grab: 0.6 }, { grab: 0.5 }, [0, 1]), t(0, 2, 890, 990, { grab: 0.6 }, { dodge: 0.6 }, [0, 1, 2]), t(1, 3, 940, 1020, { grab: 0.6 }, { grab: 0.7 }), t(2, 4, 1000, 1020, { dodge: 0.6 }, { dodge: 0.8 }), t(5, 6, 1060, 1020, { flat: true }, { flat: true }),
  t(7, 8, 1070, 1070, { memo: 1 }, { memo: 1 }), t(9, 10, 1110, 1090, { grab: -0.7, memo: 1 }, { grab: -0.7 }), t(2, 5, 1120, 1120, { wool: true, dodge: 0.4 }, { wool: true, vague: 0.6 }), t(11, 4, 1150, 1130, { vague: 0 }, { vague: 0.2, dodge: 0.5 }), t(12, 13, 1160, 1160, { low: true }, { low: true }),
  t(11, 9, 1185, 1175, { spite: true, vague: 0 }, { spite: true }), t(7, 6, 1190, 1190, { grab: 0.5 }, { dodge: 0.5, vague: 0.4 }), t(2, 11, 1200, 1200, { last: 3 }, { last: 3 }), t(14, 0, 1270, 1160, { slip: 0, last: 5 }, { grab: 0.4, slip: 0.12 })];
/** `odd` = the other game of a pair: at table twelve the two change their tempers. */
export const minds = (i: number, odd = 0): Mind[] => { const p = TABLES[i], w = i === 11 && odd ? [p.ways[1], p.ways[0]] : p.ways; return [mind(1165), mind(p.power[0], w[0]), mind(p.power[1], w[1])]; };
export const wage = (i: number, first: boolean, again = false): number => Math.round((30 + 5 * (i + 1)) * (first ? 1 : 0.5) * (again ? 0.6 : 1));
export const PRICE = [120, 350, 650];
/** A pack that is the same for everybody in that week, against two good players. */
export const pack = (week: number): { hands: number[][]; minds: Mind[]; rnd: () => number } => ({ hands: deal(dice(week * 7717 + 11)), minds: [mind(1165), mind(1160), mind(1160)], rnd: dice(week * 31 + 5) });
/** Another way of keeping: plays the rest many times and says how many points a game the first seat gains or loses on average. */
export function whatIf(at: Game, mine: number[], others: Mind[], n: number, rnd: () => number): number { let a = 0; for (let i = 0; i < n; i++) { const g = copy(at); move(g, 0, { t: g.phase as 'keep' | 'take', cards: mine }); finishOff(g, [PLAIN, others[1], others[2]].map((m) => ({ ...m, last: 0 })), rnd); a += total(g)[0]; } return a / n; }

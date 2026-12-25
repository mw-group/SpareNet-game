// One man, one vote. A voyage is plain data; every act is a small function on it, so the same rules serve the game and the made-up captains.
export type Thing = 'eat' | 'gold' | 'rest' | 'risk' | 'way';
export const THINGS: Thing[] = ['eat', 'gold', 'rest', 'risk', 'way'];
type Five = [number, number, number, number, number];
/** The crew: how much each cares about eating, gold, rest, risk, the way. */
export const CREW: Five[] = [[2, 0, 0, -1, 0], [0, 2, 0, -1, 0], [0, 0, 2, 0, -1], [0, 0, -1, 2, 0], [0, -1, 0, 0, 2], [1, 0, 1, -2, 0], [-1, 1, 0, 1, 0], [0, 0, -1, 0, 2], [0, 1, 1, -1, 0], [1, 0, 1, 0, -1], [0, 1, -1, 1, 0], [1, 1, -1, 0, 0], [-1, 0, 1, 1, 0], [0, -1, 1, 0, 1], [2, -1, 0, 0, 0], [0, 3, -1, 0, -1], [0, 0, 1, -2, 1], [0, 0, 0, 1, 1]];
export const COOK = 0, CLERK = 1, SLEEPY = 2, LAD = 3, HELM = 4, HOMESICK = 7, SINGER = 9;
/** The proposals: food, gold, hull, way; and what each carries of the five things. */
export interface Plan { food: number; gold: number; ship: number; way: number; five: Five }
const p = (food: number, gold: number, ship: number, way: number, ...five: number[]): Plan => ({ food, gold, ship, way, five: five as unknown as Five });
export const PLANS: Plan[] = [
  p(0, 0, 0, 2, 0, 0, -1, 0, 2), p(0, 0, -2, 4, 0, 0, 0, 2, 1), p(-1, 0, 0, 2, 0, 0, 1, -1, 0), p(0, 0, -1, 3, 0, 0, -2, 0, 2), p(1, 0, 0, 1, 0, 0, 0, 0, 1), p(0, 3, -3, 3, 0, 1, 0, 2, 1), p(3, 0, 0, 0, 1, 0, 0, 0, -1), p(4, 0, 0, -1, 2, 0, 0, 1, -1), p(2, 0, 0, 0, -2, 0, 0, 0, 0), p(-3, 0, 0, 0, 2, 0, 1, 0, 0),
  p(0, 0, 3, 0, 0, 0, -1, -1, 0), p(0, 0, 4, 0, 0, 0, 0, -1, 0), p(0, -2, 5, 0, 0, -2, 1, -1, 0), p(0, 4, -1, 0, 0, 2, -1, 1, 0), p(0, 5, -2, 1, 0, 2, 0, 2, 0), p(-3, 4, 0, 0, -1, 2, 0, 0, 0), p(-1, 4, 0, -1, 0, 2, -1, 0, -1), p(0, -3, 0, 0, 0, 3, 0, 0, 0), p(0, 0, 0, 0, 0, 0, 2, 0, -1), p(0, 0, 0, 0, 0, 0, 1, 0, 0),
];
export const NIGHT = 3, FEAST = 9, REPAIR = 10, HOLIDAY = 18;
export interface Route { crew: number; way: number; gold: number; food: number; ship: number; leak: number; cards: number; seats: boolean; sugar: number; share: number }
const q = (crew: number, way: number, gold: number, food: number, ship: number, leak: number, cards: number, seats: boolean, sugar: number, share: number): Route => ({ crew, way, gold, food, ship, leak, cards, seats, sugar, share });
export const ROUTES: Route[] = [q(5, 6, 2, 8, 6, 0, 4, false, 0, 3), q(5, 8, 5, 8, 6, 0, 4, false, 0, 5), q(7, 11, 7, 8, 6, 0, 4, true, 0, 7), q(7, 13, 9, 8, 6, 0, 4, true, 2, 9), q(9, 15, 11, 8, 7, 3, 4, true, 2, 11), q(9, 17, 12, 9, 7, 4, 3, true, 2, 12), q(9, 21, 16, 9, 8, 3, 4, true, 2, 16), q(9, 26, 20, 9, 8, 2, 4, true, 2, 20)];
export type Hat = 'fish' | 'sugar' | 'saw' | 'chart' | 'felt' | 'wine';
export const HATS: Hat[] = ['fish', 'sugar', 'saw', 'chart', 'felt', 'wine'];
export const HATPRICE: Record<Hat, number> = { fish: 6, sugar: 8, saw: 10, chart: 12, felt: 14, wine: 16 };

/** Small seeded dice: the same code gives a friend the same voyage. */
export const dice = (seed: number): (() => number) => { let a = (seed ^ 0x9e3779b9) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const shuffled = (n: number, r: () => number): number[] => { const l = Array.from({ length: n }, (_, i) => i); for (let i = n - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };

export interface Day { cards: number[]; up: number; need: number; passed: boolean; /** Who had an own wish of no, or looked left and right in vain. */ no: number[]; /** Two chairs whose exchange would have carried it. */ would?: [number, number] }
export interface Trip {
  n: number; seed: number; loss: number; day: number; food: number; ship: number; gold: number; way: number;
  /** Who sits on which chair; −1 is an empty chair. */
  seats: number[]; /** How often each man has been angry of late, by man. */ mad: Record<number, number>;
  sugar: number; sweet: number; swapped: boolean; hand: number[]; table: number[]; hats: Hat[]; adrift: Hat[]; drifted: boolean;
  state: 'day' | 'land' | 'lost'; why: '' | 'food' | 'ship' | 'crew'; gone: number[]; days: Day[]; liked: Record<number, number>;
}
export function newTrip(n: number, seed: number, hat: Hat | null, loss = 0): Trip {
  const R = ROUTES[n], r = dice(seed * 64 + n), first = n === 0 && seed === 0, seats = first ? [HELM, HOMESICK, SLEEPY, COOK, SINGER] : shuffled(CREW.length, r).slice(0, R.crew), t: Trip = { n, seed, loss, day: 0, food: R.food + loss, ship: R.ship + loss, gold: 0, way: 0, seats, mad: {}, sugar: R.sugar + (hat === 'sugar' ? 3 : 0), sweet: -1, swapped: false, hand: [], table: [], hats: hat ? [hat] : [], adrift: [], drifted: false, state: 'day', why: '', gone: [], days: [], liked: {} };
  deal(t); return t;
}
/** The proposals of the morning. The first day of the very first voyage is always the same. */
function deal(t: Trip): void {
  const n = ROUTES[t.n].cards + t.loss + (t.hats.includes('chart') ? 1 : 0); t.hand = t.n === 0 && t.seed === 0 && t.day < 2 ? [[NIGHT, 13, REPAIR, 6], [NIGHT, FEAST, 13, HOLIDAY]][t.day] : shuffled(PLANS.length, dice(t.seed * 4096 + t.n * 64 + t.day + 7)).slice(0, Math.min(7, n)); t.table = []; t.sweet = -1; t.swapped = false;
}
export const aboard = (t: Trip): number => t.seats.filter((c) => c >= 0).length;
export const need = (t: Trip): number => Math.floor(aboard(t) / 2) + 1;
export const patience = (t: Trip): number => (t.hats.includes('felt') ? 5 : 3);
export const sum = (cards: number[]): Plan => { const o = p(0, 0, 0, 0, 0, 0, 0, 0, 0); for (const c of cards) { const a = PLANS[c]; o.food += a.food; o.gold += a.gold; o.ship += a.ship; o.way += a.way; for (let i = 0; i < 5; i++) o.five[i] += a.five[i]; } return o; };
export const canPay = (t: Trip, cards: number[]): boolean => t.gold + sum(cards).gold >= 0;
/** What a man thinks of a plan by himself. */
export const heart = (t: Trip, c: number, five: Five, sweet: boolean): number => { let v = 0; for (let i = 0; i < 5; i++) v += CREW[c][i] * five[i]; if (!t.hats.includes('felt') && (t.mad[c] ?? 0) >= 2) v -= 1; return v + (sweet ? 3 : 0); };
export interface Mood { v: number; up: boolean; /** What keeps the hand down. */ why: Thing | 'mad' | 'side' | '' }
/** Every chair in the face of a plan. Nought means: no idea, look left and right. */
export function moods(t: Trip, cards: number[], seats: number[] = t.seats, sweet: number = t.sweet): Mood[] {
  const five = sum(cards).five, v = seats.map((c) => (c < 0 ? 0 : heart(t, c, five, c === sweet)));
  return seats.map((c, i) => { if (c < 0) return { v: 0, up: false, why: '' }; let up = v[i] > 0; if (v[i] === 0) { let s = 0; for (const j of [i - 1, i + 1]) if (j >= 0 && j < seats.length && seats[j] >= 0) s += Math.sign(v[j]); up = s > 0; } let why: Mood['why'] = ''; if (!up) { let low = 0; why = v[i] === 0 ? 'side' : 'mad'; if (v[i] < 0) for (let k = 0; k < 5; k++) { const x = CREW[c][k] * five[k]; if (x < low) { low = x; why = THINGS[k]; } } } return { v: v[i], up, why }; });
}
export const swap = (t: Trip, a: number, b: number): boolean => { if (t.swapped || !ROUTES[t.n].seats || a === b) return false; [t.seats[a], t.seats[b]] = [t.seats[b], t.seats[a]]; t.swapped = true; return true; };
export const sweeten = (t: Trip, c: number): boolean => { if (t.sugar <= 0 || t.sweet >= 0) return false; t.sugar--; t.sweet = c; return true; };
export interface Night { hands: boolean[]; passed: boolean; left: number[]; leak: boolean; gift: Hat[]; angry: number[]; drift: boolean }
/** The hammer falls: hands, the day, the evening. No cards on the table: a day goes by. */
export function call(t: Trip): Night {
  const cards = t.table, m = moods(t, cards), up = m.filter((x) => x.up).length, passed = cards.length > 0 && up >= need(t) && canPay(t, cards), out: Night = { hands: m.map((x) => x.up && cards.length > 0), passed, left: [], leak: false, gift: [], angry: [], drift: false }, R = ROUTES[t.n];
  if (cards.length) { const d: Day = { cards: [...cards], up, need: need(t), passed, no: t.seats.filter((c, i) => c >= 0 && !m[i].up) }; if (!passed && R.seats) d.would = better(t, cards); t.days.push(d); }
  if (passed) { const s = sum(cards); t.food += s.food; t.gold += s.gold; t.ship = Math.min(R.ship + 6 + t.loss, t.ship + s.ship); t.way = Math.max(0, t.way + s.way); t.seats.forEach((c, i) => { if (c < 0) return; if (m[i].up) { t.mad[c] = Math.max(0, (t.mad[c] ?? 0) - 1); if (m[i].v >= (t.liked[c] === undefined ? 1 : 3)) t.liked[c] = cards[0]; } else { t.mad[c] = (t.mad[c] ?? 0) + 1; out.angry.push(c); if (t.mad[c] >= patience(t)) { out.left.push(c); t.gone.push(c); t.seats[i] = -1; } } }); }
  t.day++; if (aboard(t) < 3) { t.state = 'lost'; t.why = 'crew'; return out; } if (t.ship <= 0) { t.state = 'lost'; t.why = 'ship'; return out; } if (t.way >= R.way && t.gold >= R.gold && t.food >= 0) { t.state = 'land'; return out; }
  t.food--; if (R.leak && t.day % R.leak === 0) { t.ship--; out.leak = true; } if (t.hats.includes('fish') && t.day % 3 === 0) { t.food++; out.gift.push('fish'); } if (t.hats.includes('saw') && t.day % 4 === 0) { t.ship++; out.gift.push('saw'); } if (t.hats.includes('wine') && t.day % 2 === 0) { for (const c of t.seats) if (c >= 0 && t.mad[c]) t.mad[c]--; out.gift.push('wine'); }
  if (t.food < 0) { t.state = 'lost'; t.why = 'food'; return out; } if (t.ship <= 0) { t.state = 'lost'; t.why = 'ship'; return out; }
  if (t.n >= 2 && !t.drifted && t.way >= R.way / 2) { t.drifted = true; const r = dice(t.seed * 512 + 99), l = shuffled(6, r).map((i) => HATS[i]).filter((h) => !t.hats.includes(h)); t.adrift = l.slice(0, 3); out.drift = true; }
  deal(t); return out;
}
export const wear = (t: Trip, h: Hat): void => { if (!t.adrift.includes(h)) return; t.adrift = []; t.hats.push(h); if (h === 'sugar') t.sugar += 3; if (h === 'chart' && t.hand.length < 7) { const r = dice(t.seed + t.day * 31); let c = Math.floor(r() * 20); while (t.hand.includes(c)) c = (c + 1) % 20; t.hand.push(c); } };
/** Two chairs whose exchange would have carried the plan. */
export function better(t: Trip, cards: number[]): [number, number] | undefined { const n = t.seats.length; for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) { const s = [...t.seats]; [s[a], s[b]] = [s[b], s[a]]; if (moods(t, cards, s).filter((m) => m.up).length >= need(t)) return [a, b]; } return undefined; }
/** What is left for the purse; a lost voyage brings half of its gold home. */
export const purse = (t: Trip): number => (t.state === 'land' ? Math.min(6, t.gold - ROUTES[t.n].gold) + ROUTES[t.n].share : Math.floor(t.gold / 2));

// ───────── Made-up captains ─────────
export interface Mind { /** How many exchanges of chairs are thought through: 0 none, 99 all. */ seats: number; /** Takes a question mark for a yes. */ blind: boolean; /** Thinks of tempers. */ tempers: number; sugar: boolean; slip: number }
export const MINDS: Record<string, Mind> = { good: { seats: 99, blind: false, tempers: 1, sugar: true, slip: 0 }, usual: { seats: 4, blind: false, tempers: 0.35, sugar: true, slip: 0.05 }, weak: { seats: 0, blind: true, tempers: 0, sugar: false, slip: 0.12 } };
/** How good it is to have this much: hull, food and gold count more the scarcer they are. */
function worth(t: Trip, food: number, ship: number, gold: number, way: number): number { const R = ROUTES[t.n], wayLeft = Math.max(0, R.way - way), goldLeft = Math.max(0, R.gold - gold), days = wayLeft / 2.2 + goldLeft / 3.4, short = days - food, low = (x: number): number => (x <= 0 ? -60 : -14 / (x * x)); return -wayLeft * 1.15 - goldLeft * 0.95 + low(food) + low(ship - (R.leak ? Math.min(2, days / R.leak) * 0.5 : 0)) - Math.max(0, short) * 1.3 + Math.min(food, 12) * 0.12 + Math.min(ship, 9) * 0.1 + (wayLeft === 0 && goldLeft === 0 ? 12 : 0); }
export function captain(t: Trip, k: Mind, r: () => number): void {
  const n = t.seats.length, ways: [number, number][] = [[-1, -1]], h = t.hand, plans: number[][] = []; for (let i = 0; i < h.length; i++) { plans.push([h[i]]); for (let j = i + 1; j < h.length; j++) plans.push([h[i], h[j]]); }
  if (ROUTES[t.n].seats && k.seats) { const all: [number, number][] = []; for (let a = 0; a < n; a++) for (let b = a + 1; b < n; b++) all.push([a, b]); if (k.seats >= 99) ways.push(...all); else for (let i = 0; i < k.seats; i++) ways.push(all[Math.floor(r() * all.length)]); }
  let best = worth(t, t.food - 1, t.ship, t.gold, t.way) - 0.4, pick: { c: number[]; w: [number, number]; s: number } | null = null; const must = need(t);
  for (const c of plans) { if (!canPay(t, c)) continue; const s = sum(c), base = worth(t, t.food + s.food - 1, t.ship + s.ship, t.gold + s.gold, t.way + s.way); if (base < best - 0.01 && k.tempers < 0.5) continue; for (const w of ways) { const seats = [...t.seats]; if (w[0] >= 0) [seats[w[0]], seats[w[1]]] = [seats[w[1]], seats[w[0]]]; const sweets = k.sugar && t.sugar > 0 ? [-1, ...seats.filter((x) => x >= 0)] : [-1]; for (const sw of sweets) { const m = moods(t, c, seats, sw), up = m.filter((x, i) => seats[i] >= 0 && (k.blind && x.v === 0 ? true : x.up)).length; if (up < must) continue; let v = base - (sw >= 0 ? 0.8 : 0) - (w[0] >= 0 ? 0.01 : 0); if (k.tempers) m.forEach((x, i) => { const who = seats[i]; if (who < 0) return; const a = t.mad[who] ?? 0; if (!x.up) v -= k.tempers * (a + 1 >= patience(t) ? 2.6 : 0.35 * (a + 1)); else if (a) v += k.tempers * 0.35; }); if (v > best) { best = v; pick = { c, w, s: sw }; } } } }
  if (!pick) return; if (r() < k.slip) pick = { ...pick, c: plans[Math.floor(r() * plans.length)] }; if (!canPay(t, pick.c)) return; if (pick.w[0] >= 0) swap(t, ...pick.w); if (pick.s >= 0) sweeten(t, pick.s); t.table = [...pick.c];
}
export function sail(n: number, seed: number, hat: Hat | null, loss: number, k: Mind, second: Hat[] = ['saw', 'fish', 'chart', 'sugar', 'wine', 'felt']): Trip { const t = newTrip(n, seed, hat, loss), r = dice(seed + 5); while (t.state === 'day' && t.day < 60) { if (t.adrift.length) wear(t, second.find((h) => t.adrift.includes(h)) ?? t.adrift[0]); captain(t, k, r); call(t); } return t; }

// ───────── The code for a friend: six little pictures, the first is the route ─────────
export const toCode = (n: number, seed: number): number[] => [n, ...[4, 3, 2, 1, 0].map((i) => (seed >> (i * 3)) & 7)];
export const fromCode = (l: number[]): { n: number; seed: number } => ({ n: l[0], seed: l.slice(1).reduce((a, b) => a * 8 + b, 0) });

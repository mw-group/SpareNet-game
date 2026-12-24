// The game without a screen: chores nobody wants, a jar that fills, people who hold on, and who lets go first.

export const CHORES = ['fish', 'plant', 'parcel', 'bed', 'trash', 'shoes', 'mop', 'window', 'drain', 'curtain', 'pan', 'cat'] as const;
export type Chore = (typeof CHORES)[number];
/** How much people dread it on average, and how many chores one misses while doing it. */
export const DREAD: Record<Chore, [number, number]> = { fish: [4, 0], plant: [5, 0], parcel: [6, 0], bed: [6, 1], trash: [7, 1], shoes: [8, 1], mop: [8, 2], window: [9, 2], drain: [10, 2], curtain: [11, 2], pan: [11, 3], cat: [12, 3] };

export type Bot = 'tim' | 'bro' | 'zhou' | 'min' | 'yue' | 'qiao' | 'sis' | 'stone' | 'lord';
/** How well somebody waits, and how badly they misjudge. */
export const SKILL: Record<Bot | 'good' | 'plain' | 'raw', [number, number]> = { tim: [0.2, 2.4], bro: [0.2, 2.4], zhou: [0.5, 1.6], min: [0.5, 1.6], yue: [0.5, 1.6], qiao: [0.7, 1], sis: [0.7, 1], stone: [1.4, 1], lord: [0.9, 0.5], good: [0.85, 0.6], plain: [0.5, 1.6], raw: [0.15, 2.6] };

export interface House { folk: Bot[]; list: Chore[]; goal: number; spoon: number }
const f = 'fish', p = 'plant', q = 'parcel', b = 'bed', t = 'trash', s = 'shoes', m = 'mop', w = 'window', d = 'drain', c = 'curtain', o = 'pan', k = 'cat';
export const HOUSES: House[] = [
  { folk: ['tim'], list: [p, p, p, p, p, p], goal: 10, spoon: 19 },
  { folk: ['tim', 'bro'], list: [p, b, f, t, p, b, p], goal: 11, spoon: 18 },
  { folk: ['tim', 'zhou'], list: [b, f, w, p, t, f, m, p], goal: 12, spoon: 21 },
  { folk: ['zhou', 'min'], list: [b, s, f, w, b, p, s, b], goal: 15, spoon: 24 },
  { folk: ['zhou', 'min', 'tim'], list: [b, f, w, t, p, d, b, s, f], goal: 15, spoon: 20 },
  { folk: ['zhou', 'min', 'yue'], list: [t, f, d, b, p, w, t, o, p, b], goal: 16, spoon: 24 },
  { folk: ['zhou', 'stone', 'min'], list: [b, w, f, t, k, p, s, b, d, p], goal: 17, spoon: 26 },
  { folk: ['qiao', 'zhou', 'min'], list: [t, w, p, m, o, b, w, p, d, t, b], goal: 18, spoon: 26 },
  { folk: ['qiao', 'sis', 'stone'], list: [t, w, p, m, o, b, w, p, d, t, k, b], goal: 20, spoon: 30 },
  { folk: ['lord', 'qiao', 'sis'], list: [s, d, q, w, k, t, d, q, c, s, k, t, p], goal: 22, spoon: 32 },
];
export interface Gear { apron: number; book: number; cart: number }
export const NO_GEAR: Gear = { apron: 0, book: 0, cart: 0 };
/** `from`: after how many houses it stands in the cupboard. */
export const SHOP: { id: keyof Gear; prices: number[]; from: number }[] = [{ id: 'apron', prices: [30, 90, 190], from: 0 }, { id: 'book', prices: [50, 120], from: 1 }, { id: 'cart', prices: [120, 240], from: 3 }];
export const nightPay = (house: number): number => 12 + 4 * house;
/** The list for a party: longer when more hands are on the table, so that everybody gets a turn. */
export const PARTY: Record<number, Chore[]> = { 2: [p, b, f, w, t, p, o, b], 3: [p, b, f, w, t, q, s, p, o, b], 4: [b, f, w, t, p, d, q, b, s, o, p, f], 5: [b, f, w, t, p, d, q, b, s, o, p, f, t], 6: [b, f, w, t, p, d, q, b, s, o, p, f, t, q] };

export const CAP = 15, TICK = 0.5, FINE = 2, START = 10;
/** Whoever of several people does not press for so many seconds sits this chore out, so that one empty chair does not stop the game. */
export const PATIENCE = 8;
export type Phase = 'card' | 'ready' | 'count' | 'after' | 'end';
export type Event = { what: 'card' } | { what: 'go' } | { what: 'candy'; n: number } | { what: 'tell'; who: number } | { what: 'gone'; who: number; price: number; gain: number; close: number; second: number } | { what: 'nobody'; folk: number[] } | { what: 'back'; folk: number[] } | { what: 'skip'; folk: number[] } | { what: 'end' };
export interface Log { chore: number; who: number; price: number; gain: number }
export interface Night {
  n: number; human: boolean[]; bot: (Bot | null)[]; list: Chore[]; cost: number[][]; long: number[][]; score: number[]; candy: number[]; away: number[]; done: number[]; j: number; phase: Phase; t: number; count: number; bid: number[]; tellAt: number[]; hand: boolean[]; log: Log[]; seed: number; events: Event[]; cardTime: number; quickest: number[];
}
export const random = (y: { seed: number }): number => { y.seed = (y.seed + 0x6d2b79f5) >>> 0; let h = Math.imul(y.seed ^ (y.seed >>> 15), y.seed | 1); h ^= h + Math.imul(h ^ (h >>> 7), h | 61); return ((h ^ (h >>> 14)) >>> 0) / 4294967296; };
const gauss = (y: { seed: number }): number => Math.sqrt(-2 * Math.log(1 - random(y))) * Math.cos(6.28318 * random(y));

/** `bot[i]` null: a person sits there. Things from the cupboard work for a person playing alone only. */
export function open(list: Chore[], bot: (Bot | null)[], gear: Gear, seed: number): Night {
  const n = bot.length, y: Night = { n, bot, human: bot.map((x) => !x), list, cost: [], long: [], score: Array<number>(n).fill(0), candy: Array<number>(n).fill(0), away: Array<number>(n).fill(0), done: Array<number>(n).fill(0), j: -1, phase: 'after', t: 9, count: 0, bid: [], tellAt: [], hand: Array<boolean>(n).fill(false), log: [], seed: seed >>> 0, events: [], cardTime: 1.6, quickest: Array<number>(n).fill(0) };
  // Everybody dreads things in their own way, and keeps to it the whole night.
  y.cost = bot.map((x) => { const own = new Map<Chore, number>(); return list.map((z) => { let v = own.get(z); if (v === undefined) { v = Math.max(1, Math.min(14, Math.round(DREAD[z][0] + gauss(y) * 3))); if (x === 'yue' && z === 'pan') v = 5; own.set(z, v); } return Math.max(0, v - (x ? 0 : gear.apron)); }); });
  y.long = bot.map((x) => list.map((z) => Math.max(0, DREAD[z][1] - (x ? 0 : gear.cart)))); return y;
}
export const at = (y: Night): number[] => Array.from({ length: y.n }, (_, i) => i).filter((i) => y.away[i] === 0);
/** How many candies somebody of this skill waits for, not yet rounded. */
export function want(y: Night, i: number, skill: [number, number]): number {
  const [wise, blur] = skill, c0 = y.cost[i][y.j], rivals = at(y).length - 1, base = c0 + y.long[i][y.j] * 1.1 * wise, mean = DREAD[y.list[y.j]][0]; let best = base + (Math.max(0, mean + 2 - 1.6 * Math.log(1 + rivals) - base) * 0.75 + (rivals === 0 ? (CAP - base) * 0.6 : 0)) * wise + 1;
  // The landlord remembers when people let go and likes to be one candy quicker.
  if (y.bot[i] === 'lord') { const folk = y.log.filter((l) => l.who >= 0 && y.human[l.who]).slice(-3); if (folk.length) { const m0 = folk.reduce((a, l) => a + l.price, 0) / folk.length - 1; if (m0 > base + 1) best = (best + Math.min(best, m0)) / 2; } }
  return Math.max(c0 - 3, Math.min(CAP + 0.5, best + gauss(y) * blur));
}
function deal(y: Night): void {
  y.j++; if (y.j >= y.list.length) { y.phase = 'end'; y.events.push({ what: 'end' }); return; }
  y.phase = 'card'; y.t = 0; y.count = 0; y.hand.fill(false); const here = at(y); y.bid = y.bot.map((x, i) => { if (!x || !here.includes(i)) return 99; const v = want(y, i, SKILL[x]); return v > CAP ? 99 : Math.max(0, Math.ceil(v)) + 0.1 + random(y) * 0.7; });
  y.tellAt = y.bot.map((x, i) => (!x || x === 'stone' || x === 'lord' || y.bid[i] > 90 ? 99 : Math.max(1, Math.floor(y.bid[i]) - 1 - Math.round(random(y) * 1.4)))); y.events.push({ what: 'card' });
}
/** One small step; `down`: who presses the own key now. */
export function step(y: Night, dt: number, down: boolean[]): void {
  y.t += dt; const here = at(y);
  if (y.phase === 'after') { if (y.t >= 1.5) deal(y); return; }
  if (y.phase === 'card') { if (y.t >= y.cardTime) { y.phase = 'ready'; y.t = 0; } return; }
  if (y.phase === 'ready') { for (const i of here) y.hand[i] = y.human[i] ? down[i] : y.t > 0.15 + i * 0.12; if (y.t > PATIENCE && here.some((i) => y.human[i] && down[i])) { const gone = here.filter((i) => y.human[i] && !down[i]); if (gone.length) { for (const i of gone) y.away[i] = 1; y.events.push({ what: 'skip', folk: gone }); } } if (y.t > 0.6 && at(y).every((i) => y.hand[i])) { y.phase = 'count'; y.t = 0; y.events.push({ what: 'go' }); } return; }
  if (y.phase !== 'count') return;
  const n = Math.min(CAP, Math.floor(y.t / TICK)); if (n > y.count) { y.count = n; y.events.push({ what: 'candy', n }); for (const i of here) if (y.tellAt[i] === n) y.events.push({ what: 'tell', who: i }); }
  // The moment of letting go, as a number of candies with a fraction, tells who was first.
  const when = here.map((i) => (y.human[i] ? (down[i] ? 99 : y.t / TICK) : y.bid[i] * TICK <= y.t ? y.bid[i] : 99)), first = Math.min(...when);
  if (first < 99) {
    // Less than 0.02 seconds apart counts as together: whoever has done less tonight goes, then the one further left.
    const close = here.filter((_, a) => (when[a] - first) * TICK < 0.02).sort((a, b1) => y.done[a] - y.done[b1] || a - b1), i = close[0], price = Math.min(CAP, Math.floor(first)), gain = price - y.cost[i][y.j]; y.count = Math.max(y.count, price); y.score[i] += gain; y.candy[i] += price; y.done[i]++; y.log.push({ chore: y.j, who: i, price, gain });
    const others = here.filter((a) => a !== i && y.bid[a] < 90).map((a) => y.bid[a]), second = others.length ? Math.max(0, (Math.min(...others) - first) * TICK) : -1; tick(y); y.away[i] = y.long[i][y.j]; y.hand.fill(false); y.phase = 'after'; y.t = 0; y.events.push({ what: 'gone', who: i, price, gain, close: close.length, second }); return;
  }
  if (y.t >= CAP * TICK + 2) { for (const i of here) y.score[i] -= FINE; y.log.push({ chore: y.j, who: -1, price: CAP, gain: 0 }); tick(y); y.hand.fill(false); y.phase = 'after'; y.t = 0; y.events.push({ what: 'nobody', folk: here }); }
}
/** Whoever was away has one chore less to go. */
function tick(y: Night): void { const back: number[] = []; for (let i = 0; i < y.n; i++) if (y.away[i] > 0) { y.away[i]--; if (!y.away[i]) back.push(i); } if (back.length) y.events.push({ what: 'back', folk: back }); }
/** Every chore let go for at least this much, with a gain, puts a proud face on the fridge. */
export const PROUD = 12;

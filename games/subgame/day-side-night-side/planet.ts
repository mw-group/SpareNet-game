// The rules of the planet, without a picture. A ring of ground, two lines that walk round it: behind the dusk line lies the night, behind
// the dawn line the day. Whoever lives in one half cannot stay in the other, but what lies on the ground passes through both.
// Plain data only, so that a world can be kept as it is; everything that moves goes through step(). check.mjs lets stand-ins live here.

/** 0 lives by day, 1 by night. */
export type Side = 0 | 1;
export type Mat = 'log' | 'stone' | 'seed' | 'water' | 'sand' | 'ice' | 'bamboo' | 'bell' | 'lens' | 'pillar' | 'roof' | 'spore' | 'plank' | 'bronze' | 'glass' | 'moon' | 'cloth' | 'dye' | 'lamp' | 'aurora' | 'dew';
/** What only comes about by lying there. */
export type Kind = Mat | 'deco' | 'hot' | 'block' | 'brick' | 'sprout' | 'bud' | 'flower' | 'cap' | 'tall' | 'cup' | 'note' | 'shell';
export type Deed = 'hold' | 'taps' | 'aim';
export interface Step { side: Side; mat?: Mat; deed?: Deed; /** The mark over the place while this is wanted. */ as: string }
export interface Work { id: string; parts: number; steps: Step[]; /** Share of the unfinished parts that come undone in a turn when nobody saw to them. */ rot: number }

const d = (mat: Mat): Step => ({ side: 0, mat, as: mat }), n = (mat: Mat): Step => ({ side: 1, mat, as: mat }), do0 = (deed: Deed, as: string): Step => ({ side: 0, deed, as }), do1 = (deed: Deed, as: string): Step => ({ side: 1, deed, as });
export const WORKS: Work[] = [
  { id: 'table', parts: 8, rot: 0, steps: [d('stone'), n('log')] },
  { id: 'field', parts: 10, rot: 0.1, steps: [d('seed'), n('dew')] },
  { id: 'arch', parts: 10, rot: 0.15, steps: [n('ice'), d('stone')] },
  { id: 'chimes', parts: 12, rot: 0.15, steps: [d('bamboo'), n('bell')] },
  { id: 'oven', parts: 12, rot: 0.2, steps: [n('lens'), do0('aim', 'focus')] },
  { id: 'well', parts: 13, rot: 0.2, steps: [do0('taps', 'dig'), n('moon')] },
  { id: 'arbour', parts: 14, rot: 0.2, steps: [d('pillar'), n('roof')] },
  { id: 'lift', parts: 15, rot: 0.25, steps: [n('spore'), do0('aim', 'saw')] },
  { id: 'ferry', parts: 11, rot: 0.25, steps: [d('plank'), do1('hold', 'drag'), do0('hold', 'launch')] },
  { id: 'bells', parts: 12, rot: 0.25, steps: [d('bronze'), n('ice'), do0('taps', 'polish')] },
  { id: 'glasses', parts: 10, rot: 0.3, steps: [d('glass'), n('moon'), d('lens'), n('sand')] },
  { id: 'fair', parts: 11, rot: 0.3, steps: [d('cloth'), n('dye'), do0('hold', 'dry'), n('lamp')] },
  { id: 'loom', parts: 11, rot: 0.3, steps: [n('aurora'), do0('taps', 'spin'), n('moon'), d('aurora')] },
  { id: 'hold', parts: 10, rot: 0.3, steps: [d('stone'), n('ice'), do0('aim', 'focus'), n('moon'), do0('taps', 'polish')] },
];
/** The last machine borrows a step from all that was made before: every part of it another. */
const LAST: Step[][] = [WORKS[13].steps, [d('bamboo'), n('bell'), do0('hold', 'launch'), n('dye'), do0('aim', 'saw')], [d('plank'), do1('hold', 'drag'), d('glass'), n('lamp'), do0('taps', 'spin')], [d('seed'), n('dew'), do0('taps', 'dig'), n('roof'), d('stone')], [d('bronze'), n('lens'), do0('aim', 'focus'), n('ice'), do0('hold', 'dry')]];
export const stepsOf = (work: number, slot: number): Step[] => (work === 13 ? LAST[slot % 5] : WORKS[work].steps);
/** Who has which thing at hand. All others must be left for him on the ground. */
export const HOME: Partial<Record<Mat, Side>> = { stone: 0, seed: 0, bamboo: 0, pillar: 0, plank: 0, bronze: 0, glass: 0, cloth: 0, sand: 0, water: 0, log: 1, dew: 1, ice: 1, bell: 1, lens: 1, moon: 1, roof: 1, spore: 1, dye: 1, lamp: 1, aurora: 1 };

export const SIZES = [{ L: 168, T: 180 }, { L: 216, T: 216 }, { L: 264, T: 252 }];
export type Tool = 'cart' | 'box' | 'clock';
/** Places that hold people up until something is built there, and carry them faster afterwards: share of the ring, the work that opens it. */
export const ZONES = [{ id: 'rift', u: 0.22, work: 2 }, { id: 'cliff', u: 0.55, work: 7 }, { id: 'lake', u: 0.74, work: 8 }, { id: 'mount', u: 0.93, work: 10 }] as const;
/** Beside the stone table nothing spoils. */
export const TABLE = 0.06;
export const PRICE: Record<Tool, number[]> = { cart: [], box: [], clock: [] };
for (let i = 0; i < 8; i++) { PRICE.cart.push(Math.round(7 * 1.36 ** i)); PRICE.box.push(Math.round(8 * 1.38 ** i)); PRICE.clock.push(Math.round(7 * 1.36 ** i)); }

export interface Slot { s: number; y: number; k: number; /** Seconds that the last step has been waiting. */ t: number; /** Whether the half that must act now has already come and gone. */ late: boolean }
export interface Thing { id: number; kind: Kind; s: number; y: number; /** Seconds in the state it is in. */ t: number; by: Side | 2; n?: number }
export interface Sign { s: number; what: string[]; by: Side; /** Read by the other one, and in which turn. */ read: number }
export interface Source { mat: Mat; s: number }
export interface Person { side: Side; s: number; y: number; face: 1 | -1; hands: Kind[]; nap: number; asleep: number; busy: number; /** What is being done with both hands, 0 to 1. */ deed: number; at: number; meet: number; vx: number; done: number; steps: number }
export interface World {
  work: number; size: number; /** How far the dusk line has come, in metres since the beginning. */ D: number; slots: Slot[]; things: Thing[]; signs: Sign[]; sources: Source[]; people: [Person, Person]; coins: number; tools: Record<Tool, number>; ids: number; still: number; slow: number;
  /** What the two of them did in this turn, by where on the ring: for the picture at its end and for the one who was here before. */ log: { side: Side; u: number; as: string }[]; lost: number; notes: number; gift: boolean; made: boolean; free: boolean; stop: boolean; mini?: { L: number; T: number };
}
export interface Hand { x: number; y: number; take: boolean; work: boolean; down: boolean }
export const idle = (): Hand => ({ x: 0, y: 0, take: false, work: false, down: false });
export type News = { k: 'take' | 'put' | 'drop' | 'step' | 'part' | 'miss' | 'melt' | 'rot' | 'turn' | 'work' | 'nap' | 'carried' | 'note' | 'change' | 'nothing' | 'tap' | 'cup' | 'read'; who?: Side; s?: number; y?: number; what?: string; i?: number };

export const mod = (a: number, b: number): number => ((a % b) + b) % b;
export const len = (w: World): number => w.mini?.L ?? SIZES[w.size].L;
export const lap = (w: World): number => w.mini?.T ?? SIZES[w.size].T;
export const pace = (w: World): number => len(w) / lap(w);
/** Metres behind the dusk line: the first half of the ring is night, the second day. */
export const behind = (w: World, s: number): number => mod(w.D - s, len(w));
export const isNight = (w: World, s: number): boolean => behind(w, s) < len(w) / 2;
/** Seconds since the last line went over this place, and until the next one comes. */
export const since = (w: World, s: number): number => (behind(w, s) % (len(w) / 2)) / pace(w);
export const until = (w: World, s: number): number => lap(w) / 2 - since(w, s);
/** Shortest way on the ring, with its sign. */
export const gap = (w: World, a: number, b: number): number => { const l = len(w), x = mod(b - a, l); return x > l / 2 ? x - l : x; };
/** How deep a place lies in the half that is not one's own; below 0 at home. */
export const abroad = (w: World, side: Side, s: number): number => { const h = len(w) / 2, b = behind(w, s), own = side === 1 ? b < h : b >= h; if (own) return -Math.min(b % h, h - (b % h)); return Math.min(b % h, h - (b % h)); };
/** Both may stand on the lines once the arbour is up. */
export const BAND = 6;
export const room = (w: World): number => 2 + Math.floor(w.tools.cart / 2);
export const speed = (w: World): number => 5.4 * (1 + 0.03 * w.tools.cart);
export const zone = (w: World, s: number): number => { if (w.mini) return 1; for (const z of ZONES) if ((z.id !== 'mount' || w.size > 1) && Math.abs(gap(w, s, z.u * len(w))) < 5) return w.work > z.work ? 1.25 : 0.55; return 1; };
export const melt = (w: World): number => (w.mini ? 16 : 34) * (1 + 0.1 * w.tools.box);
/** Chance that the one over there leaves a thing undone. */
export const slip = (w: World, marked: boolean): number => (marked ? 0.04 : w.work < 3 ? 0.16 : 0.42) * (1 - 0.07 * w.tools.clock);

const person = (side: Side, s: number): Person => ({ side, s, y: 0.5, face: 1, hands: [], nap: 0, asleep: 0, busy: 0, deed: 0, at: -1, meet: 40, vx: 0, done: 0, steps: 0 });
export function newWorld(): World { const w: World = { work: 0, size: 0, D: 0, slots: [], things: [], signs: [], sources: [], people: [person(0, 0), person(1, 0)], coins: 0, tools: { cart: 0, box: 0, clock: 0 }, ids: 1, still: 0, slow: 0, log: [], lost: 0, notes: 0, gift: false, made: false, free: false, stop: false }; w.people[0].s = 30; w.people[1].s = len(w) - 40; lay(w); return w; }
/** How many places the parts of a work are gathered at. */
export const groups = (w: World): number => 3 + w.size;
/** Lays out the places of the work that comes next, and what it needs, halfway between them. */
export function lay(w: World): void {
  const L = len(w), g = groups(w); w.slots = []; w.sources = []; w.made = false; if (w.work >= WORKS.length) { w.free = true; const all = Object.keys(HOME) as Mat[]; all.forEach((mat, i) => { w.sources.push({ mat, s: (i / all.length) * L }); }); return; }
  const k = WORKS[w.work], off = mod(w.work * 0.37, 1) / g; for (let i = 0; i < k.parts; i++) { const c = i % g, at = Math.floor(i / g), many = Math.ceil((k.parts - c) / g); w.slots.push({ s: mod(((c + 0.5) / g + off) * L + (at - (many - 1) / 2) * 3.4, L), y: at % 2 ? 0.74 : 0.3, k: 0, t: 0, late: false }); }
  const need = [...new Set(w.slots.flatMap((_, i) => stepsOf(w.work, i)).flatMap((s) => (s.mat ? [s.mat] : [])))]; for (let c = 0; c < g; c++) need.forEach((mat, i) => { w.sources.push({ mat, s: mod((c / g + off) * L + (i - (need.length - 1) / 2) * 5, L) }); });
  // Whatever still lies on a place that is needed now moves aside.
  for (const t of w.things) if (w.slots.some((q) => Math.abs(gap(w, t.s, q.s)) < 1.6)) t.y = 1;
}
export const steps = (w: World, i: number): Step[] => stepsOf(w.work, i);
export const wants = (w: World, i: number): Step | null => (w.work < WORKS.length ? steps(w, i)[w.slots[i].k] ?? null : null);
/** Whether this one may act at a place now: it is his step, and it is his time there, or both stand on the line. */
export const open = (w: World, p: Person, i: number): boolean => { const q = wants(w, i); return !!q && q.side === p.side && abroad(w, p.side, w.slots[i].s) <= reach(w); };
export const reach = (w: World): number => (w.work > 6 ? BAND : 0) + (w.work > 12 ? 60 : 0);
export const add = (w: World, kind: Kind, s: number, y: number, by: Side | 2 = 2, more = 0): Thing => { const t: Thing = { id: w.ids++, kind, s: mod(s, len(w)), y, t: 0, by }; if (more) t.n = more; w.things.push(t); return t; };

/** What lying in the light or in the dark makes of a thing. Beside the finished stone table nothing changes. */
export function become(w: World, t: Thing, dt: number, news: News[]): boolean {
  if (w.free && t.kind !== 'seed' && t.kind !== 'sprout' && t.kind !== 'bud' && t.kind !== 'water' && t.kind !== 'sand') return true; const night = isNight(w, t.s), quick = w.mini ? 0.62 : 1, to = (kind: Kind): boolean => { t.kind = kind; t.t = 0; news.push({ k: 'change', s: t.s, y: t.y, what: kind }); return true; }; t.t = Math.min(t.t + dt, since(w, t.s) + dt);
  if (night) { if (t.kind === 'water' && t.t > 18 * quick) return to('ice'); if (t.kind === 'sand' && (w.mini || w.free) && t.t > 18 * quick) return to('block'); if (t.kind === 'cap' && t.t > 20 * quick) return to('tall'); if (t.kind === 'spore' && t.t > 12 * quick) return to('cap'); if (t.kind === 'hot') return to('stone'); if (t.kind === 'sprout') t.t = 0; if (t.kind === 'ice') t.t = 0; if (t.kind === 'moon' || t.kind === 'aurora' || t.kind === 'dew') t.t = 0; }
  else { if (t.kind === 'ice' && t.t > melt(w)) { news.push({ k: 'melt', s: t.s, y: t.y }); return w.mini ? to('water') : false; } if ((t.kind === 'moon' || t.kind === 'dew' || (t.kind === 'aurora' && w.work < 13)) && t.t > melt(w) * 1.4) { news.push({ k: 'melt', s: t.s, y: t.y }); return false; } if (t.kind === 'seed' && t.t > 12 * quick) return to('sprout'); if (t.kind === 'bud' && t.t > 6 * quick) return to('flower'); if (t.kind === 'block' && t.t > 18 * quick) return to('brick'); if (t.kind === 'stone' && t.t > 14 * quick && (w.mini || w.free)) return to('hot'); if (t.kind === 'sand' && w.things.some((q) => q.kind === 'lens' && Math.abs(gap(w, q.s, t.s)) < 4) && t.t > 12 * quick) return to('glass'); if (t.kind === 'water' || t.kind === 'cap' || t.kind === 'spore') t.t = 0; if (t.kind === 'sprout' && t.t > lap(w) * 0.49) { news.push({ k: 'rot', s: t.s, y: t.y }); return false; } }
  return true;
}

/** What is within reach of the hands, nearest first: a place for what is carried, something to do, something to pick up. */
export function near(w: World, p: Person): { put: number; does: number; thing: Thing | null; source: Source | null; wet: Thing | null } {
  const R = 2.1; let put = -1, does = -1, a = R, b = R, c = R, e = 2.4, f = R; let thing: Thing | null = null, source: Source | null = null, wet: Thing | null = null;
  w.slots.forEach((q, i) => { const x = Math.abs(gap(w, p.s, q.s)) + Math.abs(q.y - p.y) * 0.8; if (x >= R || !open(w, p, i)) return; const st = wants(w, i)!; if (st.mat ? p.hands.includes(st.mat) && x < a : false) { a = x; put = i; } if (st.deed && x < b) { b = x; does = i; } });
  for (const t of w.things) { const x = Math.abs(gap(w, p.s, t.s)) + Math.abs(t.y - p.y) * 0.8; if (t.kind === 'sprout' && x < f && p.hands.includes('dew')) { f = x; wet = t; } if (x < c && t.kind !== 'shell') { c = x; thing = t; } }
  for (const q of w.sources) if (HOME[q.mat] === p.side && abroad(w, p.side, q.s) <= reach(w)) { const x = Math.abs(gap(w, p.s, q.s)); if (x < e) { e = x; source = q; } }
  return { put, does, thing, source, wet };
}
export const TAPS = 4, HOLD = 1.5;
/** Where the closing ring stands, 0 to 1; it fits between AIM[0] and AIM[1]. */
export const AIM: readonly [number, number] = [0.62, 0.92];
export const ring = (t: number): number => (t % 1.5) / 1.5;

function forward(w: World, p: Person, i: number, news: News[]): void {
  const q = w.slots[i], st = wants(w, i)!; q.k++; q.t = 0; q.late = false; p.done++; p.steps++; w.coins += 1; const u = mod(w.slots[i].s, len(w)) / len(w); w.log.push({ side: p.side, u, as: st.as }); news.push({ k: 'step', who: p.side, s: q.s, y: q.y, what: st.as, i }); if (q.k >= steps(w, i).length) news.push({ k: 'part', who: p.side, s: q.s, y: q.y, i });
  if (!w.made && w.slots.every((o, j) => o.k >= steps(w, j).length)) { w.made = true; news.push({ k: 'work', i: w.work }); }
}
/** After the feast: the next work, and twice a larger planet. Everything keeps its place in proportion. */
export function onward(w: World): boolean { w.work++; const grow = w.work === 7 || w.work === 11; if (grow) { const a = len(w); w.size++; const k = len(w) / a; w.D *= k; for (const p of w.people) p.s *= k; for (const t of w.things) t.s *= k; for (const s of w.signs) s.s *= k; } w.signs = []; lay(w); return grow; }

export function act(w: World, p: Person, h: Hand, dt: number, news: News[]): void {
  p.busy = Math.max(0, p.busy - dt); if (p.asleep > 0) { p.asleep -= dt; if (p.asleep <= 0) { home(w, p); news.push({ k: 'carried', who: p.side }); } p.vx = 0; return; }
  const out = abroad(w, p.side, p.s), far = reach(w); if (out > 0 && !w.stop) { const free = far > 0 && out <= far && p.meet > 0; if (free) p.meet -= dt; else { p.nap += dt; if (p.nap > 3) { p.nap = 0; p.asleep = 1.6; p.deed = 0; news.push({ k: 'nap', who: p.side }); return; } } } else p.nap = Math.max(0, p.nap - dt * 2);
  const l = Math.hypot(h.x, h.y), k = l > 1 ? 1 / l : 1, v = p.busy > 0 || p.deed > 0 ? 0 : speed(w) * zone(w, p.s) * (1 - Math.min(0.55, p.nap * 0.2)); p.vx = h.x * k * v; p.s = mod(p.s + p.vx * dt, len(w)); p.y = Math.max(0, Math.min(1, p.y + h.y * k * dt * 1.6)); if (Math.abs(h.x) > 0.1) p.face = h.x > 0 ? 1 : -1; if (p.busy > 0) return;
  const n = near(w, p); if (h.take) {
    if (n.put >= 0) { const st = wants(w, n.put)!; p.hands.splice(p.hands.indexOf(st.mat!), 1); p.busy = 0.35; news.push({ k: 'put', who: p.side, what: st.mat }); forward(w, p, n.put, news); }
    else if (n.wet) { p.hands.splice(p.hands.indexOf('dew'), 1); n.wet.kind = 'bud'; n.wet.t = 0; p.busy = 0.35; news.push({ k: 'change', s: n.wet.s, y: n.wet.y, what: 'bud' }); }
    else if (n.thing && (p.hands.length < room(w) || n.thing.kind === 'note')) { w.things = w.things.filter((t) => t !== n.thing); p.busy = 0.25; if (n.thing.kind === 'note') { news.push({ k: 'note', who: p.side, i: n.thing.n ?? 1 }); } else { p.hands.push(n.thing.kind); if (n.thing.kind === 'flower') w.coins += 2; news.push({ k: n.thing.kind === 'cup' ? 'cup' : 'take', who: p.side, what: n.thing.kind }); } }
    else if (n.source && p.hands.length < room(w)) { p.hands.push(n.source.mat); if (n.source.mat === 'moon' && w.work > 5 && p.hands.length < room(w)) p.hands.push('moon'); p.busy = 0.3; news.push({ k: 'take', who: p.side, what: n.source.mat }); }
    else if (p.hands.length) { const kind = p.hands.pop()!; add(w, kind, p.s + p.face * 0.9, p.y, p.side); p.busy = 0.2; news.push({ k: 'drop', who: p.side, what: kind, s: p.s }); }
    else news.push({ k: 'nothing', who: p.side });
  }
  // What is done with the hands alone: held down, struck four times, or struck at the right moment.
  if (n.does < 0) { p.deed = 0; p.at = -1; if (h.work) news.push({ k: 'nothing', who: p.side }); return; } const st = wants(w, n.does)!; if (p.at !== n.does) { p.at = n.does; p.deed = 0; }
  if (st.deed === 'hold') { if (h.down) { p.deed += dt / HOLD; if (p.deed >= 1) { p.deed = 0; p.at = -1; p.busy = 0.2; forward(w, p, n.does, news); } } else p.deed = Math.max(0, p.deed - dt * 2); }
  else if (st.deed === 'taps') { if (h.work) { p.deed += 1 / TAPS; news.push({ k: 'tap', who: p.side, what: st.as, s: p.s }); if (p.deed > 0.99) { p.deed = 0; p.at = -1; p.busy = 0.2; forward(w, p, n.does, news); } } else if (Math.abs(h.x) > 0.3) p.deed = Math.max(0, p.deed - dt * 2); }
  else if (h.work) { const u = ring(w.still); if (u >= AIM[0] && u <= AIM[1]) { p.busy = 0.25; forward(w, p, n.does, news); p.at = -1; } else { p.busy = 0.4; news.push({ k: 'miss', who: p.side, s: p.s, i: n.does }); } }
}
/** Carried back over the line by the crab, who has to go that way anyway. */
export function home(w: World, p: Person): void { const h = len(w) / 2, b = behind(w, p.s) % h; p.s = mod(b < h / 2 ? p.s + b + 3 : p.s - (h - b) - 3, len(w)); p.nap = 0; p.asleep = 0; }

/** One moment on the planet. `hands` may leave out one of the two; then a head from below leads him. */
export function step(w: World, dt: number, hands: [Hand | null, Hand | null], r: () => number): News[] {
  const news: News[] = []; w.still += dt; const L = len(w), was = w.D; if (!w.stop) { const slow = w.slow > 0 ? 0.35 : 1; w.slow = Math.max(0, w.slow - dt); w.D += pace(w) * dt * slow; }
  w.people.forEach((p, i) => { const h = hands[i]; if (h) act(w, p, h, dt, news); });
  w.things = w.things.filter((t) => t.kind === 'cup' || t.kind === 'note' || t.kind === 'deco' || (w.work > 0 && !w.mini && Math.abs(gap(w, t.s, TABLE * L)) < 3) || become(w, t, dt, news));
  w.slots.forEach((q, i) => {
    const st = wants(w, i); if (!st || q.k === 0) return; q.t += dt; const before = steps(w, i)[q.k - 1], night = isNight(w, q.s), mine = (st.side === 1) === night;
    if (before.mat === 'ice' && !night && mine && since(w, q.s) > melt(w)) { q.k--; q.t = 0; w.lost++; news.push({ k: 'melt', s: q.s, y: q.y, i }); return; }
    if (mine) q.late = true; else if (q.late) { q.late = false; if (r() < WORKS[w.work].rot * 0.88 ** w.tools.box) { q.k--; q.t = 0; w.lost++; news.push({ k: 'rot', s: q.s, y: q.y, i }); } }
  });
  for (const s of w.signs) { const o = w.people[s.by ? 0 : 1]; if (s.read < 0 && Math.abs(gap(w, o.s, s.s)) < 3) { s.read = Math.floor(w.D / L); news.push({ k: 'read', who: o.side, s: s.s }); } }
  if (Math.floor(w.D / L) > Math.floor(was / L)) { const now = Math.floor(w.D / L); w.signs = w.signs.filter((s) => s.read < 0 || s.read >= now - 1); for (const p of w.people) p.meet = 40; if (!w.mini) { if (w.work > 1) w.coins += 3; if (w.work > 9) { w.coins += 4; for (const t of w.things) if (t.kind === 'sprout' || t.kind === 'bud') t.kind = 'flower'; } } news.push({ k: 'turn', i: now }); }
  return news;
}
export const turnOf = (w: World): number => Math.floor(w.D / len(w));

// ───────── A head for the one whom nobody leads ─────────
/** `lag`: seconds of thinking after each thing done. `skip`: how much of the common work he overlooks; the statue goes by the chalk. `most`: no more than this in a turn, for the friend who was here before. */
export interface Mind { lag: number; skip: number | null; most?: number; wait: number; seed: number; job: string; gift: number; left: number; turn: number }
export const mind = (lag: number, skip: number | null, most?: number): Mind => ({ lag, skip, most, wait: 0, seed: 1, job: '', gift: 0, left: 0, turn: -1 });
const dice = (a: number, b: number, c: number): number => { let t = (a * 374761393 + b * 668265263 + c * 2147483647) | 0; t = Math.imul(t ^ (t >>> 13), 1274126177); return ((t ^ (t >>> 16)) >>> 0) / 4294967296; };
export const NOTES = 40;
const ORDER = new Set(Object.keys(HOME));
export function think(w: World, p: Person, m: Mind, dt: number): Hand {
  const h = idle(); if (p.asleep > 0) return h; const turn = turnOf(w), L = len(w), side = p.side; if (m.turn !== turn) { m.turn = turn; m.left = m.most ?? 1e9; m.gift = 0; } m.wait -= dt; const n = near(w, p), v = speed(w);
  const signs = w.signs.filter((s) => s.by !== side), here = signs.filter((s) => s.what.includes('here')), marked = (s: number): boolean => here.some((q) => Math.abs(gap(w, q.s, s)) < 14), mineAt = (s: number): boolean => abroad(w, side, s) < -1.5;
  const sees = (i: number): boolean => { const q = w.slots[i], miss = m.skip ?? slip(w, marked(q.s)); return dice(turn, i + 7 * w.work, 3 + side) >= miss; };
  // Path: never over a line. Both ends lie in the same half, so the difference of what lies behind them is the way.
  const way = (s: number): number => { const g = gap(w, p.s, s), x = behind(w, p.s) - behind(w, s); return abroad(w, side, p.s) < 0 && mineAt(s) ? x : g; }, time = (s: number): number => Math.abs(way(s)) / v, left = (s: number): number => until(w, s), go = (s: number, y: number, near2 = 0.7): boolean => { const x = way(s); if (Math.abs(x) > near2) h.x = Math.sign(x); else if (Math.abs(y - p.y) > 0.12) h.y = Math.sign(y - p.y); else return true; return false; };
  const act2 = (k: 'take' | 'work'): Hand => { if (m.wait <= 0) { h[k] = true; m.wait = m.lag; } return h; };
  const slots = m.left > 0 ? w.slots.map((_, i) => i).filter((i) => open(w, p, i) && mineAt(w.slots[i].s) && sees(i) && time(w.slots[i].s) + 1.5 < left(w.slots[i].s)) : [], rank = (i: number): number => time(w.slots[i].s) * (marked(w.slots[i].s) ? 0.5 : 1) - (left(w.slots[i].s) < 22 ? 6 : 0) - (wants(w, i)!.side === 0 && w.slots[i].k && steps(w, i)[w.slots[i].k - 1].mat === 'ice' ? 14 : 0), best = (l: number[]): number => l.reduce((a, b) => (a < 0 || rank(b) < rank(a) ? b : a), -1);
  if (p.deed > 0 && n.does >= 0) { const st = wants(w, n.does)!; if (st.deed === 'hold') h.down = true; else if (st.deed === 'taps' && m.wait <= 0) { h.work = true; m.wait = 0.24; } return h; }
  const can = best(slots.filter((i) => { const q = wants(w, i)!; return q.mat ? p.hands.includes(q.mat) : true; })), need = new Map<Mat, number>(); for (const i of slots) { const q = wants(w, i)!; if (q.mat) need.set(q.mat, (need.get(q.mat) ?? 0) + 1); } for (const k of p.hands) if (need.has(k as Mat)) need.set(k as Mat, need.get(k as Mat)! - 1);
  const goods = (mat: Mat): { s: number; y: number; t: number } | null => { let a: { s: number; y: number; t: number } | null = null; if (HOME[mat] === side) for (const q of w.sources) if (q.mat === mat && mineAt(q.s) && (!a || time(q.s) < a.t)) a = { s: q.s, y: p.y, t: time(q.s) }; for (const t of w.things) if (t.kind === mat && t.by !== side && mineAt(t.s) && (!a || time(t.s) < a.t)) a = { s: t.s, y: t.y, t: time(t.s) }; return a; };
  // Fill the hands while standing at the heap; then go and use it up.
  let want: { mat: Mat; at: { s: number; y: number; t: number } } | null = null; for (const [mat, k] of need) { if (k <= 0) continue; const at = goods(mat); if (at && (!want || at.t < want.at.t)) want = { mat, at }; }
  const full = p.hands.length >= room(w), junk = full && can < 0 && p.hands.some((k) => !(need.has(k as Mat)));
  if (want && !full && (can < 0 || want.at.t < 0.6)) { if (go(want.at.s, want.at.y, 0.9)) return act2('take'); return h; }
  if (can >= 0) { const q = w.slots[can], st = wants(w, can)!; if (!go(q.s, q.y)) return h; if (st.mat) return n.put >= 0 ? act2('take') : h; if (st.deed === 'aim') { const u = ring(w.still); if (m.wait <= 0 && u > AIM[0] + 0.04 && u < AIM[1] - 0.06) { h.work = true; m.wait = Math.max(0.4, m.lag); if (dice(w.ids, Math.floor(w.still * 7), 5) < m.lag * 0.22) h.work = false; } return h; } if (st.deed === 'hold') { h.down = m.wait <= 0; return h; } return act2('work'); }
  // Lay down what nobody needs here, but not on a place that is being built on.
  const odd = w.mini ? p.hands.findIndex((k) => !signs.some((s) => s.what.includes(k))) : -1; if (odd >= 0) p.hands.push(...p.hands.splice(odd, 1));
  if (junk || odd >= 0 || (p.hands.length && !need.size && !signs.length)) { if (n.put < 0 && !n.thing && !n.source && !n.wet) return act2('take'); h.x = 1; return h; }
  // Things asked for with the chalk are laid beside it; young plants near a sign for dew get their dew.
  for (const s of signs) { const k = s.what.find((q) => ORDER.has(q)) as Mat | undefined; if (!k || HOME[k] !== side) continue; const num = +(s.what.find((q) => /^[1-9]$/.test(q)) ?? (w.mini ? 1 : 3)), dry = k === 'dew' ? w.things.filter((t) => t.kind === 'sprout' && Math.abs(gap(w, t.s, s.s)) < (w.mini ? 24 : 8) && mineAt(t.s)) : []; if (!mineAt(s.s) || left(s.s) < time(s.s) + 2) continue; const lies = w.things.filter((t) => t.kind === k && Math.abs(gap(w, t.s, s.s)) < 5).length, has = p.hands.filter((q) => q === k).length; if (dry.length ? false : k === 'dew' && w.mini && w.things.some((t) => t.kind === 'seed' || t.kind === 'sprout' || t.kind === 'bud' || t.kind === 'flower') ? true : lies >= num) continue; const goal = dry.length || num - lies; if (has < Math.min(goal, room(w)) && !(has && has >= goal)) { const at = goods(k); if (at && !full) { if (go(at.s, at.y, 0.9)) return act2('take'); return h; } } if (has) { const t = dry[0]; p.hands.push(...p.hands.splice(p.hands.lastIndexOf(k), 1)); const to = t ? t.s : mod(s.s + 1.8 + lies * 1.5, L); if (!go(to, t ? t.y : 0.86, 0.5)) return h; if (t && !n.wet) { m.wait = 0.2; return h; } if (!t && (n.put >= 0 || (n.thing && !full))) { p.y = 0.86; if (n.thing) { h.x = 1; return h; } } return act2('take'); } }
  // Nothing to do: be where new land comes out of the other half.
  const b = L / 2 - (behind(w, p.s) % (L / 2)); if (b > 16) h.x = -0; const from = behind(w, p.s) % (L / 2); if (from > 14) h.x = 0.7; else if (from < 8) h.x = -0.4; return h;
}
/** What the statue leaves behind, unasked, once in a turn: an old letter, a closed flower, a cup. */
export function gift(w: World, m: Mind): Thing | null { const p = w.people[1]; if (m.gift >= (w.work > 2 ? 2 : 1) || w.mini || since(w, p.s) < 10 || (w.D % len(w)) / len(w) < m.gift * 0.5) return null; m.gift++; const t = turnOf(w); if (w.notes < NOTES && (m.gift > 1 || t % 5 !== 3)) { w.notes++; return add(w, 'note', p.s + 1.2, 0.95, 2, w.notes); } return add(w, t % 10 === 3 ? 'bud' : 'cup', p.s + 1.2, 0.95, 2); }
/** Asks with chalk for what only the other one has: as many as the open places still want. */
export function beg(w: World, p: Person): Sign | null {
  if (w.work >= WORKS.length || abroad(w, p.side, p.s) > -4) return null; const need = new Map<Mat, number>(); w.slots.forEach((q, i) => { const st = steps(w, i).slice(q.k, q.k + 2).find((o) => o.side === p.side && o.mat && HOME[o.mat] !== p.side); if (st) need.set(st.mat!, (need.get(st.mat!) ?? 0) + 1); });
  for (const [mat, k] of need) { const lies = w.things.filter((t) => t.kind === mat).length + p.hands.filter((q) => q === mat).length; if (k <= lies || w.signs.some((q) => q.by === p.side && q.what.includes(mat) && (q.read < 0 || turnOf(w) - q.read < 1))) continue; const sign: Sign = { s: p.s, what: [mat, String(Math.min(9, k - lies))], by: p.side, read: -1 }; w.signs.push(sign); return sign; }
  return null;
}

// ───────── Within one turn: twenty small riddles on a planet of seventy-two steps ─────────
/** What lies there [kind, metres after the dusk line], what the one over there has, what is wanted; `s`: seconds that are enough. */
export interface Riddle { give: [Kind, number][]; his: Mat[]; goal: Partial<Record<Kind, number>>; s: number }
export const RIDDLES: Riddle[] = [
  { give: [['water', 14]], his: [], goal: { ice: 1 }, s: 100 }, { give: [['sand', 20]], his: [], goal: { block: 1 }, s: 100 }, { give: [['stone', 16]], his: [], goal: { hot: 1 }, s: 60 }, { give: [['seed', 12]], his: ['dew'], goal: { flower: 1 }, s: 120 }, { give: [['sand', 24]], his: [], goal: { brick: 1 }, s: 120 },
  { give: [['sand', 12], ['lens', 28]], his: [], goal: { glass: 1 }, s: 60 }, { give: [['water', 10], ['water', 30]], his: [], goal: { ice: 2 }, s: 120 }, { give: [['spore', 15]], his: [], goal: { tall: 1 }, s: 100 }, { give: [['sand', 18]], his: ['lens'], goal: { glass: 1 }, s: 130 }, { give: [['seed', 8], ['seed', 30]], his: ['dew'], goal: { flower: 2 }, s: 130 },
  { give: [['stone', 12], ['water', 24]], his: [], goal: { hot: 1, ice: 1 }, s: 120 }, { give: [['sand', 14], ['sand', 26]], his: [], goal: { brick: 1, block: 1 }, s: 140 }, { give: [['water', 9], ['seed', 28]], his: ['dew'], goal: { ice: 1, flower: 1 }, s: 130 }, { give: [], his: ['spore', 'dew'], goal: { tall: 1, dew: 1 }, s: 190 }, { give: [['sand', 10], ['sand', 30]], his: ['lens'], goal: { glass: 1, brick: 1 }, s: 140 },
  { give: [['water', 8], ['water', 18], ['water', 30]], his: [], goal: { ice: 3 }, s: 130 }, { give: [['seed', 10], ['spore', 26]], his: ['dew'], goal: { flower: 1, tall: 1 }, s: 140 }, { give: [['sand', 8], ['lens', 30], ['water', 20]], his: [], goal: { glass: 1, ice: 1 }, s: 130 }, { give: [['seed', 6], ['seed', 18], ['seed', 31]], his: ['dew'], goal: { flower: 3 }, s: 150 }, { give: [['sand', 9], ['water', 30], ['seed', 20]], his: ['dew', 'lens'], goal: { glass: 1, ice: 1, flower: 1 }, s: 190 },
];
export function riddle(n: number): World { const q = RIDDLES[n], w = newWorld(); w.mini = { L: 72, T: 72 }; w.work = 99; w.slots = []; w.sources = q.his.flatMap((mat, i) => [0, 1, 2].map((k) => ({ mat, s: 14 + i * 8 + k * 24 }))); w.D = 0; w.tools.cart = 2; w.people = [person(0, 18), person(1, 50)]; w.things = []; for (const [k, s] of q.give) add(w, k, s, 0.5); return w; }
/** What still fails, and nothing when all that was asked for is there. */
export function lacks(w: World, n: number): Partial<Record<Kind, number>> { const have = new Map<Kind, number>(), out: Partial<Record<Kind, number>> = {}; for (const k of [...w.people[0].hands, ...w.things.filter((t) => !isNight(w, t.s)).map((t) => t.kind)]) have.set(k, (have.get(k) ?? 0) + 1); for (const [k, m] of Object.entries(RIDDLES[n].goal) as [Kind, number][]) if ((have.get(k) ?? 0) < m) out[k] = m - (have.get(k) ?? 0); return out; }

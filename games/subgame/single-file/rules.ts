// Single File, the rules without any drawing. check.mjs plays every stage with them.
//
// The queue is an array, its front first. A turn: the player may swap two neighbours, then the front acts and goes to the back.
// Places are counted from the one who acts: 1 is right behind him, 2 the next; -1 is the last of the queue, -2 the last but one.

export type AllyId = 'carrier' | 'lamp' | 'herb' | 'archer' | 'umbrella' | 'drum' | 'monkey' | 'wall';
export type FoeId = 'stone' | 'tit' | 'vine' | 'mist' | 'mud' | 'fish' | 'shade' | 'snow' | 'snake' | 'echo' | 'gate' | 'pine' | 'badger' | 'lord';
export type Id = AllyId | FoeId;
export interface Act {
  /** Place and what it does to the strength of whoever stands there. */
  hits: [place: number, hp: number][];
  /** Sent to the back, one after the other; places are counted anew after each. */
  send?: number[];
  /** Act twice when they come to the front. */
  twice?: number[];
  self?: number;
}
export const ALLIES: Record<AllyId, { hp: number; from: number; acts: [Act, Act, Act] }> = {
  carrier: { hp: 8, from: 1, acts: [{ hits: [[1, -3]] }, { hits: [[1, -5]] }, { hits: [[1, -3], [2, -2]] }] },
  lamp: { hp: 6, from: 1, acts: [{ hits: [[2, -2], [3, -2]] }, { hits: [[2, -5]] }, { hits: [[2, -2], [3, -2], [4, -2]] }] },
  herb: { hp: 6, from: 2, acts: [{ hits: [[1, 3]] }, { hits: [[2, 5]] }, { hits: [[1, 3], [2, 3]] }] },
  archer: { hp: 5, from: 4, acts: [{ hits: [[-1, -3]] }, { hits: [[-2, -4]] }, { hits: [[-1, -3], [-2, -3]] }] },
  umbrella: { hp: 7, from: 7, acts: [{ hits: [[1, -1]], send: [1] }, { hits: [[2, -2]], send: [2] }, { hits: [[1, -1]], send: [1, 2] }] },
  drum: { hp: 6, from: 9, acts: [{ hits: [], twice: [1] }, { hits: [], twice: [1, 2] }, { hits: [[1, 2]], twice: [1] }] },
  monkey: { hp: 5, from: 11, acts: [{ hits: [[3, -3]] }, { hits: [[3, -2], [4, -2]] }, { hits: [[3, -3], [1, -2]] }] },
  wall: { hp: 12, from: 13, acts: [{ hits: [[1, -1]] }, { hits: [[1, -2]] }, { hits: [[1, -1]], self: 2 }] },
};
export const FOES: Record<FoeId, { hp: number; act: Act; big?: boolean; cost: number }> = {
  stone: { hp: 5, act: { hits: [[1, -2]] }, cost: 3 }, tit: { hp: 3, act: { hits: [[-1, -2]] }, cost: 2 }, vine: { hp: 6, act: { hits: [[2, -2]] }, cost: 3 }, mist: { hp: 4, act: { hits: [[1, -1], [2, -1], [3, -1]] }, cost: 3 },
  mud: { hp: 9, act: { hits: [[1, -4]] }, cost: 5 }, fish: { hp: 5, act: { hits: [[1, 2], [2, 2]] }, cost: 3 }, shade: { hp: 5, act: { hits: [[1, -2]], send: [1] }, cost: 4 }, snow: { hp: 7, act: { hits: [[2, -3], [3, -3]] }, cost: 7 },
  snake: { hp: 8, act: { hits: [[1, -2], [-1, -2]] }, cost: 6 }, echo: { hp: 6, act: { hits: [[1, -2]], twice: [1] }, cost: 5 }, gate: { hp: 10, act: { hits: [[1, -2], [2, -2], [3, -2], [4, -2]] }, cost: 0 },
  pine: { hp: 12, act: { hits: [[1, -3], [2, -2]] }, big: true, cost: 0 }, badger: { hp: 15, act: { hits: [[3, -4], [-1, -3]] }, big: true, cost: 0 }, lord: { hp: 18, act: { hits: [[1, -3], [2, -3], [3, -3], [4, -3]] }, big: true, cost: 0 },
};
export const isAlly = (id: string): id is AllyId => id in ALLIES;
export const ALL = Object.keys(ALLIES) as AllyId[];

/** Fifteen stages: the queue from its front; allies stand on free places, that is who fills them at first. */
export const STAGES: { queue: Id[]; gold: number }[] = [
  { queue: ['carrier', 'stone', 'lamp', 'stone'], gold: 5 },
  { queue: ['lamp', 'tit', 'carrier', 'stone', 'herb', 'tit'], gold: 8 },
  { queue: ['stone', 'carrier', 'herb', 'vine', 'lamp', 'tit'], gold: 11 },
  { queue: ['vine', 'carrier', 'archer', 'mist', 'herb', 'lamp', 'stone'], gold: 9 },
  { queue: ['archer', 'pine', 'carrier', 'lamp', 'tit', 'herb', 'tit'], gold: 13 },
  { queue: ['mud', 'carrier', 'lamp', 'mist', 'herb', 'archer', 'stone'], gold: 9 },
  { queue: ['carrier', 'fish', 'umbrella', 'mud', 'lamp', 'stone', 'archer'], gold: 10 },
  { queue: ['lamp', 'shade', 'umbrella', 'snow', 'herb', 'shade', 'carrier'], gold: 11 },
  { queue: ['lamp', 'snake', 'carrier', 'fish', 'drum', 'mud', 'archer', 'tit'], gold: 9 },
  { queue: ['carrier', 'badger', 'archer', 'shade', 'drum', 'tit', 'lamp', 'mist'], gold: 11 },
  { queue: ['snow', 'carrier', 'snake', 'herb', 'monkey', 'echo', 'lamp', 'stone'], gold: 10 },
  { queue: ['monkey', 'mud', 'carrier', 'echo', 'snow', 'lamp', 'drum', 'shade'], gold: 9 },
  { queue: ['lamp', 'snake', 'monkey', 'mud', 'archer', 'echo', 'wall', 'fish'], gold: 12 },
  { queue: ['carrier', 'gate', 'lamp', 'mud', 'drum', 'snake', 'monkey', 'shade', 'wall'], gold: 12 },
  { queue: ['carrier', 'lord', 'lamp', 'snow', 'drum', 'echo', 'monkey', 'fish', 'archer'], gold: 11 },
];

// ───────── the queue ─────────

export interface One { key: number; id: Id; act: number; hp: number; max: number; again: number }
export interface Queue { q: One[]; tired: number[]; turn: number }
/** What happened in one act: who, whom it touched, who left, who was sent back, who will act twice. */
export interface Done { by: number; hits: { key: number; hp: number }[]; gone: number[]; sent: number[]; twice: number[] }
/** After this many turns nobody has won. */
export const LONGEST = 60;

export const one = (id: Id, key: number, act = 0): One => { const hp = isAlly(id) ? ALLIES[id].hp : FOES[id].hp; return { key: key, id: id, act: act, hp: hp, max: hp, again: 0 }; };
export const actOf = (o: One): Act => isAlly(o.id) ? ALLIES[o.id].acts[o.act] : FOES[o.id].act;
export const line = (ids: (Id | null)[], acts: Partial<Record<AllyId, number>>): Queue => ({ q: ids.flatMap((id, i) => id ? [one(id, i, isAlly(id) ? acts[id] ?? 0 : 0)] : []), tired: [], turn: 0 });
export const copy = (s: Queue): Queue => ({ q: s.q.map((o) => ({ ...o })), tired: [...s.tired], turn: s.turn });
export const maySwap = (s: Queue, i: number): boolean => i >= 0 && i + 1 < s.q.length && !s.tired.includes(s.q[i].key) && !s.tired.includes(s.q[i + 1].key);
/** Whom a place means for the one at `from`: nobody if the queue is too short, never himself. */
export function whom(q: One[], place: number, from = 0): One | undefined { const i = place > 0 ? from + place : q.length + place; return i === from ? undefined : q[i]; }
export const over = (s: Queue): 'won' | 'lost' | null => !s.q.some((o) => !isAlly(o.id)) ? 'won' : !s.q.some((o) => isAlly(o.id)) || s.turn >= LONGEST ? 'lost' : null;

/** The front acts once; nobody moves yet but those who leave or are sent back. */
function act(s: Queue): Done {
  const me = s.q[0], a = actOf(me), done: Done = { by: me.key, hits: [], gone: [], sent: [], twice: [] }, met = new Map<One, number>();
  // All are chosen first, then all are touched. Nobody is touched twice by one act.
  for (const [place, hp] of a.hits) { const o = whom(s.q, place); if (o && !met.has(o)) met.set(o, hp); }
  const twice = (a.twice ?? []).map((p) => whom(s.q, p)), first = a.send ? whom(s.q, a.send[0]) : undefined;
  for (const [o, hp] of met) { const was = o.hp; o.hp = Math.max(0, Math.min(o.max, o.hp + hp)); done.hits.push({ key: o.key, hp: o.hp - was || (hp > 0 ? 0 : hp) }); }
  if (a.self) { const was = me.hp; me.hp = Math.min(me.max, me.hp + a.self); done.hits.push({ key: me.key, hp: me.hp - was }); }
  for (const o of twice) if (o && o.hp > 0) { o.again = 1; done.twice.push(o.key); }
  for (const o of s.q) if (o.hp <= 0) done.gone.push(o.key);
  s.q = s.q.filter((o) => o.hp > 0);
  (a.send ?? []).forEach((place, i) => { const o = i ? whom(s.q, place) : first; if (o && o.hp > 0 && s.q.length > 2) { s.q = [...s.q.filter((v) => v !== o), o]; done.sent.push(o.key); } });
  return done;
}
/** One whole turn: swap (or -1), the front acts once or twice, and walks to the back. Changes `s`. */
export function turn(s: Queue, swap: number): Done[] {
  const out: Done[] = [];
  if (swap >= 0) { const [a, b] = [s.q[swap], s.q[swap + 1]]; s.q[swap] = b; s.q[swap + 1] = a; s.tired = [a.key, b.key]; } else s.tired = [];
  const me = s.q[0], times = 1 + me.again;
  me.again = 0;
  for (let i = 0; i < times && !over(s); i++) out.push(act(s));
  s.q = [...s.q.filter((o) => o !== me), me]; s.turn++;
  return out;
}
/** Everything the front would do to everybody, with this swap or without. */
export function ahead(s: Queue, swap: number): { by: number; times: number; hits: Map<number, number>; gone: Set<number>; sent: Set<number>; twice: Set<number> } {
  const c = copy(s), done = turn(c, swap), hits = new Map<number, number>();
  for (const d of done) for (const h of d.hits) hits.set(h.key, (hits.get(h.key) ?? 0) + h.hp);
  return { by: done[0]?.by ?? -1, times: done.length, hits: hits, gone: new Set(done.flatMap((d) => d.gone)), sent: new Set(done.flatMap((d) => d.sent)), twice: new Set(done.flatMap((d) => d.twice)) };
}

// ───────── the road over the clouds ─────────

const PACK: FoeId[] = ['tit', 'stone', 'vine', 'mist', 'fish', 'shade', 'mud', 'echo', 'snake', 'snow'];
/** The monsters of wave `w` (from 1): the same for everybody, `trip` only changes the order in which they come. */
export function wave(w: number, trip: number): FoeId[] {
  let left = 5 + 1.6 * w, seed = w * 97 + trip * 31 + 7;
  const out: FoeId[] = [], roll = (n: number): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return Math.floor(seed / 65536) % n; };
  while (out.length < 5) { const can = PACK.filter((f) => FOES[f].cost <= left && (left - FOES[f].cost < 1 || out.length < 4 || FOES[f].cost >= Math.min(7, left - 1))); if (!can.length) break; const f = can[roll(can.length)]; out.push(f); left -= FOES[f].cost; }
  return out;
}
/** Puts a wave into the queue, one monster behind every ally. */
export function mix(s: Queue, w: number, trip: number, nextKey: number): Queue {
  const foes = wave(w, trip).map((id, i) => { const o = one(id, nextKey + i); o.hp = o.max = o.max + Math.floor((w - 1) / 2); return o; }), q: One[] = [], ours = s.q.filter((o) => isAlly(o.id));
  for (let i = 0; i < Math.max(ours.length, foes.length); i++) { if (ours[i]) q.push(ours[i]); if (foes[i]) q.push(foes[i]); }
  return { q: q, tired: [], turn: 0 };
}
export const REST = 2;

// ───────── what is kept ─────────

/** Flags of a stage, as bits: passed; nobody sat down; passed with two others than at first; a golden pole; passed with one fewer. */
export const PASS = 1, WHOLE = 2, OTHERS = 4, GOLD = 8, FEWER = 16;
export const PRICE = [0, 20, 30], SECOND_FROM = 7, AGAIN = 4, FLAG_PAY = 2;
export const pay = (n: number): number => 12 + 2 * n;
export interface Kept {
  flags: number[]; coins: number; learned: Partial<Record<AllyId, number>>; uses: Partial<Record<AllyId, number>>;
  /** Who stood where the last time a stage was won, per stage. */
  teams: Record<string, (AllyId | null)[]>; told: string[]; far: number; farTeam: AllyId[]; trips: number; ends: string[]; cloud: AllyId[];
}
export const fresh = (): Kept => ({ flags: Array(15).fill(0), coins: 0, learned: {}, uses: {}, teams: {}, told: [], far: 0, farTeam: [], trips: 0, ends: [], cloud: [] });
export const passed = (k: Kept): number => { let n = 0; while (n < 15 && k.flags[n] & PASS) n++; return n; };
/** Who walks with us when stage n (from 0) is open. */
export const party = (n: number): AllyId[] => ALL.filter((a) => ALLIES[a].from <= n + 1);
/** Learned ways are bits: 1 the second, 2 the third. */
export const knows = (k: Kept, a: AllyId, way: number): boolean => way === 0 || !!((k.learned[a] ?? 0) >> (way - 1) & 1);

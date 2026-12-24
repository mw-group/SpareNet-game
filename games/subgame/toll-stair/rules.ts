// The Toll Stair, the rules without any drawing. check.mjs walks the stairs with them.
//
// Ten things you know, each with a weight. Every door takes one and gives its weight to a neighbour. In a fight one thing is used a turn;
// what has been used lies face down until all have been used. The foes say what they will do. Nothing is left to chance but who waits where.

export type Kind = 'hit' | 'guard' | 'mend' | 'less' | 'slow';
export interface Skill {
  hit?: number; times?: number; all?: number; self?: number; block?: number; thorns?: number; heal?: number; less?: number; burn?: number;
  horn?: boolean; echo?: boolean; crack?: boolean; sulk?: boolean;
  from: number; kind: Kind;
}
/** All numbers are for a weight of one. `from`: the step of the stairs that teaches it. */
export const SKILLS = {
  punch: { hit: 4, from: 0, kind: 'hit' }, sweep: { all: 2.2, from: 0, kind: 'hit' }, tap: { hit: 4.5, times: 3, from: 0, kind: 'hit' }, hammer: { hit: 6, self: 0.5, from: 0, kind: 'hit' }, arms: { block: 5, from: 0, kind: 'guard' },
  gate: { block: 3, thorns: 1.5, from: 0, kind: 'guard' }, breath: { heal: 2.5, from: 0, kind: 'mend' }, borrow: { block: 2.5, hit: 2, from: 0, kind: 'guard' }, ash: { less: 2, all: 0.8, from: 0, kind: 'less' }, ember: { burn: 1.2, from: 0, kind: 'slow' },
  hook: { hit: 3, heal: 1, from: 1, kind: 'mend' }, horn: { block: 2, horn: true, from: 1, kind: 'guard' }, shade: { hit: 3, less: 1, from: 2, kind: 'less' }, sleeve: { block: 2, all: 1.2, from: 2, kind: 'guard' }, echo: { echo: true, from: 3, kind: 'hit' }, crack: { hit: 3, crack: true, from: 3, kind: 'hit' },
  curl: { block: 4, heal: 0.8, from: 4, kind: 'guard' }, tea: { heal: 1.5, less: 1.5, from: 4, kind: 'mend' }, rain: { all: 2.6, times: 2, from: 5, kind: 'hit' }, sulk: { sulk: true, from: 5, kind: 'hit' },
} satisfies Record<string, Skill>;
export type SkillId = keyof typeof SKILLS;
export const IDS = Object.keys(SKILLS) as SkillId[];
export const skill = (id: SkillId): Skill => SKILLS[id];
/** Alone at the bottom these hit with what they keep off. */
export const QUIET: SkillId[] = ['arms', 'curl', 'breath', 'horn', 'tea', 'ash'];
export const ECHO = { share: 0.8, least: 3, most: 9 }, SULK = { least: 2.5, most: 6 }, HORN = 1.6;
/** Yourself at the bottom knows every blow of yours: no single one counts for more than this. */
export const MOST = 40;

export type FoeId = 'sill' | 'rings' | 'stool' | 'cranes' | 'letterbox' | 'counter' | 'slippers' | 'pole' | 'boiler' | 'twins' | 'clock' | 'umbrellas' | 'mill' | 'abacus' | 'chair' | 'drums' | 'lamp' | 'hall' | 'you';
export interface FoeKind { one: { hp: number; shell?: number; beats: number[] }[] }
export const FOES: Record<FoeId, FoeKind> = {
  sill: { one: [{ hp: 14, beats: [3, 3, 5] }] }, rings: { one: [{ hp: 8, beats: [2] }, { hp: 8, beats: [2, 3] }] },
  stool: { one: [{ hp: 20, beats: [3, 7] }] }, cranes: { one: [{ hp: 7, beats: [2] }, { hp: 7, beats: [2] }, { hp: 7, beats: [2] }] },
  letterbox: { one: [{ hp: 18, shell: 2, beats: [4, 4, 6] }] }, counter: { one: [{ hp: 26, beats: [2, 4, 9] }] },
  slippers: { one: [0, 1, 2, 3].map(() => ({ hp: 8, beats: [2] })) }, pole: { one: [{ hp: 30, beats: [5, 5, 8] }] },
  boiler: { one: [{ hp: 40, shell: 1, beats: [0, 0, 14] }] }, twins: { one: [{ hp: 20, shell: 1, beats: [4, 5] }, { hp: 20, shell: 1, beats: [5, 4] }] },
  clock: { one: [{ hp: 42, beats: [6, 6, 6, 12] }] }, umbrellas: { one: [0, 1, 2].map(() => ({ hp: 13, beats: [3, 3, 4] })) },
  mill: { one: [{ hp: 44, shell: 2, beats: [7, 9] }] }, abacus: { one: [{ hp: 52, beats: [4, 8, 15] }] },
  chair: { one: [{ hp: 50, beats: [8] }] }, drums: { one: [{ hp: 25, shell: 2, beats: [6, 8] }, { hp: 25, shell: 2, beats: [8, 6] }] },
  lamp: { one: [{ hp: 56, beats: [8, 8, 14] }] }, hall: { one: [{ hp: 60, shell: 1, beats: [9] }] },
  you: { one: [{ hp: 66, beats: [9, 13, 11] }] },
};
export const FLOORS: FoeId[][] = [['sill', 'rings'], ['stool', 'cranes'], ['letterbox', 'counter'], ['slippers', 'pole'], ['boiler', 'twins'], ['clock', 'umbrellas'], ['mill', 'abacus'], ['chair', 'drums'], ['lamp', 'hall'], ['you']];

// ───────── a fight ─────────

export interface Card { id: SkillId; w: number; down: boolean }
export interface Foe { hp: number; max: number; shell: number; beats: number[]; i: number; burn: number }
export interface Fight { kind: FoeId; cards: Card[]; foes: Foe[]; hp: number; max: number; horn: boolean; last: number; turn: number }
export interface Done { card: number; hits: { foe: number; hp: number }[]; block: number; heal: number; self: number; less: number; burns: { foe: number; hp: number }[]; strikes: { foe: number; raw: number; hp: number; back: number }[]; dead: number[]; fresh: boolean }
export const LONGEST = 60;
export const round1 = (v: number): number => Math.round(v * 10) / 10;

export const begin = (kind: FoeId, cards: Card[], hp: number, max: number): Fight => ({ kind: kind, cards: cards.map((c) => ({ ...c, down: false })), foes: FOES[kind].one.map((f) => ({ hp: f.hp, max: f.hp, shell: f.shell ?? 0, beats: f.beats, i: 0, burn: 0 })), hp: hp, max: max, horn: false, last: 0, turn: 0 });
export const copy = (f: Fight): Fight => ({ ...f, cards: f.cards.map((c) => ({ ...c })), foes: f.foes.map((o) => ({ ...o })) });
export const over = (f: Fight): 'won' | 'lost' | null => f.foes.every((o) => o.hp <= 0) ? 'won' : f.hp <= 0 || f.turn >= LONGEST ? 'lost' : null;
export const beat = (o: Foe): number => o.hp > 0 ? o.beats[o.i % o.beats.length] : 0;
/** What a card gives with this weight now: the numbers written on it. */
export function gives(f: { hp: number; max: number; last: number; horn: boolean }, c: { id: SkillId; w: number }): { hit: number; all: number; block: number; thorns: number; heal: number; less: number; burn: number; self: number } {
  const s = skill(c.id), k = c.w * (f.horn ? HORN : 1);
  let hit = (s.hit ?? 0) * k;
  if (s.echo) hit = Math.max(ECHO.least * k, Math.min(ECHO.most * k, f.last * ECHO.share));
  if (s.sulk) hit = (SULK.least + (SULK.most - SULK.least) * (1 - Math.max(0, f.hp) / f.max)) * k;
  return { hit: hit, all: (s.all ?? 0) * k, block: (s.block ?? 0) * k, thorns: (s.thorns ?? 0) * k, heal: (s.heal ?? 0) * k, less: (s.less ?? 0) * k, burn: (s.burn ?? 0) * k, self: (s.self ?? 0) * k };
}
/** One turn: the card, the burning, the foes. Changes `f`. */
export function turn(f: Fight, card: number): Done {
  const c = f.cards[card], s = skill(c.id), g = gives(f, c), d: Done = { card: card, hits: [], block: g.block, heal: 0, self: 0, less: g.less, burns: [], strikes: [], dead: [], fresh: false };
  const front = f.foes.findIndex((o) => o.hp > 0), alone = f.cards.length === 1 && f.kind === 'you' && QUIET.includes(c.id);
  const strike = (i: number, sum: number): number => { const o = f.foes[i]; if (!o || o.hp <= 0 || sum <= 0) return 0; const n = s.times ?? 1; let got = 0; for (let k = 0; k < n; k++) got += Math.max(0, sum / n - o.shell); got = Math.min(o.hp, got, f.kind === 'you' ? MOST : got); o.hp = round1(o.hp - got); d.hits.push({ foe: i, hp: got }); return got; };
  if (s.crack) for (const o of f.foes) o.shell = 0;
  let dealt = strike(front, g.hit);
  if (g.all) for (let i = 0; i < f.foes.length; i++) dealt += strike(i, g.all);
  if (g.burn && front >= 0) f.foes[front].burn = round1(f.foes[front].burn + g.burn);
  f.last = dealt; f.horn = !!s.horn;
  if (g.self) { d.self = g.self; f.hp = round1(Math.max(0.1, f.hp - g.self)); }
  if (g.heal) { const was = f.hp; f.hp = round1(Math.min(f.max, f.hp + g.heal)); d.heal = f.hp - was; }
  f.foes.forEach((o, i) => { if (o.hp > 0 && o.burn) { const b = Math.min(o.hp, o.burn); o.hp = round1(o.hp - b); d.burns.push({ foe: i, hp: b }); } });
  // Less counts against every single foe, the guard is used up by one after the other.
  let left = g.block;
  f.foes.forEach((o, i) => {
    if (o.hp <= 0) return;
    const raw = beat(o), soft = Math.max(0, raw - g.less), kept = Math.min(left, soft), hurt = soft - kept;
    left -= kept; o.i++;
    let back = raw > 0 ? g.thorns : 0;
    if (alone) back += raw - hurt + (g.heal ? Math.min(g.heal, raw) : 0);
    f.hp = round1(f.hp - hurt); back = Math.min(o.hp, back); o.hp = round1(o.hp - back);
    d.strikes.push({ foe: i, raw: raw, hp: hurt, back: back });
  });
  c.down = true; f.turn++;
  if (f.cards.every((v) => v.down)) { for (const v of f.cards) v.down = false; d.fresh = true; }
  f.foes.forEach((o, i) => { if (o.hp <= 0.04) { o.hp = 0; d.dead.push(i); } });
  return d;
}

// ───────── the stairs ─────────

export const HEAL = 10, HEAL_UP = 14, GIVE_UP = 1.4, STEPS = [30, 40, 50, 60, 70, 80, 90, 100], BELL = 6, BOTTOM = 30;
export const health = (steps: number): number => 54 + steps;
export type Roll = () => number;
export const known = (steps: number): SkillId[] => IDS.filter((id) => skill(id).from <= steps);
/** Ten of what you know in a row; the first `steps` weigh half more. Never without any guard or mending. */
export function deal(steps: number, roll: Roll): Card[] {
  const pool = known(steps), ids: SkillId[] = [];
  while (ids.length < 10) ids.push(pool.splice(Math.floor(roll() * pool.length), 1)[0]);
  if (!ids.some((id) => skill(id).block || skill(id).heal)) ids[Math.floor(roll() * 10)] = 'arms';
  return ids.map((id, i) => ({ id: id, w: 1 + (i < steps ? 0.5 : 0), down: false }));
}
/** Leaves card i at the door; its weight goes to the neighbour on that side. */
export function leave(cards: Card[], i: number, side: -1 | 1): Card[] { const to = i + side; return cards.map((c, k) => k === to ? { ...c, w: round1(c.w + cards[i].w) } : { ...c }).filter((_, k) => k !== i); }
export const sides = (cards: Card[], i: number): (-1 | 1)[] => ([-1, 1] as (-1 | 1)[]).filter((s) => i + s >= 0 && i + s < cards.length);
/** Who waits on every floor this time. */
export const crowd = (roll: Roll): FoeId[] => FLOORS.map((f) => f[Math.floor(roll() * f.length)]);
/** Upward: the new thing takes its weight from the heaviest. */
export function take(cards: Card[], id: SkillId): Card[] { const big = cards.reduce((a, b) => b.w > a.w ? b : a); return [...cards.map((c) => c === big ? { ...c, w: round1(c.w - GIVE_UP) } : { ...c }), { id: id, w: GIVE_UP, down: false }]; }
export const offer = (cards: Card[], roll: Roll): SkillId[] => { const pool = IDS.filter((id) => !cards.some((c) => c.id === id)); const a = pool.splice(Math.floor(roll() * pool.length), 1)[0]; return [a, pool[Math.floor(roll() * pool.length)]]; };
export const bells = (floors: number, bottom: boolean): number => floors * BELL + (bottom ? BOTTOM : 0);

export interface Trip { up: boolean; floor: number; hp: number; max: number; cards: Card[]; crowd: FoeId[]; again: boolean; shuffled: boolean; left: { id: SkillId; floor: number }[]; offer: SkillId[]; atDoor: boolean; /** Strength when this landing was reached, and the fight as it stands. */ from: number; fight: Fight | null }
export interface Kept { steps: number; bells: number; trips: number; seals: SkillId[]; ups: number; clean: number; deepest: number; last: SkillId | ''; trip: Trip | null; told: string[]; seen: SkillId[]; finds: Kind[] }
export const fresh = (): Kept => ({ steps: 0, bells: 0, trips: 0, seals: [], ups: 0, clean: 0, deepest: 0, last: '', trip: null, told: [], seen: [], finds: [] });

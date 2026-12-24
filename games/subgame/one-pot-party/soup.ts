// The rules of the one pot, without a picture: how much soup, how strong, who drinks, what is knocked over.
// The game and the proof (check.mjs) both use these functions.

export const SWORD = 0, SHIELD = 1, FIRE = 2;
export type Act = 'none' | 'stir' | 'water';
/** Ladles for the sword, the shield and the fire, and what else is done in this hand. */
export interface Hand { sip: [number, number, number]; act: Act }
export interface Foe { kind: number; hp: number; full: number }
export interface Tools { pot: number; sword: number; shield: number; fire: number }
export interface Pot { /** Ladles in the pot. */ vol: number; /** Taste in the pot; taste divided by ladles is how strong it is. */ taste: number; cap: number }
/** What was put into the pot on this road, as factors. */
export interface Spice { sword: number; shield: number; fire: number }
export interface State { pot: Pot; foes: Foe[]; turn: number; spice: Spice; tools: Tools }

/** The fifteen: what each knocks out of the pot, hand after hand, then from the start again. */
export const SPILL: number[][] = [[1, 1], [0, 2], [2, 0], [0, 0, 5], [2, 1], [1, 1, 2], [0, 4], [2, 2], [0, 3, 3], [3, 0, 3], [0, 0, 0, 9], [2, 3, 2], [1, 4], [2, 0, 4], [3, 2, 6]];
const [MUD, HOP, RAT, RAM, FLAME, STUMP, FISH, SNOW, CRAB, WIND, BEAR, SNAKE, ICE, SPRING, KING] = SPILL.map((_, i) => i);
export const FOODS = ['radish', 'mushroom', 'ham', 'rice', 'tofu', 'kelp', 'chili', 'pepper', 'bone'] as const;
export type Food = (typeof FOODS)[number];
interface Road { fights: [kind: number, hp: number][][]; food: [Food, Food, Food]; /** Taste that must be left for the table in the village. */ feast: number }
export const ROADS: Road[] = [
  { fights: [[[MUD, 10]], [[MUD, 10], [MUD, 9]], [[HOP, 11], [MUD, 8]]], food: ['radish', 'rice', 'mushroom'], feast: 16 },
  { fights: [[[RAT, 8]], [[HOP, 13], [RAT, 8]], [[RAM, 25]]], food: ['radish', 'mushroom', 'chili'], feast: 14 },
  { fights: [[[FLAME, 8], [MUD, 7]], [[FISH, 14]], [[RAM, 19], [MUD, 7]]], food: ['radish', 'kelp', 'rice'], feast: 14 },
  { fights: [[[HOP, 12], [HOP, 12]], [[RAT, 7], [RAT, 7]], [[STUMP, 22]]], food: ['mushroom', 'pepper', 'tofu'], feast: 13 },
  { fights: [[[FLAME, 9], [FLAME, 9]], [[RAM, 23], [RAT, 7]], [[FISH, 17], [MUD, 8]]], food: ['bone', 'mushroom', 'chili'], feast: 12 },
  { fights: [[[SNOW, 13]], [[STUMP, 22], [MUD, 8]], [[SNOW, 13], [HOP, 10]], [[RAM, 19], [RAM, 19]]], food: ['ham', 'radish', 'rice'], feast: 13 },
  { fights: [[[WIND, 19]], [[SNOW, 15], [FLAME, 9]], [[CRAB, 32]], [[WIND, 19], [RAT, 7]]], food: ['ham', 'pepper', 'tofu'], feast: 13 },
  { fights: [[[BEAR, 35]], [[RAT, 6], [RAT, 6], [RAT, 6]], [[BEAR, 35], [MUD, 6]]], food: ['bone', 'chili', 'mushroom'], feast: 7 },
  { fights: [[[SNAKE, 28]], [[FISH, 14], [SNOW, 12]], [[CRAB, 26], [FLAME, 8]], [[SNAKE, 29]]], food: ['ham', 'pepper', 'kelp'], feast: 8 },
  { fights: [[[ICE, 23]], [[ICE, 23], [SNOW, 15]], [[WIND, 19], [MUD, 8], [MUD, 8]], [[ICE, 24], [ICE, 24]]], food: ['ham', 'rice', 'bone'], feast: 6 },
  { fights: [[[SNAKE, 23], [FLAME, 6]], [[SPRING, 39]], [[CRAB, 20], [SNOW, 9]], [[SPRING, 39]]], food: ['ham', 'chili', 'tofu'], feast: 5 },
  { fights: [[[BEAR, 23], [ICE, 12]], [[SNAKE, 17], [SNAKE, 17]], [[SPRING, 29]], [[KING, 42]]], food: ['ham', 'pepper', 'bone'], feast: 4 },
];
export const COST: Record<keyof Tools, number[]> = { pot: [40, 70, 110, 150], sword: [35, 60, 95, 140], shield: [30, 55, 85, 125], fire: [35, 60, 95, 140] };
export const START = 12, SIP = 2, WATER = 3;

export const fresh = (t: Tools): Pot => { const v = START + 1.5 * t.pot; return { vol: v, taste: v, cap: v }; };
export const plain = (): Spice => ({ sword: 1, shield: 1, fire: 1 });
export const strength = (p: { vol: number; taste: number }): number => (p.vol > 0.001 ? Math.min(2, p.taste / p.vol) : 0);
export const watered = (p: Pot): Pot => ({ ...p, vol: Math.min(p.cap, p.vol + WATER) });
/** The pot once `n` ladles are gone, with their share of the taste. */
export const without = (p: Pot, n: number): Pot => { const v = Math.max(0, p.vol - n); return { ...p, vol: v, taste: p.vol > 0 ? (p.taste * v) / p.vol : 0 }; };
export function put(p: Pot, f: Food, s: Spice): [Pot, Spice] {
  const add = (taste: number, vol = 0): Pot => ({ ...p, taste: p.taste + taste, vol: Math.max(1, Math.min(p.cap, p.vol + vol)) }); const q = { ...s };
  switch (f) {
    case 'radish': return [add(2.5), q]; case 'mushroom': return [add(3.5), q]; case 'ham': return [add(5), q]; case 'rice': return [add(1, 2), q]; case 'tofu': return [add(2, 1), q]; case 'kelp': return [add(3, -1), q];
    case 'chili': q.sword *= 1.35; return [p, q]; case 'pepper': q.fire *= 1.4; return [p, q]; case 'bone': q.shield *= 1.3; return [add(2), q];
  }
}
/** By the road the pot fills up a little by itself. */
export const refill = (p: Pot): Pot => ({ ...p, vol: Math.min(p.cap, p.vol + 2), taste: p.taste + 1 });
export const begin = (road: number, fight: number, pot: Pot, spice: Spice, tools: Tools): State => ({ pot, spice, tools, turn: 0, foes: ROADS[road].fights[fight].map(([kind, hp]) => ({ kind, hp, full: hp })) });
export const spillOf = (f: Foe, turn: number): number => (f.hp > 0 ? SPILL[f.kind][turn % SPILL[f.kind].length] : 0);

export interface Outcome { state: State; /** What each foe loses. */ cut: number[]; sword: number[]; fire: number; spill: number; blocked: number; lost: number; drunk: number; strong: number }
/** One hand (a warmed shield gives back at most half of what its ladles held, so that waiting never pays): water first, then the ladles, sword and fire strike, and whoever still stands knocks against the pot. */
export function play(s: State, h: Hand): Outcome {
  let pot = h.act === 'water' ? watered(s.pot) : s.pot; const strong = strength(pot), drunk = Math.min(pot.vol, h.sip[0] + h.sip[1] + h.sip[2]), k = strong * (h.act === 'stir' ? 1.15 + 0.03 * s.tools.fire : 1);
  pot = without(pot, drunk); const foes = s.foes.map((f) => ({ ...f })), sword = foes.map(() => 0), fire = h.sip[FIRE] * 2.2 * k * s.spice.fire * (1 + 0.12 * s.tools.fire); let blow = h.sip[SWORD] * 3 * k * s.spice.sword * (1 + 0.12 * s.tools.sword);
  foes.forEach((f, i) => { if (f.hp <= 0 || blow <= 0) return; const v = Math.min(f.hp, blow); f.hp -= v; blow -= v; sword[i] = v; }); if (fire) for (const f of foes) f.hp -= fire; for (const f of foes) if (f.hp < 0.05) f.hp = 0;
  const spill = foes.reduce((a, f) => a + spillOf(f, s.turn), 0), wall = h.sip[SHIELD] * 4 * k * s.spice.shield * (1 + 0.12 * s.tools.shield), blocked = Math.min(spill, wall), lost = Math.min(pot.vol, spill - blocked); pot = without(pot, lost); pot.taste += Math.min(blocked * 0.05 * s.tools.shield, h.sip[SHIELD] * Math.min(1, strong) * 0.5);
  return { state: { ...s, pot, foes, turn: s.turn + 1 }, cut: s.foes.map((f, i) => f.hp - foes[i].hp), sword, fire, spill, blocked, lost, drunk, strong };
}
export const won = (s: State): boolean => s.foes.every((f) => f.hp <= 0);
/** Less than one ladle: nobody can drink any more. */
export const empty = (s: State): boolean => s.pot.vol < 0.95;
/** All hands that are possible with what is in the pot. */
export function hands(p: Pot): Hand[] { const out: Hand[] = []; for (const act of ['none', 'stir', 'water'] as Act[]) { if (act === 'water' && p.vol > p.cap - 0.5) continue; const v = act === 'water' ? watered(p).vol : p.vol; for (let a = 0; a <= SIP; a++) for (let b = 0; b <= SIP; b++) for (let c = 0; c <= SIP; c++) if (a + b + c <= v + 0.051 && (act !== 'stir' || a + b + c > 0)) out.push({ sip: [a, b, c], act }); } return out; }
export const earn = (road: number, taste: number): number => Math.round(20 + 5 * road + taste * 2);
export const comfort = (road: number, fights: number): number => Math.round(6 + 2 * road + fights * (3 + road));

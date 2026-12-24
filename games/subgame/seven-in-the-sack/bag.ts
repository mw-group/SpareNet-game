// The rules, without any picture: two sacks of seven moves, both turned over at the same time. The game and check.mjs use the same functions.

export type Mine = 'bare' | 'chop' | 'shield' | 'heavy' | 'stab' | 'bash' | 'breath' | 'guard' | 'sand' | 'double' | 'dodge' | 'counter' | 'gap' | 'first' | 'last' | 'reckless';
export type Theirs = 'grab' | 'bite' | 'pounce' | 'claws' | 'roar' | 'curl' | 'lick' | 'thorns' | 'nap';
export const MINE: Mine[] = ['bare', 'chop', 'shield', 'heavy', 'stab', 'bash', 'breath', 'guard', 'sand', 'double', 'dodge', 'counter', 'gap', 'first', 'last', 'reckless'];
export const THEIRS: Theirs[] = ['grab', 'bite', 'pounce', 'claws', 'roar', 'curl', 'lick', 'thorns', 'nap'];
/** How hard a move of theirs strikes; those with a number here count as striking. */
export const HITS: Partial<Record<Theirs, number>> = { grab: 3, bite: 5, pounce: 8, claws: 6, roar: 2 };
const WALL: Partial<Record<Theirs, number>> = { roar: 2, curl: 5, thorns: 3 };
export const SEVEN = 7, ROUNDS = 3, REST = 6;

export interface Result { /** What I lose, the healing already taken off (may be below zero). */ me: number; /** What it loses, likewise. */ it: number; struck: boolean; blocked: boolean }
/** Both moves at once. `used` is how many moves I have already used in this round. */
export function meet(a: Mine, b: Theirs, used: number): Result {
  const hit = HITS[b] ?? 0, on = hit > 0, wall = WALL[b] ?? 0; let out = 0, block = 0, heal = 0, own = 0, take = hit, through = false;
  if (a === 'bare') out = 1; else if (a === 'chop') out = 3; else if (a === 'shield') block = 5; else if (a === 'heavy') out = on ? 2 : 7; else if (a === 'stab') { out = 3; through = true; } else if (a === 'bash') { out = 2; block = 2; } else if (a === 'breath') { out = 2; heal = 2; } else if (a === 'guard') { block = 3; heal = 2; }
  else if (a === 'sand') { out = 2; take = Math.floor(hit / 2); } else if (a === 'double') out = 4; else if (a === 'dodge') { take = 0; if (on) out = 4; } else if (a === 'counter') { take = Math.ceil(hit / 2); out = hit; } else if (a === 'gap') { out = on ? 1 : 6; block = on ? 2 : 0; } else if (a === 'first') out = Math.max(0, 5 - used); else if (a === 'last') out = used; else { out = 6; own = 3; }
  const dealt = Math.max(0, out - (through ? 0 : wall)), sting = b === 'thorns' && out > 0 ? 2 : 0;
  return { me: Math.max(0, take - block) + own + sting - heal, it: dealt - (b === 'lick' ? 3 : 0), struck: dealt > 0, blocked: (on && block > 0) || (out > 0 && dealt < out) };
}

export type Bag = Partial<Record<Theirs, number>>;
export interface Foe { bag: Bag; hp: number; coins: number }
/** Three roads of eight, in the order in which they stand on the road. */
export const FOES: Foe[] = [
  { bag: { grab: 2, nap: 5 }, hp: 18, coins: 6 }, { bag: { grab: 3, curl: 2, nap: 2 }, hp: 18, coins: 7 }, { bag: { bite: 3, nap: 4 }, hp: 20, coins: 8 }, { bag: { claws: 2, nap: 5 }, hp: 24, coins: 9 }, { bag: { lick: 1, grab: 3, nap: 3 }, hp: 19, coins: 10 }, { bag: { thorns: 2, grab: 3, nap: 2 }, hp: 23, coins: 11 }, { bag: { roar: 3, grab: 3, nap: 1 }, hp: 26, coins: 12 }, { bag: { pounce: 3, roar: 1, nap: 3 }, hp: 21, coins: 24 },
  { bag: { grab: 3, bite: 1, nap: 3 }, hp: 31, coins: 14 }, { bag: { curl: 2, pounce: 1, nap: 4 }, hp: 14, coins: 15 }, { bag: { claws: 2, roar: 1, nap: 4 }, hp: 18, coins: 16 }, { bag: { pounce: 1, bite: 2, nap: 4 }, hp: 13, coins: 17 }, { bag: { lick: 1, bite: 2, roar: 2, nap: 2 }, hp: 17, coins: 18 }, { bag: { thorns: 3, bite: 2, nap: 2 }, hp: 16, coins: 19 }, { bag: { roar: 2, bite: 2, grab: 2, nap: 1 }, hp: 25, coins: 20 }, { bag: { pounce: 2, curl: 1, claws: 1, lick: 1, nap: 2 }, hp: 19, coins: 40 },
  { bag: { grab: 2, roar: 3, nap: 2 }, hp: 28, coins: 22 }, { bag: { nap: 5, pounce: 2 }, hp: 21, coins: 23 }, { bag: { claws: 3, nap: 4 }, hp: 17, coins: 24 }, { bag: { lick: 1, pounce: 1, bite: 2, nap: 3 }, hp: 17, coins: 25 }, { bag: { thorns: 2, pounce: 1, bite: 1, nap: 3 }, hp: 18, coins: 26 }, { bag: { bite: 3, roar: 2, nap: 2 }, hp: 20, coins: 27 }, { bag: { pounce: 3, nap: 4 }, hp: 16, coins: 28 }, { bag: { pounce: 2, bite: 2, claws: 1, lick: 1, nap: 1 }, hp: 20, coins: 60 },
];
export const listOf = (b: Bag): Theirs[] => THEIRS.flatMap((k) => Array<Theirs>(b[k] ?? 0).fill(k));
export const roadOf = (n: number): number[] => Array.from({ length: 8 }, (_, i) => n * 8 + i);
/** Eight of the twenty-four by chance, the easy ones first. */
export const wild = (r: () => number): number[] => { const a = FOES.map((_, i) => i), out: number[] = []; while (out.length < 8) out.push(a.splice(Math.floor(r() * a.length), 1)[0]); return out.sort((p, q) => FOES[p].coins - FOES[q].coins); };

// ───────── What is bought at the crossroads ─────────
export const BOWLS = [20, 30, 45, 60, 80, 100], SWAPS: { from: Mine; to: Mine; cost: number }[] = [{ from: 'bare', to: 'double', cost: 30 }, { from: 'bare', to: 'bash', cost: 45 }, { from: 'chop', to: 'heavy', cost: 70 }, { from: 'shield', to: 'breath', cost: 90 }, { from: 'chop', to: 'gap', cost: 110 }, { from: 'shield', to: 'dodge', cost: 130 }];
export const SHELF: { move: Mine; cost: number }[] = [{ move: 'counter', cost: 60 }, { move: 'gap', cost: 60 }, { move: 'first', cost: 70 }, { move: 'last', cost: 80 }, { move: 'reckless', cost: 80 }];
const ALWAYS: Mine[] = ['heavy', 'stab', 'bash', 'breath', 'guard', 'sand', 'double', 'dodge'];
export const HEAVY: Mine[] = ['heavy', 'double', 'gap', 'reckless'];
export const topHp = (bowls: number): number => 26 + 2 * bowls;
/** The seven one sets out with; `worn` are the bought exchanges that are switched on. */
export const startBag = (worn: number[]): Mine[] => { const b: Mine[] = ['bare', 'bare', 'chop', 'chop', 'chop', 'shield', 'shield']; for (const i of worn) { const at = b.indexOf(SWAPS[i].from); if (at >= 0) b[at] = SWAPS[i].to; } return tidy(b); };
export const tidy = (b: Mine[]): Mine[] => [...b].sort((p, q) => MINE.indexOf(p) - MINE.indexOf(q));
/** Three moves to choose one from. In the first five offers of a road a heavy one is among them while the sack has none. */
export function offer(bag: Mine[], bought: number[], nth: number, r: () => number): Mine[] {
  const room = [...ALWAYS, ...bought.map((i) => SHELF[i].move)].filter((m) => bag.filter((q) => q === m).length < 2), out: Mine[] = []; if (nth < 5 && !bag.some((m) => HEAVY.includes(m))) { const h = room.filter((m) => HEAVY.includes(m)); out.push(h[Math.floor(r() * h.length)]); }
  while (out.length < 3) { const m = room[Math.floor(r() * room.length)]; if (!out.includes(m)) out.push(m); } if (r() < 0.5) out.reverse(); return out;
}

// ───────── One fight ─────────
export interface Fight { foe: number; hp: number; top: number; me: number; /** What is still in the two sacks. */ mine: Mine[]; its: Theirs[]; bag: Mine[]; round: number; used: number; end: null | 'won' | 'fell' | 'yawn' }
export const begin = (foe: number, me: number, bag: Mine[]): Fight => ({ foe, hp: FOES[foe].hp, top: FOES[foe].hp, me, mine: [...bag], its: listOf(FOES[foe].bag), bag: [...bag], round: 1, used: 0, end: null });
/** I use one move, it draws `b`. When both fall together it is still a win, with one point left. */
export function hand(f: Fight, a: Mine, b: Theirs, top: number): { next: Fight; r: Result } {
  const r = meet(a, b, f.used), n: Fight = { ...f, mine: [...f.mine], its: [...f.its], used: f.used + 1 }; n.mine.splice(n.mine.indexOf(a), 1); n.its.splice(n.its.indexOf(b), 1); n.hp = Math.min(f.top, f.hp - r.it); n.me = Math.min(top, f.me - r.me);
  if (n.hp <= 0) { n.hp = 0; n.me = Math.max(1, n.me); n.end = 'won'; } else if (n.me <= 0) { n.me = 0; n.end = 'fell'; } else if (!n.mine.length) { if (f.round >= ROUNDS) n.end = 'yawn'; else { n.round = f.round + 1; n.used = 0; n.mine = [...f.bag]; n.its = listOf(FOES[f.foe].bag); } }
  return { next: n, r };
}
/** After a win: six points, and one more for every move that was not needed. */
export const rest = (f: Fight, top: number): number => Math.min(top, f.me + REST + f.mine.length);

/** Moves that can end a fight; each gives a stamp the first time it does. */
export const STAMPS: Mine[] = MINE.filter((m) => m !== 'shield' && m !== 'guard');

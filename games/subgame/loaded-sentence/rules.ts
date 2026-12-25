// The words, how a sentence is read, what it is worth, the eight books, prices. No drawing here: check-sentence.mjs uses it as well.

export const THINGS = ['stone', 'rain', 'needle', 'bell', 'bird', 'fire', 'door', 'mirror'] as const;
export const LOOKS = ['heavy', 'cold', 'twin', 'tiny', 'long', 'loud', 'sharp', 'first', 'last', 'borrowed'] as const;
export const MARKS = ['comma', 'bang', 'dash', 'dots', 'quote'] as const;
export type Thing = (typeof THINGS)[number]; export type Look = (typeof LOOKS)[number]; export type Mark = (typeof MARKS)[number]; export type Card = Thing | Look | Mark;
export const CARDS: Card[] = [...THINGS, ...LOOKS, ...MARKS];
export const isThing = (c: Card | null | undefined): c is Thing => (THINGS as readonly string[]).includes(c ?? ''), isLook = (c: Card | null | undefined): c is Look => (LOOKS as readonly string[]).includes(c ?? ''), isMark = (c: Card | null | undefined): c is Mark => (MARKS as readonly string[]).includes(c ?? '');

/** hit: damage; sec: time it takes; many: how many it usually reaches, only for the number on the target. */
export const BASE: Record<Thing, { hit: number; sec: number; many: number }> = {
  stone: { hit: 10, sec: 0.45, many: 1 }, rain: { hit: 12, sec: 0.45, many: 1.03 }, needle: { hit: 7, sec: 0.3, many: 1.5 }, bell: { hit: 8, sec: 0.6, many: 2.25 },
  bird: { hit: 9, sec: 0.4, many: 1.1 }, fire: { hit: 12, sec: 0.45, many: 1.15 }, door: { hit: 6, sec: 0.55, many: 2 }, mirror: { hit: 8, sec: 0.45, many: 1.8 },
};
const PLUS: Partial<Record<Look, number>> = { heavy: 0.6, cold: 0.15, twin: 0.7, tiny: -0.15, long: 0.3, loud: 0.1, sharp: 0.35 };

/** One thing flying: power is its whole damage before the length of the sentence and good ink are counted in. */
export interface Shot { thing: Thing; at: number; looks: Look[]; bonus: number; power: number; echo: 0 | 1 | 2 }
/** at: the card that is lit; wait: how long; late: comes back after 1.5 s. */
export interface Beat { at: number; wait: number; shots: Shot[]; late: Shot[] }
export interface Plan { beats: Beat[]; reload: number; cards: number; /** the look or mark at i does nothing */ idle: boolean[]; /** which card a look clings to */ on: number[] }
export interface Odd { noFade?: boolean; looks?: number; comma?: number; noBang?: boolean }
export const RELOAD = 0.8;

/** Reads a belt from left to right. Only the order counts, never grammar. */
export function read(belt: (Card | null)[], odd: Odd = {}): Plan {
  const beats: Beat[] = [], idle = belt.map(() => false), on = belt.map(() => -1), things = belt.map((c, i) => (isThing(c) ? i : -1)).filter((i) => i >= 0), said: Partial<Record<Thing, number>> = {}, most = odd.looks ?? 3;
  let wait: { c: Look; i: number }[] = [], plus = 0, dash = 0, before: Shot | null = null, lastMark = false, reload = RELOAD, cards = 0, host: Beat | null = null;
  belt.forEach((c, i) => {
    if (!c) return; cards++;
    if (isLook(c)) { lastMark = false; if (wait.some((q) => q.c === c) || wait.length >= most) idle[i] = true; else wait.push({ c, i }); return; }
    if (isMark(c)) {
      if (lastMark) { idle[i] = true; return; } lastMark = true; const more = i < (things[things.length - 1] ?? -1);
      if (c === 'comma') { plus += odd.comma ?? 0.4; idle[i] = !more; beats.push({ at: i, wait: 0.12, shots: [], late: [] }); }
      else if (c === 'bang') { if (odd.noBang || !more) idle[i] = true; else { plus += 0.9; reload += 0.35; } }
      else if (c === 'dash') { if (more) dash = 2; else idle[i] = true; }
      else if (!before) idle[i] = true;
      else if (c === 'dots') beats.push({ at: i, wait: 0, shots: [], late: [{ ...before, at: i, power: before.power * 0.6, echo: 2 }] });
      else beats.push({ at: i, wait: 0.2, shots: [{ ...before, at: i, power: before.power * 0.8, echo: 1 }], late: [] });
      return;
    }
    lastMark = false; let looks: Look[] = wait.map((q) => q.c);
    for (const q of wait) { on[q.i] = i; if (q.c === 'first' && i !== things[0]) idle[q.i] = true; if (q.c === 'last' && i !== things[things.length - 1]) idle[q.i] = true; }
    if (looks.includes('borrowed')) { const q = wait.find((v) => v.c === 'borrowed')!, own: Look[] = looks.filter((v) => v !== 'borrowed'), from: Look[] = before ? before.looks : [], extra = from.filter((v) => !own.includes(v)).slice(0, most - own.length); if (!extra.length) idle[q.i] = true; looks = [...own, ...extra]; }
    let bonus = plus; for (const v of looks) bonus += PLUS[v] ?? (v === 'first' && i === things[0] ? 1 : v === 'last' && i === things[things.length - 1] ? 1.3 : 0);
    const b = BASE[c], n = said[c] ?? 0, shot: Shot = { thing: c, at: i, looks, bonus, power: b.hit * (1 + bonus) * (odd.noFade ? 1 : 0.8 ** n), echo: 0 }, sec = b.sec * (looks.includes('tiny') ? 0.55 : 1) + (looks.includes('heavy') ? 0.12 : 0);
    said[c] = n + 1; if (dash === 1 && host) { host.shots.push(shot); dash = 0; beats.push({ at: i, wait: 0, shots: [], late: [] }); } else { host = { at: i, wait: sec, shots: [shot], late: [] }; beats.push(host); dash = dash === 2 ? 1 : 0; }
    wait = []; plus = 0; before = shot;
  });
  for (const q of wait) idle[q.i] = true; return { beats, reload, cards, idle, on };
}
export const lengthBonus = (cards: number): number => 1 + 0.02 * cards;
export const secs = (p: Plan): number => p.beats.reduce((a, b) => a + b.wait, 0) + p.reload;
/** Damage a second against an ordinary crowd: the number on the wooden target. */
export const worth = (p: Plan): number => (p.beats.reduce((a, b) => a + [...b.shots, ...b.late].reduce((q, s) => q + s.power * BASE[s.thing].many, 0), 0) * lengthBonus(p.cards)) / Math.max(1, secs(p));

export type Dice = () => number;
export const dice = (seed: number): Dice => { let s = (seed * 2654435761) >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };

// ───────── Books ─────────

export const FOES = ['bug', 'moth', 'typo', 'rubber', 'echoer', 'blot', 'clip'] as const;
export type Foe = (typeof FOES)[number];
export const FOE: Record<Foe, { hp: number; r: number; speed: number; weight: number }> = {
  bug: { hp: 20, r: 26, speed: 66, weight: 1 }, moth: { hp: 28, r: 26, speed: 88, weight: 1 }, typo: { hp: 9, r: 19, speed: 92, weight: 0.5 }, rubber: { hp: 60, r: 34, speed: 50, weight: 2 },
  echoer: { hp: 36, r: 28, speed: 72, weight: 1 }, blot: { hp: 30, r: 27, speed: 70, weight: 1 }, clip: { hp: 45, r: 29, speed: 44, weight: 1 },
};
export type Crowd = Partial<Record<Foe, number>>;
/** need: what the book asks for in damage a second; boss: its life. */
export interface Book { need: number; fresh: Card[]; boss: number; pages: Crowd[] }
export const FIRST_WORDS: Card[] = ['stone', 'rain', 'needle', 'bell', 'heavy', 'cold', 'twin', 'comma', 'bang'];
export const BOOKS: Book[] = [
  { need: 22, fresh: [], boss: 640, pages: [{ bug: 16 }, { bug: 19 }, { bug: 21 }, { bug: 23 }, { bug: 26 }, { bug: 28 }] },
  { need: 29, fresh: ['quote', 'long'], boss: 560, pages: [{ bug: 16 }, { bug: 12, moth: 4 }, { bug: 11, moth: 8 }, { bug: 12, moth: 8 }, { bug: 9, moth: 12 }, { bug: 7, moth: 15 }] },
  { need: 36, fresh: ['tiny', 'bird'], boss: 1350, pages: [{ bug: 8, moth: 6 }, { typo: 40 }, { typo: 32, bug: 7 }, { typo: 24, moth: 8 }, { typo: 40, moth: 6 }, { typo: 32, moth: 5, bug: 7 }] },
  { need: 41, fresh: ['first', 'dash'], boss: 540, pages: [{ bug: 8, typo: 16 }, { rubber: 2, bug: 12 }, { rubber: 4, typo: 24 }, { rubber: 4, moth: 8 }, { rubber: 3, typo: 16, bug: 9 }, { rubber: 6, typo: 24 }] },
  { need: 47, fresh: ['fire', 'loud'], boss: 540, pages: [{ bug: 8, moth: 6 }, { blot: 4, bug: 12 }, { blot: 7, typo: 24 }, { blot: 8, rubber: 4 }, { blot: 6, rubber: 3, moth: 6 }, { blot: 9, typo: 16, rubber: 2 }] },
  { need: 58, fresh: ['last', 'dots'], boss: 1350, pages: [{ typo: 16, bug: 8 }, { clip: 3, bug: 12 }, { clip: 5, typo: 24 }, { clip: 5, blot: 8 }, { clip: 4, blot: 6, moth: 6 }, { clip: 4, blot: 6, rubber: 3 }] },
  { need: 68, fresh: ['mirror', 'sharp'], boss: 1700, pages: [{ bug: 8, blot: 5 }, { echoer: 5, bug: 9 }, { echoer: 6, typo: 24 }, { echoer: 7, clip: 5 }, { echoer: 10, blot: 6 }, { echoer: 5, rubber: 3, blot: 6 }] },
  { need: 76, fresh: ['borrowed', 'door'], boss: 1650, pages: [{ bug: 16 }, { moth: 7, typo: 24 }, { rubber: 4, echoer: 6 }, { blot: 8, clip: 5 }, { typo: 16, echoer: 5, clip: 4 }, { bug: 4, moth: 3, typo: 8, rubber: 1, echoer: 2, blot: 3, clip: 2 }] },
];
export const LAST = 6;
/** Words that can turn up in a book. */
export const pool = (book: number): Card[] => [...FIRST_WORDS, ...BOOKS.slice(0, book + 1).flatMap((b) => b.fresh)];
/** Words to choose from after a page: never two alike, never a fourth of the same, always at least one thing or look; new words of the book come more often. */
export function offer(book: number, hand: Card[], n: number, d: Dice, count = pool(book)): Card[] {
  const out: Card[] = [], fresh = BOOKS[Math.min(7, book)].fresh; let from = count.filter((c) => hand.filter((h) => h === c).length < (isMark(c) ? 2 : 3));
  while (out.length < n && from.length) { const w = from.map((c) => (fresh.includes(c) ? 2.2 : 1) * (isMark(c) ? 0.75 : 1) * (hand.includes(c) ? 0.7 : 1)), all = w.reduce((a, b) => a + b, 0); let r = d() * all, i = 0; while (i < from.length - 1 && (r -= w[i]) > 0) i++; out.push(from[i]); from = from.filter((c) => c !== out[out.length - 1]); }
  if (out.length > 2 && out.every((c) => isMark(c))) (out as Card[])[0] = 'stone'; return out;
}
export const HAND = 16;

// ───────── What ink buys ─────────

export interface Own { slots: number; mark: number; sleeve: number; more: number; ink: number }
export const BARE: Own = { slots: 0, mark: 0, sleeve: 0, more: 0, ink: 0 };
export const SHOP: { id: keyof Own; price: number[]; from: number }[] = [{ id: 'slots', price: [80, 200, 420], from: 0 }, { id: 'mark', price: [60, 150, 300], from: 0 }, { id: 'sleeve', price: [70, 160, 320], from: 0 }, { id: 'more', price: [120, 260], from: 1 }, { id: 'ink', price: [100, 220, 380], from: 1 }];
/** Slots of the belt on a page (0 to 6). */
export const slotsOn = (own: Own, page: number): number => 5 + own.slots + (page >= 3 ? 1 : 0) + (page >= 5 ? 1 : 0);
export const hearts = (own: Own, book: number): number => 6 + own.sleeve * 2 + (book === 0 ? 1 : 0);
export const offers = (own: Own): number => 3 + own.more;
export const inkOf = (own: Own): number => 1 + 0.08 * own.ink;
export const pagePay = (book: number): number => 8 + 3 * (book + 1);
export const bookPay = (book: number): number => 60 + 20 * (book + 1);

// ───────── After the last book ─────────

/** Odd rules of the book without a last page. */
export interface Rule { id: string; freeMarks?: boolean; slots?: number; reload?: number; hurt?: number; odd?: Odd; hit?: number; foeSpeed?: number; rollBell?: boolean; rollWait?: number; heal?: number; offers?: number; back?: boolean }
export const RULES: Rule[] = [
  { id: 'free', freeMarks: true, slots: -2 }, { id: 'quick', reload: 0.5, hurt: 2 }, { id: 'again', odd: { noFade: true, looks: 2 } }, { id: 'bold', hit: 1.4, foeSpeed: 1.3 },
  { id: 'roll', rollBell: true, rollWait: 2 }, { id: 'heal', heal: 2, offers: -1 }, { id: 'pause', odd: { comma: 0.8, noBang: true } }, { id: 'plough', back: true, hit: 1.25 },
];
/** Page p (from 0) of the endless book: crowds of the eight books in turn, a third more life every seven pages. */
export function endless(p: number): { crowd: Crowd | null; boss: number; need: number } {
  const lap = Math.floor(p / 7), k = p % 7, book = (lap * 3 + 1 + (k % 3)) % 8, need = 62 * 1.3 ** lap; return k === 6 ? { crowd: null, boss: (lap * 5 + 2) % 8, need } : { crowd: BOOKS[Math.max(1, book)].pages[Math.min(5, k + (lap > 0 ? 1 : 0))], boss: -1, need };
}
/** Eight small tasks: these words, this crowd, how fast? */
export const LIMITS: { words: Card[]; slots: number; crowd: Crowd; need: number; time: number }[] = [
  { words: ['stone', 'comma', 'stone', 'heavy', 'bang'], slots: 5, crowd: { bug: 14 }, need: 22, time: 40 },
  { words: ['bell', 'needle', 'rain', 'cold', 'loud', 'twin'], slots: 6, crowd: { typo: 48 }, need: 30, time: 45 },
  { words: ['first', 'last', 'stone', 'rain', 'needle', 'heavy', 'twin'], slots: 7, crowd: { bug: 10, moth: 8 }, need: 34, time: 45 },
  { words: ['bird', 'tiny', 'bird', 'long', 'dots', 'quote'], slots: 6, crowd: { blot: 11 }, need: 26, time: 50 },
  { words: ['fire', 'loud', 'fire', 'bell', 'dash', 'cold', 'comma'], slots: 6, crowd: { typo: 32, bug: 8 }, need: 36, time: 45 },
  { words: ['sharp', 'stone', 'needle', 'heavy', 'dash', 'quote', 'mirror'], slots: 7, crowd: { rubber: 8 }, need: 40, time: 50 },
  { words: ['stone', 'bird', 'mirror', 'needle', 'rain', 'comma', 'borrowed', 'twin', 'heavy'], slots: 8, crowd: { echoer: 14 }, need: 46, time: 50 },
  { words: ['door', 'bell', 'last', 'loud', 'heavy', 'dots', 'first', 'fire', 'bang'], slots: 8, crowd: { bug: 6, moth: 4, typo: 16, blot: 4, clip: 3 }, need: 50, time: 60 },
];
/** What a page showed; the album has one task for every word. */
export interface Marks { most: Partial<Record<Thing, number>>; kills: number; bird: number; burning: number; door: number; hardest: number; chilled: number; twin: number; passes: number; far: number; loud: number; rubbers: number; late: number; onlyStone: boolean }
export const fresh = (): Marks => ({ most: {}, kills: 0, bird: 0, burning: 0, door: 0, hardest: 0, chilled: 0, twin: 0, passes: 0, far: 0, loud: 0, rubbers: 0, late: 0, onlyStone: false });
export const TASKS: Record<Card, (m: Marks, p: Plan) => boolean> = {
  stone: (m) => m.onlyStone, rain: (m) => (m.most.rain ?? 0) >= 3, needle: (m) => (m.most.needle ?? 0) >= 4, bell: (m) => (m.most.bell ?? 0) >= 5, bird: (m) => m.bird >= 8, fire: (m) => m.burning >= 5, door: (m) => m.door >= 5, mirror: (m) => (m.most.mirror ?? 0) >= 3,
  heavy: (m) => m.hardest >= 40, cold: (m) => m.chilled >= 6, twin: (m) => m.twin >= 12, tiny: (m) => m.passes >= 15, long: (m) => m.far >= 14, loud: (m) => m.loud >= 7, sharp: (m) => m.rubbers >= 4,
  first: (_m, p) => { const s = p.beats.flatMap((b) => b.shots)[0]; return !!s && s.looks.includes('first') && s.bonus >= 2; }, last: (_m, p) => { const all = p.beats.flatMap((b) => b.shots).filter((s) => !s.echo), s = all[all.length - 1]; return !!s && s.looks.includes('last') && s.bonus >= 2.3; },
  borrowed: () => false, comma: () => false, bang: () => false, dash: () => false, dots: (m) => m.late >= 5, quote: (_m, p) => p.beats.some((b) => b.shots.some((s) => s.echo === 1 && s.looks.length >= 3)),
};
/** Tasks that are read from the belt itself. */
export function beltTask(c: Card, belt: (Card | null)[], p: Plan): boolean {
  const live = (k: Card): number => belt.filter((v, i) => v === k && !p.idle[i]).length;
  if (c === 'comma') return live('comma') >= 2; if (c === 'bang') return live('bang') >= 2; if (c === 'dash') return p.beats.some((b) => b.shots.length > 1 && b.shots.every((s) => s.looks.length >= 2));
  if (c === 'borrowed') { const i = belt.findIndex((v, k) => v === 'borrowed' && !p.idle[k]); return i >= 0 && p.beats.some((b) => b.shots.some((s) => s.at === p.on[i] && s.looks.length >= 3)); } return false;
}

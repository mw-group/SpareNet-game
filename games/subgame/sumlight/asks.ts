// All questions of the twelve school years, and numbers in other clothes for planks, lamps and weights.
// Nothing here is typed in by hand: check-asks.mjs works everything out again with a program of its own.
import type { Ask, Kind } from './ask-kit';
import { LOWER } from './asks-lower';
import { PRIMARY } from './asks-primary';
import { UPPER } from './asks-upper';
import { dice, num, value, type Dice } from './maths';

export const KINDS: readonly Kind[] = [...PRIMARY, ...LOWER, ...UPPER];
export const kindOf = (id: string): Kind => KINDS.find((k) => k.id === id)!;
export const ofGrade = (grade: number): Kind[] => KINDS.filter((k) => k.grade === grade);

/** One question of a kind; `level` 1 to 3. */
export function ask(id: string, level: number, seed: number): Ask {
  return { kind: id, ...kindOf(id).make(dice(seed), level) };
}

/** An expression of this school year that is worth `v` (a whole number from 2 to 20). */
export function dressed(d: Dice, grade: number, v: number): string {
  const plus = (): string => { const p = d.int(1, v - 1); return `${p}+${v - p}`; };
  const minus = (n: number): string => { const p = d.int(1, n); return `${v + p}-${p}`; };
  /** `left` and what is missing to v. */
  const fill = (left: string, worth: number): string => (v === worth ? left : `${left}${v > worth ? '+' : '-'}${Math.abs(v - worth)}`);
  const split = [2, 3, 4, 5, 6, 7, 8, 9].filter((k) => v % k === 0 && v / k > 1 && v / k < 10);
  const times = (): string => { if (!split.length) return plus(); const k = d.pick(split); return `${k}*${v / k}`; };
  const over = (): string => { const k = d.int(2, 9); return `${v * k}:${k}`; };
  const forms: (() => string)[][] = [
    [plus, () => minus(6), plus],
    [times, plus, () => minus(30), times],
    [over, times, () => minus(60), over],
    [over, () => { const k = d.int(2, 4), m = d.int(2, 5); return v > k * m ? `${v - k * m}+${k}*${m}` : fill(`${k}*${m}`, k * m); }, times],
    [() => `${num(v / 10)}*10`, () => { const p = d.pick([10, 20, 50]); return `pct(${p})*${(v * 100) / p}`; }, () => `${num(v - 0.5)}+0.5`],
    [() => { const q = d.int(2, 4), p = d.int(1, q - 1); return (v * q) % p === 0 ? `frac(${p},${q})*${(v * q) / p}` : `frac(${v},2)*2`; }, () => { const q = d.int(2, 5); return `${v}*frac(${q},${q})`; }, () => { const q = d.int(2, 5); return `frac(${v},${q})*${q}`; }],
    [() => { const a = d.int(1, 9); return `-${a}+${v + a}`; }, () => { const a = d.int(1, 9); return v > a ? `${v - a}-(-${a})` : `-${a}+${v + a}`; }, () => { if (!split.length) return `-4+${v + 4}`; const k = d.pick(split); return `(-${k})*(-${v / k})`; }],
    [() => { const k = d.int(2, 4); return fill(`${k}^2`, k * k); }, () => fill('2^3', 8), () => fill('(-3)^2', 9), () => fill('2^4', 16)],
    [() => `root(${v * v})`, () => { const k = d.pick(v % 3 === 0 ? [3] : v % 5 === 0 ? [5] : v % 2 === 0 ? [2] : [v]); return `root(${k})*root(${(v * v) / k})`; }, () => { const k = d.int(2, 5); return fill(`root(${k * k})`, k); }],
    [() => `abs(-${v})`, () => `${2 * v}sin(deg(30))`, () => `${v}tan(deg(45))`, () => fill('comb(4,2)', 6), () => fill('perm(3,2)', 6)],
    [() => (v < 8 ? `log(2,${2 ** v})` : fill('log(3,9)', 2)), () => `${v * v}^(frac(1,2))`, () => `int(0,1,${2 * v}x)`, () => `${2 * v}sin(frac(pi,6))`, () => fill('8^(frac(2,3))', 4)],
    [() => `ln(e^${v})`, () => `${v + 1}+i^2`, () => `int(0,${v},1)`, () => `-${v}cos(pi)`, () => `lim(x,0,frac(sin(${v}x),x))`],
  ];
  return d.pick(forms[grade - 1])();
}

const DEEP: string[][] = [
  ['-5', '-frac(1,2)', '-2^2', '(-3)^2', '2^3', '0', 'frac(7,2)', '(-2)^3', '-1.5', '6'],
  ['root(5)', '2', '3', 'root(11)', '2root(3)', '4', 'root(2)', '1', 'root(29)', '3root(2)', '5', 'frac(root(2),2)'],
  ['sin(deg(30))', 'cos(deg(30))', 'tan(deg(60))', '0', 'cos(deg(120))', 'tan(deg(45))', 'abs(-3)', 'comb(4,2)', '-1', 'root(6)'],
  ['log(2,8)', 'log(3,3)', '4^(frac(1,2))', '2^(-1)', 'log(10,1)', 'log(2,30)', '27^(frac(2,3))', 'log(2,frac(1,2))', 'root(2)', '2^3'],
  ['e', 'pi', 'ln(e)', 'e^2', 'ln(1)', 'frac(1,e)', 'root(3)', 'ln(frac(1,e))', 'e^0+1', 'frac(pi,2)', '6'],
];
const PARTS = ['frac(1,2)', 'frac(1,3)', 'frac(2,3)', 'frac(1,4)', 'frac(3,4)', 'frac(1,5)', 'frac(2,5)', 'frac(4,5)', '0.3', '0.6', '0.45', '0.9', '0.7', '0.15', 'pct(35)', 'pct(55)', 'pct(85)'];
/** Four things of different worth, from the least to the greatest. */
export function ranked(d: Dice, grade: number): string[] {
  const four = (lo: number, hi: number, gap = 1): number[] => { for (;;) { const l = [0, 0, 0, 0].map(() => d.int(lo, hi)).sort((a, b) => a - b); if (l.every((v, i) => !i || v - l[i - 1] >= gap)) return l; } };
  const some = (pool: string[], gap: number): string[] => { for (;;) { const l = d.shuffle(pool).slice(0, 4).sort((a, b) => value(a) - value(b)); if (l.every((v, i) => !i || value(v) - value(l[i - 1]) > gap)) return l; } };
  if (grade === 1) return four(1, 19).map(String);
  if (grade === 2) return four(12, 98, 3).map(String);
  if (grade === 3 && d.chance(0.5)) { const q = d.pick([7, 9, 11]); return four(1, q - 1).map((v) => `frac(${v},${q})`); }
  if (grade === 3) return four(2, 39).map((v) => num(v / 10));
  if (grade === 4) return four(11, 99, 3).map((v) => num(v / 100));
  if (grade < 7) return some(PARTS, 0.045);
  if (grade === 7) return four(-12, 9, 2).map(String);
  return some(DEEP[grade - 8], 0.05);
}

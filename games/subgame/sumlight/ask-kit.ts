// What every question is made of: its lines, its answers, the way to the right one and what the checking program has to
// prove. The questions themselves: asks-primary.ts, asks-lower.ts and asks-upper.ts, put together in asks.ts.
import { value, type Dice } from './maths';

/** One text in English, Japanese and Chinese. */
export type Three = [string, string, string];
/** A line of a question: a formula, or a sentence with numbers put into it. */
export type Line = { f: string; s?: undefined } | { s: string; a?: (string | number)[]; f?: undefined };
export type Fig =
  | { k: 'rect'; w: number; h: number } | { k: 'tri'; b: number; h: number } | { k: 'circle'; r: number }
  | { k: 'line'; a: number } | { k: 'right'; a: number; b: number; c: number; ask: 'a' | 'b' | 'c' };
/** What the checking program has to prove when the question is not simply a formula with a gap. */
export type Claim =
  | { solve: string; pick: 'only' | 'max' | 'min' } | { both: [string, string]; want: 'x' | 'y' } | { fig: Fig }
  | { list: number[]; want: 'mean' | 'median' } | { of: [number, number]; want: 'gcd' | 'lcm' } | { dice: number } | { speed: [number, number]; want: 'way' | 'time' }
  | { line: [number, number, number, number] } | { polygon: number } | { least: string } | { count: string } | { cosine: [number, number, number] } | { terms: number[]; at: number } | { square: [number, number] };
export interface Ask { kind: string; lines: Line[]; opts: string[]; right: number; why: string[]; env?: Record<string, number>; claim?: Claim; fig?: Fig }
export type Made = Omit<Ask, 'kind'>;

export const SAY: Record<string, Three> = {
  area: ['How large is the area?', '面積はいくつ？', '面积是多少？'],
  areaPi: ['How large is the area? (Take 3.14 for π)', '面積はいくつ？（円周率は 3.14）', '面积是多少？（π 取 3.14）'],
  angle: ['How many degrees has the angle marked “?”', '「？」の角は何度？', '标着“？”的角是多少度？'],
  side: ['How long is the side marked “?”', '「？」の辺の長さは？', '标着“？”的边有多长？'],
  solveX: ['Which x is right?', 'x はいくつ？', 'x 等于几？'],
  larger: ['The larger of the two solutions?', '2つの解のうち、大きいほうは？', '两个解中较大的是？'],
  smaller: ['The smaller of the two solutions?', '2つの解のうち、小さいほうは？', '两个解中较小的是？'],
  wantX: ['Both are true. What is x?', '両方が成り立つとき、x は？', '两个式子都成立时，x 等于几？'],
  wantY: ['Both are true. What is y?', '両方が成り立つとき、y は？', '两个式子都成立时，y 等于几？'],
  gcd: ['The greatest common divisor of {0} and {1}?', '{0} と {1} の最大公約数は？', '{0} 和 {1} 的最大公因数是？'],
  lcm: ['The least common multiple of {0} and {1}?', '{0} と {1} の最小公倍数は？', '{0} 和 {1} 的最小公倍数是？'],
  mean: ['The average of these numbers?', 'この数の平均は？', '这几个数的平均数是？'],
  median: ['The median of these numbers?', 'この数の中央値は？', '这几个数的中位数是？'],
  way: ['{0} km an hour, for {1} hours. How many km?', '時速 {0} km で {1} 時間。進む道のりは何 km？', '每小时 {0} 千米，走 {1} 小时，一共多少千米？'],
  time: ['{0} km at {1} km an hour. How many hours?', '{0} km を時速 {1} km で進む。何時間かかる？', '{0} 千米的路，每小时走 {1} 千米，要几小时？'],
  when: ['x = {0}. What is this worth?', 'x = {0} のとき、式の値は？', 'x = {0} 时，式子的值是？'],
  slope: ['A line through ({0}, {1}) and ({2}, {3}). Its slope?', '2点 ({0}, {1})、({2}, {3}) を通る直線の傾きは？', '过 ({0}, {1}) 和 ({2}, {3}) 两点的直线，斜率是？'],
  polygon: ['All inner angles of a polygon with {0} corners together, in degrees?', '{0} 角形の内角の和は何度？', '{0} 边形的内角和是多少度？'],
  dice: ['Two dice. How likely is a total of {0}?', 'さいころ2個。目の和が {0} になる確率は？', '掷两个骰子，点数之和为 {0} 的概率是？'],
  least: ['The least value this can take?', 'この式の最小値は？', '这个式子的最小值是？'],
  count: ['How many whole numbers x fit?', 'あてはまる整数 x は何個？', '有几个整数 x 满足？'],
  cosine: ['Two sides are {0} and {1}, the angle between them {2}°. The square of the third side?', '2辺が {0} と {1}、その間の角が {2}°。残りの辺の2乗は？', '两边长 {0} 和 {1}，夹角 {2}°，第三边的平方是？'],
  acute: ['x is an acute angle.', 'x は鋭角。', 'x 是锐角。'],
  term: ['Always the same step. Term number {0}?', '同じきまりで続く数の列。第 {0} 項は？', '按同一规律排下去，第 {0} 项是？'],
  square: ['The square of its distance from 0?', '0 からの距離の2乗は？', '它到原点距离的平方是？'],
};

/** Puts a question together: the right answer among up to three others that are worth something else. */
export function put(d: Dice, lines: Line[], right: string | number, wrong: (string | number)[], why: string[], more: Partial<Ask> = {}): Made {
  const good = String(right), v = value(good), opts = [good], seen = [v];
  const add = (w: string | number): void => {
    const s = String(w), x = value(s);
    if (opts.length > 3 || opts.includes(s) || s.includes('NaN') || seen.some((q) => Math.abs(q - x) < 1e-6)) return;
    opts.push(s); seen.push(x);
  };
  // Slips below nought only where nought and less can come up at all.
  const deep = v < 0 || lines.some((l) => (l.f !== undefined ? /(^|[(=,])-/.test(l.f) : (l.a ?? []).some((q) => Number(q) < 0))) || /[xy]/.test(lines.map((l) => l.f ?? '').join(''));
  for (const w of wrong) if (deep || typeof w === 'string' || w >= 0) add(w);
  // Neighbours of a whole number.
  if (/^-?\d+$/.test(good)) for (const step of d.shuffle([1, -1, 2, -2]).concat(v >= 20 ? [10, -10] : [], [3, 4, 5])) if (deep || v + step >= 0) add(v + step);
  const mixed = d.shuffle(opts), told = why.filter((w) => !/^0\+|[+-]0=/.test(w));
  // Steps that only add nothing explain nothing.
  return { lines, opts: mixed, right: mixed.indexOf(good), why: told.length ? told : why, ...more };
}
/** For answers `value` cannot tell apart (complex numbers): the texts themselves have to differ. */
export function putText(d: Dice, lines: Line[], right: string, wrong: string[], why: string[], more: Partial<Ask> = {}): Made {
  const opts = d.shuffle([right, ...wrong.filter((w, i) => w !== right && wrong.indexOf(w) === i).slice(0, 3)]);
  return { lines, opts, right: opts.indexOf(right), why, ...more };
}
export const f = (s: string): Line => ({ f: s });
export const s = (id: string, ...a: (string | number)[]): Line => ({ s: id, a });

export interface Kind { id: string; grade: number; name: Three; tip: Three; make(d: Dice, level: number): Made }
/** Starts the list of one school year; every call adds a kind of question. */
export const year = (list: Kind[], grade: number) => (id: string, name: Three, tip: Three, make: Kind['make']): void => { list.push({ id, grade, name, tip, make }); };

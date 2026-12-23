// Formulas as text and as trees. A formula is written in a small language, read here into a tree, drawn by
// formula.ts and worked out by `value`. check-asks.mjs works it out a second time with a program of its own.
//
//   3+4*5=_            _ is the gap, * is the multiplication sign, : the division sign
//   frac(3,4) root(2) root(8,3) x^2 x^(n+1) abs(x) sin(deg(30)) log(2,8) ln(x) mixed(1,2,3) ratio(3,4) list(1,2)
//   pct(20) comb(5,2) perm(5,2) vec(1,2) diff(x^2) int(0,1,x) sum(1,n,k) lim(x,2,x+1) pi inf

export type Node =
  | { t: 'num' | 'var' | 'op'; s: string }
  | { t: 'gap' }
  | { t: 'row'; c: Node[] }
  | { t: 'par'; x: Node }
  | { t: 'pow'; b: Node; e: Node }
  | { t: 'call'; f: string; a: Node[] };

const cache = new Map<string, Node>();
export function read(text: string): Node {
  const known = cache.get(text);
  if (known) return known;
  let i = 0;
  const row = (): Node => {
    const c: Node[] = [];
    for (;;) {
      while (text[i] === ' ') i++;
      const ch = text[i];
      if (ch === undefined || ch === ',' || ch === ')') return c.length === 1 ? c[0] : { t: 'row', c };
      if (ch === '^') { i++; c.push({ t: 'pow', b: c.pop()!, e: atom(true) }); } else c.push(atom());
    }
  };
  /** An exponent in brackets is shown without them. */
  const atom = (bare = false): Node => {
    const rest = text.slice(i), num = /^\d+(\.\d+)?/.exec(rest), name = /^(frac|root|abs|sin|cos|tan|deg|log|ln|mixed|ratio|list|pct|comb|perm|vec|diff|int|sum|lim|pi|inf)/.exec(rest);
    if (num) { i += num[0].length; return { t: 'num', s: num[0] }; }
    if (name) {
      i += name[0].length;
      if (text[i] !== '(') return { t: 'var', s: name[0] };
      const a: Node[] = [];
      do { i++; a.push(row()); } while (text[i] === ',');
      i++;
      return { t: 'call', f: name[0], a };
    }
    const ch = text[i++];
    if (ch === '(') { const x = row(); i++; return bare ? x : { t: 'par', x }; }
    if (ch === '_') return { t: 'gap' };
    return /[a-zA-Z]/.test(ch) ? { t: 'var', s: ch } : { t: 'op', s: ch };
  };
  const tree = row();
  if (i < text.length) throw new Error('cannot read ' + text);
  cache.set(text, tree);
  if (cache.size > 900) cache.delete(cache.keys().next().value!);
  return tree;
}

const ABOUT: Record<string, number> = { x: 1.37, a: 2.21, b: 0.83, n: 3.7, y: 0.61 };
/** The number a formula stands for, letters taken at fixed odd places; NaN for what is not a number. */
export function value(node: Node | string): number {
  const n = typeof node === 'string' ? read(node) : node;
  if (n.t === 'num') return Number(n.s);
  if (n.t === 'var') return n.s === 'pi' ? Math.PI : n.s === 'e' ? Math.E : ABOUT[n.s] ?? NaN;
  if (n.t === 'par') return value(n.x);
  if (n.t === 'pow') return Math.pow(value(n.b), value(n.e));
  if (n.t === 'call') {
    const [p, q, r] = n.a.map(value);
    switch (n.f) {
      case 'frac': case 'ratio': return p / q;
      case 'mixed': return p + q / r;
      case 'root': return q ? Math.pow(p, 1 / q) : Math.sqrt(p);
      case 'abs': return Math.abs(p);
      case 'pct': return p / 100;
      case 'deg': return (p * Math.PI) / 180;
      case 'sin': return Math.sin(p);
      case 'cos': return Math.cos(p);
      case 'tan': return Math.tan(p);
      case 'ln': return Math.log(p);
      case 'log': return Math.log(q) / Math.log(p);
      case 'comb': return choose(p, q);
      case 'perm': { let v = 1; for (let k = 0; k < q; k++) v *= p - k; return v; }
      default: return NaN;
    }
  }
  if (n.t !== 'row') return NaN;
  // Terms joined by plus and minus, factors by signs or by standing side by side.
  let sum = 0, sign = 1, product: number | null = null, divide = false;
  for (const c of n.c) {
    if (c.t === 'op') {
      if (c.s === '+' || c.s === '-') {
        if (product !== null) { sum += sign * product; sign = 1; }
        product = null;
        if (c.s === '-') sign = -sign;
      } else if (c.s === ':') divide = true; else if (c.s !== '*') return NaN;
    } else {
      const v = value(c);
      product = product === null ? v : divide ? product / v : product * v;
      divide = false;
    }
  }
  return product === null ? NaN : sum + sign * product;
}

export function choose(n: number, k: number): number { let v = 1; for (let i = 1; i <= k; i++) v = (v * (n - k + i)) / i; return Math.round(v); }
export const gcd = (a: number, b: number): number => (b ? gcd(b, a % b) : Math.abs(a));
export const lcm = (a: number, b: number): number => (a * b) / gcd(a, b);
/** A number as it is written: no tails like 0.30000000000000004. */
export const num = (v: number): string => String(Math.round(v * 1e6) / 1e6);
/** A negative number between other signs stands in brackets. */
export const br = (v: number): string => (v < 0 ? `(${num(v)})` : num(v));
/** A fraction in lowest terms, or a whole number. */
export function fr(p: number, q: number): string {
  if (q < 0) { p = -p; q = -q; }
  const g = gcd(p, q) || 1;
  p /= g; q /= g;
  return q === 1 ? String(p) : `${p < 0 ? '-' : ''}frac(${Math.abs(p)},${q})`;
}
/** A sum of terms, for example poly([1, -5, 6]) → x^2-5x+6. */
export function poly(c: number[], x = 'x'): string {
  let out = '';
  c.forEach((v, i) => {
    const p = c.length - 1 - i;
    if (!v) return;
    const size = Math.abs(v), letter = p === 0 ? '' : p === 1 ? x : `${x}^${p}`;
    out += (v < 0 ? '-' : out ? '+' : '') + (size === 1 && p ? '' : num(size)) + letter;
  });
  return out || '0';
}

export interface Dice { next(): number; int(a: number, b: number): number; pick<T>(l: readonly T[]): T; shuffle<T>(l: readonly T[]): T[]; chance(p: number): boolean }
/** Random numbers from a seed, so that a saved dungeon is the same one again. */
export function dice(seed: number): Dice {
  let s = seed >>> 0;
  const next = (): number => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), s | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const int = (a: number, b: number): number => a + Math.floor(next() * (b - a + 1));
  return {
    next, int, chance: (p) => next() < p, pick: (l) => l[int(0, l.length - 1)],
    shuffle: (l) => { const c = [...l]; for (let i = c.length - 1; i > 0; i--) { const j = int(0, i); [c[i], c[j]] = [c[j], c[i]]; } return c; },
  };
}

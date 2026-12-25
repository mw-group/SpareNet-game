#!/usr/bin/env node
// Work out every kind of question again with a program of its own (another reader, complex numbers, numeric derivatives
// and integrals): the right answer must be true, every other answer false, every line of the explanation true.
//
//   node games/subgame/sumlight/check-asks.mjs [questions per kind and level]

import { registerHooks } from 'node:module';

registerHooks({ resolve: (name, context, next) => next(/^\.\/[\w-]+$/.test(name) ? name + '.ts' : name, context) });
const { KINDS, ask, dressed, ranked } = await import('./asks.ts');
const { SAY } = await import('./ask-kit.ts');
const { dice } = await import('./maths.ts');
(await import('./tables.ts')).learn((await import('./content/tables.ts')).default);
const rounds = Number(process.argv[2] ?? 400);

// ───────── a second reader: recursive descent straight to complex numbers ─────────

const C = (r, i = 0) => [r, i];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const div = (a, b) => { const n = b[0] ** 2 + b[1] ** 2; return [(a[0] * b[0] + a[1] * b[1]) / n, (a[1] * b[0] - a[0] * b[1]) / n]; };
const real = (a) => { if (Math.abs(a[1]) > 1e-7) throw new Error('not real'); return a[0]; };
const pow = (a, b) => {
  const n = real(b);
  if (Number.isInteger(n)) { let v = C(1); for (let i = 0; i < Math.abs(n); i++) v = mul(v, a); return n < 0 ? div(C(1), v) : v; }
  return C(real(a) ** n);
};
/** Splits "a,b,c" at the commas that are not inside brackets. */
const parts = (t) => { const out = ['']; let deep = 0; for (const c of t) { if (c === '(') deep++; if (c === ')') deep--; if (c === ',' && !deep) out.push(''); else out[out.length - 1] += c; } return out; };
const NAMES = ['frac', 'root', 'abs', 'sin', 'cos', 'tan', 'deg', 'log', 'ln', 'mixed', 'ratio', 'pct', 'comb', 'perm', 'vec', 'diff', 'int', 'sum', 'lim'];

function work(text, env) {
  let i = 0;
  const inside = () => { let deep = 1; const from = ++i; while (deep) { if (text[i] === '(') deep++; if (text[i] === ')') deep--; i++; } return text.slice(from, i - 1); };
  const sums = () => { let v = products(); while (text[i] === '+' || text[i] === '-') { const op = text[i++]; v = (op === '+' ? add : sub)(v, products()); } return v; };
  const products = () => {
    let v = signed();
    for (;;) {
      if (text[i] === '*') { i++; v = mul(v, signed()); } else if (text[i] === ':') { i++; v = div(v, signed()); } else if (text[i] === '·') { i++; const w = power(); v = C(v.v[0] * w.v[0] + v.v[1] * w.v[1]); } else if (i < text.length && /[a-z(]/.test(text[i])) v = mul(v, power()); else return v;
    }
  };
  // A sign in front binds weaker than a power: -2^2 is -4.
  const signed = () => (text[i] === '-' ? (i++, sub(C(0), power())) : power());
  const power = () => { const b = one(); if (text[i] !== '^') return b; i++; return pow(b, one()); };
  const one = () => {
    const number = /^\d+(\.\d+)?/.exec(text.slice(i));
    if (number) { i += number[0].length; return C(Number(number[0])); }
    if (text[i] === '(') return work(inside(), env);
    if (text.startsWith('pi', i)) { i += 2; return C(Math.PI); }
    const name = NAMES.find((n) => text.startsWith(n + '(', i));
    if (name) { i += name.length; return call(name, parts(inside()), env); }
    const c = text[i++];
    if (c === 'e') return C(Math.E);
    if (c === 'i') return C(0, 1);
    if (env && c in env) return C(env[c]);
    throw new Error(`cannot read "${text}" at ${i}`);
  };
  const v = sums();
  if (i < text.length) throw new Error(`"${text}" stops at ${i}`);
  return v;
}
const num = (t, env) => real(work(t, env));
function call(name, a, env) {
  const at = (k) => num(a[k], env);
  switch (name) {
    case 'frac': case 'ratio': return div(work(a[0], env), work(a[1], env));
    case 'mixed': return C(at(0) + at(1) / at(2));
    case 'root': return C(at(0) ** (1 / (a[1] ? at(1) : 2)));
    case 'abs': return C(Math.hypot(...work(a[0], env)));
    case 'sin': case 'cos': case 'tan': return C(Math[name](at(0)));
    case 'deg': return C((at(0) / 180) * Math.PI);
    case 'log': return C(Math.log(at(1)) / Math.log(at(0)));
    case 'ln': return C(Math.log(at(0)));
    case 'pct': return C(at(0) * 0.01);
    case 'comb': case 'perm': { // counted one by one
      const n = at(0), k = at(1); let c = 0;
      const go = (left, from, used) => { if (!left) { c++; return; } for (let j = name === 'comb' ? from : 0; j < n; j++) if (!used.includes(j)) go(left - 1, j + 1, [...used, j]); };
      go(k, 0, []); return C(c);
    }
    case 'vec': return Object.assign([NaN, NaN], { v: [at(0), at(1)] });
    case 'diff': { const h = 1e-3, x = env.x, g = (d) => num(a[0], { ...env, x: x + d }); return C((8 * (g(h) - g(-h)) - (g(2 * h) - g(-2 * h))) / (12 * h)); }
    case 'int': { const lo = at(0), hi = at(1), n = 200; let v = 0; for (let j = 0; j <= n; j++) v += num(a[2], { ...env, x: lo + ((hi - lo) * j) / n }) * (j === 0 || j === n ? 1 : j % 2 ? 4 : 2); return C((v * (hi - lo)) / n / 3); }
    case 'sum': { const to = a[1] === 'inf' ? 120 : at(1); let v = 0; for (let k = at(0); k <= to; k++) v += num(a[2], { ...env, k }); return C(v); }
    case 'lim': { const g = (x) => num(a[2], { ...env, x }); return a[1] === 'inf' ? C(2 * g(2e6) - g(1e6)) : C((g(1e-5) + g(-1e-5)) / 2); }
    default: throw new Error(name);
  }
}

const close = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) <= 2e-5 * Math.max(1, Math.hypot(...a));
/** Is the statement true? With letters: at several places. */
function holds(text, env) {
  const m = /^(.*?)([=<>])(.*)$/.exec(text);
  if (!m) throw new Error('no statement: ' + text);
  const places = env ? [env] : /[xy]/.test(text) ? [0.37, 1.21, 1.9, 2.63].map((x) => ({ x })) : [{}];
  return places.every((e) => { const a = work(m[1], e), b = work(m[3], e); return m[2] === '=' ? close(a, b) : m[2] === '<' ? real(a) < real(b) - 1e-9 : real(a) > real(b) + 1e-9; });
}

/** The true answer of a question that is more than a formula with a gap, found by trying or measuring. */
function truth(c, option) {
  const v = num(option, {});
  const same = (x) => Math.abs(v - x) < 1e-6;
  if (c.solve) {
    const roots = []; // whole numbers and halves are enough: the equations are made that way; the degree limits their number
    for (let x = -60; x <= 60; x += 0.5) if (holds(c.solve, { x })) roots.push(x);
    if (c.solve.includes('^2') ? roots.length !== 2 : roots.length !== 1) throw new Error('roots of ' + c.solve + ': ' + roots);
    return same(c.pick === 'max' ? Math.max(...roots) : c.pick === 'min' ? Math.min(...roots) : roots[0]);
  }
  if (c.both) { const hit = []; for (let x = -12; x <= 12; x++) for (let y = -12; y <= 12; y++) if (c.both.every((t) => holds(t, { x, y }))) hit.push({ x, y }); if (hit.length !== 1) throw new Error('system'); return same(hit[0][c.want]); }
  if (c.fig) {
    const g = c.fig, shoelace = (p) => Math.abs(p.reduce((t, [x, y], i) => { const [u, w] = p[(i + 1) % p.length]; return t + x * w - u * y; }, 0)) / 2;
    if (g.k === 'rect') return same(shoelace([[0, 0], [g.w, 0], [g.w, g.h], [0, g.h]]));
    if (g.k === 'tri') return same(shoelace([[0, 0], [g.b, 0], [g.b * 0.3, g.h]]));
    if (g.k === 'circle') return Math.abs(v - Math.PI * g.r ** 2) < 0.0006 * v + 1e-9;
    if (g.k === 'line') return same(180 - g.a);
    if (Math.abs(Math.hypot(g.a, g.b) - g.c) > 1e-9) throw new Error('not a right triangle');
    return same(g[g.ask]);
  }
  if (c.list) { const l = [...c.list].sort((a, b) => a - b), h = l.length / 2; return same(c.want === 'mean' ? l.reduce((a, b) => a + b) / l.length : (l[Math.ceil(h) - 1] + l[Math.floor(h)]) / 2); }
  if (c.of) { const [a, b] = c.of; let g = 0, m = 0; for (let k = 1; k <= Math.min(a, b); k++) if (a % k === 0 && b % k === 0) g = k; for (let k = 1; !m; k++) if (k % a === 0 && k % b === 0) m = k; return same(c.want === 'gcd' ? g : m); }
  if (c.dice) { let n = 0; for (let a = 1; a < 7; a++) for (let b = 1; b < 7; b++) n += a + b === c.dice; return same(n / 36); }
  if (c.speed) return same(c.want === 'way' ? c.speed[0] * c.speed[1] : c.speed[0] / c.speed[1]);
  if (c.line) { const [a, b, x, y] = c.line; return same((y - b) / (x - a)); }
  if (c.polygon) { const n = c.polygon, p = [...Array(n).keys()].map((k) => [Math.cos((2 * Math.PI * k) / n), Math.sin((2 * Math.PI * k) / n)]); let t = 0; p.forEach((q, k) => { const a = p[(k + 1) % n], b = p[(k + n - 1) % n], u = [a[0] - q[0], a[1] - q[1]], w = [b[0] - q[0], b[1] - q[1]]; t += Math.acos((u[0] * w[0] + u[1] * w[1]) / Math.hypot(...u) / Math.hypot(...w)); }); return same(Math.round((t * 180) / Math.PI)); }
  if (c.least) { let m = Infinity; for (let x = -20; x <= 20; x += 0.25) m = Math.min(m, num(c.least, { x })); return same(m); }
  if (c.count) { let n = 0; for (let x = -40; x <= 40; x++) n += holds(c.count, { x }); return same(n); }
  if (c.cosine) { const [a, b, t] = c.cosine, r = (t * Math.PI) / 180; return Math.abs(v - (a - b * Math.cos(r)) ** 2 - (b * Math.sin(r)) ** 2) < 1e-6; }
  if (c.terms) { const [a, b, x] = c.terms, plus = b - a === x - b; let t = a; for (let k = 1; k < c.at; k++) t = plus ? t + b - a : (t * b) / a; return same(t); }
  if (c.square) return same(c.square[0] ** 2 + c.square[1] ** 2);
  throw new Error('no truth for ' + JSON.stringify(c));
}

// ───────── run ─────────

let made = 0, lines = 0, faults = 0;
const variety = {}, shown = {};
for (const kind of KINDS) {
  const seen = new Set();
  for (let level = 1; level <= 3; level++) for (let k = 0; k < rounds; k++) {
    const seed = level * 100003 + k * 7919 + kind.id.length * 31;
    let q, at = '';
    const wrong = (why) => { faults++; shown[kind.id] = (shown[kind.id] ?? 0) + 1; if (shown[kind.id] < 3) console.log(`✗ ${kind.id} level ${level} seed ${seed}: ${why}\n   ${JSON.stringify(q)}`); };
    try {
      q = ask(kind.id, level, seed); made++;
      seen.add(JSON.stringify(q.lines) + JSON.stringify(q.fig ?? 0));
      const need = kind.id === 'larger' ? 3 : 4;
      if (q.opts.length !== need || new Set(q.opts).size !== need || q.right < 0) wrong('answers');
      if (!q.why.length || q.why.some((w) => w.includes('_'))) wrong('no way');
      const gap = q.lines.find((l) => l.f?.includes('_'))?.f;
      if (q.claim) q.opts.forEach((o, i) => { if (truth(q.claim, o) !== (i === q.right)) wrong('answer ' + o); });
      else if (!gap) {
        const when = q.lines.find((l) => l.s === 'when'), formula = q.lines.find((l) => l.f).f;
        q.opts.forEach((o, i) => { if (close(work(formula, { x: Number(when.a[0]) }), work(o, {})) !== (i === q.right)) wrong('answer ' + o); });
      } else {
        // Facts given on other lines, for example y = 2x + 1 and x = 3, must be true too.
        q.lines.forEach((l) => { if (l.f && !l.f.includes('_') && /[=<>]/.test(l.f) && !holds(l.f, q.env)) wrong('given ' + l.f); });
        q.opts.forEach((o, i) => { const full = gap.replaceAll('_', /^[<=>]$/.test(o) ? o : `(${o})`); at = full; if (holds(full, q.env) !== (i === q.right)) wrong('answer ' + o); });
      }
      for (const w of q.why) if (/[=<>]/.test(w)) { at = w; lines++; if (!holds(w, q.env)) wrong('line ' + w); }
      for (const l of q.lines) if (l.s && (!SAY[l.s] || SAY[l.s].some((t) => (t.match(/\{\d\}/g) ?? []).length !== (l.a?.length ?? 0)))) wrong('sentence ' + l.s);
      const written = [...q.lines.map((l) => l.f ?? ''), ...q.opts, ...q.why].join(' ');
      if (/--|\+-|\+\+|NaN|undefined|Infinity|(^|[^\d.])0\d/.test(written)) wrong('odd writing');
    } catch (e) { wrong(`${e.message} at ${at}`); }
  }
  variety[kind.id] = seen.size;
}
for (let grade = 1; grade <= 12; grade++) for (let k = 0; k < rounds; k++) {
  const d = dice(k * 104729 + grade), v = d.int(2, 20), t = dressed(d, grade, v), four = ranked(d, grade), w = four.map((x) => num(x, {}));
  if (Math.abs(num(t, {}) - v) > 1e-4 || /--|\+-|(^|[^\d.])0\d|\+0$/.test(t)) { faults++; console.log(`✗ year ${grade}: ${t} is not ${v}`); }
  if (w.some((x, i) => i && x - w[i - 1] < 0.009)) { faults++; console.log(`✗ year ${grade}: order ${four}`); }
}
const few = Object.entries(variety).filter(([, n]) => n < 12);
console.log(`${KINDS.length} kinds, ${made} questions, ${lines} lines of explanation, ${faults} faults`);
console.log('kinds per year: ' + [...Array(12).keys()].map((g) => KINDS.filter((k) => k.grade === g + 1).length).join(' '));
if (few.length) console.log('few different questions: ' + few.map(([k, n]) => `${k} ${n}`).join(', '));
process.exit(faults ? 1 : 0);

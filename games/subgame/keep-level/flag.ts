// Keep Level: the rules, without pictures. Metres and seconds. x runs from the halfway line (0) to the goal line (52),
// z is the depth seen from the eye, which hangs six metres behind the touchline. Every x is the part of a body that is nearest to the goal.
export type Kind = 'through' | 'long' | 'step' | 'two' | 'counter' | 'dummy';
export type Sky = 'day' | 'rain' | 'night' | 'dusk';
export interface Match { n: number; need: number; near: number; fast: number; kinds: [Kind, number][]; sky: Sky; ground: number }
export const EYE = 6, GOAL = 52, SPEED = 7, WINDOW = 1.2, RATE = 30;
const m = (need: number, near: number, fast: number, sky: Sky, ground: number, ...k: (Kind | number)[]): Omit<Match, 'n'> => ({ need, near, fast, sky, ground, kinds: k.reduce<[Kind, number][]>((l, v, i) => { if (i % 2 === 0) l.push([v as Kind, k[i + 1] as number]); return l; }, []) });
export const MATCHES: Match[] = [
  m(8, 0.95, 2.9, 'day', 0, 'through', 8, 'long', 4), m(8, 0.9, 3.1, 'day', 0, 'through', 7, 'long', 5), m(8, 0.85, 3.3, 'day', 1, 'through', 6, 'long', 6), m(9, 0.81, 3.5, 'rain', 1, 'through', 6, 'long', 6),
  m(9, 0.76, 3.7, 'day', 2, 'step', 5, 'through', 4, 'long', 3), m(9, 0.71, 3.9, 'night', 2, 'step', 5, 'long', 4, 'through', 3), m(9, 0.66, 4.1, 'day', 3, 'long', 5, 'step', 4, 'through', 3), m(9, 0.62, 4.3, 'day', 3, 'step', 5, 'through', 4, 'long', 3),
  m(9, 0.57, 4.5, 'day', 3, 'two', 5, 'step', 4, 'through', 3), m(9, 0.52, 4.7, 'dusk', 3, 'long', 5, 'through', 4, 'step', 3), m(9, 0.47, 4.9, 'day', 4, 'two', 5, 'counter', 4, 'step', 3), m(9, 0.43, 5.1, 'rain', 4, 'counter', 6, 'long', 3, 'step', 3),
  m(10, 0.38, 5.3, 'day', 4, 'counter', 5, 'step', 4, 'long', 3), m(10, 0.33, 5.5, 'night', 4, 'dummy', 5, 'two', 4, 'counter', 3), m(10, 0.28, 5.7, 'dusk', 4, 'counter', 5, 'dummy', 4, 'step', 3), m(10, 0.24, 5.9, 'night', 4, 'two', 5, 'counter', 4, 'dummy', 3),
].map((x, n) => ({ n, ...x }));

export type Role = 'target' | 'mate' | 'fake' | 'passer' | 'back' | 'keeper';
/** One man: his place in every thirtieth of a second. */
export interface Man { role: Role; z: number; x: Float32Array }
export interface Attack {
  kind: Kind; men: Man[]; kick: number; end: number; gap: number; offside: boolean;
  /** A throw-in: nobody is offside from it. */ thrown: boolean;
  /** The keeper has run out past his back. */ out: boolean;
  /** The forward starts near the halfway line. */ half: boolean;
  /** The one who gives the ball to the passer, and when. */ from: { x: number; z: number; t: number };
  /** When the passer shows what is coming. */ tell: number;
}
export type Rnd = () => number;
export const place = (a: Man, t: number): number => { const q = Math.max(0, Math.min(a.x.length - 1.001, t * RATE)), i = Math.floor(q); return a.x[i] + (a.x[i + 1] - a.x[i]) * (q - i); };
export const pace = (a: Man, t: number): number => (place(a, t + 0.04) - place(a, t - 0.04)) / 0.08;
/** The line that counts: the second-last defender (the keeper is one of them), never this side of halfway. */
export function lineAt(a: Attack, t: number): number { let p = -99, q = -99; for (const o of a.men) if (o.role === 'back' || o.role === 'keeper') { const x = place(o, t); if (x > p) { q = p; p = x; } else if (x > q) q = x; } return Math.max(0, q); }
/** The defender who makes the line; null when it is the halfway line. */
export function lineMan(a: Attack, t: number): Man | null { const l = lineAt(a, t); return a.men.find((o) => (o.role === 'back' || o.role === 'keeper') && Math.abs(place(o, t) - l) < 1e-6) ?? null; }
export const target = (a: Attack): Man => a.men.find((o) => o.role === 'target')!;
export const passer = (a: Attack): Man => a.men.find((o) => o.role === 'passer')!;
/** What an eye `me` metres along the touchline sees: how far the forward seems beyond the line (metres at his depth). */
export function seems(a: Attack, me: number, t: number): number { const f = target(a), d = lineMan(a, t), l = lineAt(a, t); return d ? place(f, t) - me - ((l - me) * f.z) / d.z : place(f, t); }

const ease = (v: number): number => { v = Math.max(0, Math.min(1, v)); return v * v * (3 - 2 * v); };
export interface Wish { kind: Kind; near: number; fast: number; /** 0 = as close as it gets, 1 = plain to see */ far: number; offside: boolean; thrown?: boolean; out?: boolean; half?: boolean; still?: boolean; seen?: boolean }
/** Makes an attack. Everything is laid out backwards from the moment of the kick. */
export function make(w: Wish, r: Rnd): Attack {
  const { kind } = w, kick = kind === 'counter' ? 4.6 + r() * 0.5 : 3.4 + r() * 1, end = kick + 2.4, N = Math.ceil((end + 0.2) * RATE) + 2, size = w.near + 1.2 * w.far ** 1.15, gap = w.offside || w.thrown ? size : -size;
  const share = { through: 0.2, long: 0.1, step: 0.5, two: 0.2, counter: 0, dummy: 0.25 }[kind], fast = w.still ? 0 : w.fast, back = kind === 'counter' ? 2.4 : -share * fast, run = back + fast, a0 = r() * 6, wave = w.still ? 0 : 0.5 + r() * 0.7;
  const LK = w.half ? 0 : kind === 'counter' ? 29 + r() * 11 : 20 + r() * 17;
  // Speeds of the line, of the forward who gets the ball, and of the rest.
  const line = (t: number): number => { if (w.still) return 0; const far = kind === 'counter' ? 2.4 + 3.4 * Math.sin(Math.PI * Math.min(1, t / (kick - 0.3))) : wave * Math.sin(t * 1.7 + a0), on = ease((t - (kick - (kind === 'step' ? 0.55 : 0.7))) / 0.35), off = ease((t - kick - 0.35) / 0.5); return far + (back - far) * on + (5 - back) * off; };
  const goes = (t: number): number => { if (w.still) return 0; const l = line(t), on = ease((t - (kick - 1)) / 0.45), off = ease((t - kick - 0.2) / 0.6); return l + (run - l) * on + (Math.max(run, 7.4) - run) * off; };
  const lay = (at: number, v: (t: number) => number): Float32Array => { const x = new Float32Array(N), k = kick * RATE, i0 = Math.floor(k); x[i0] = at - v(kick) * (kick - i0 / RATE); for (let i = i0 - 1; i >= 0; i--) x[i] = x[i + 1] - v((i + 0.5) / RATE) / RATE; for (let i = i0 + 1; i < N; i++) x[i] = Math.min(51.4, x[i - 1] + v((i - 0.5) / RATE) / RATE); return x; };
  const deep = [10.5 + r() * 1.5, 14.5 + r() * 1.5, 19 + r() * 1.6, 24 + r() * 2]; let who = Math.floor(r() * 3); if (w.out) who = 1 + Math.floor(r() * 2);
  const men: Man[] = [], real = w.half ? -3.4 - r() * 2 : LK;
  deep.forEach((z, i) => { const off = i === who ? 0 : -(0.7 + r() * 1.9), k = 0.8 + r() * 0.35, ph = r() * 6; men.push({ role: 'back', z, x: lay(real + off, i === who ? line : (t) => line(t) * (t < kick - 0.9 ? 1 : k > 1 ? 1 : k) + (w.still || t > kick - 0.8 ? 0 : 0.35 * Math.sin(t * 2.1 + ph))) }); });
  // The keeper waits before his goal, or comes out and leaves a second man behind him.
  if (w.out) { const last = (who + 2) % 4; men[last].x = lay(LK + 2.4 + r() * 1.6, line); men.push({ role: 'keeper', z: 33, x: lay(LK - 1.6 - r() * 1.4, (t) => -8 * ease((t - (kick - 1.7)) / 0.4) * (1 - ease((t - kick + 0.35) / 0.3)) + 3 * ease((t - kick - 0.4) / 0.5)) }); }
  else men.push({ role: 'keeper', z: 40, x: lay(Math.min(50, Math.max(LK + 7, 46 + r() * 3)), (t) => 0.4 * Math.sin(t * 1.3 + a0)) });
  // The forward stands at another depth than the man who makes the line: only from level is the difference true.
  const zs = [9, 12.6, 17, 21.6].filter((z) => Math.abs(z - deep[who]) > 1.4), tz = zs[Math.floor(r() * zs.length)] + r() * 0.6; men.push({ role: 'target', z: tz, x: lay(LK + gap, goes) });
  const other = zs.filter((z) => Math.abs(z - tz) > 2), oz = (other[Math.floor(r() * other.length)] ?? 26) + r() * 0.5;
  if (kind === 'two') men.push({ role: 'mate', z: oz, x: lay(LK + (r() < 0.7 ? -Math.sign(gap) : Math.sign(gap)) * (0.9 + r() * 1.5), (t) => goes(t) * (t < kick ? 1 : 0.45)) });
  else if (kind === 'dummy') men.push({ role: 'fake', z: oz, x: lay(LK + 1 + r() * 1.4, (t) => line(t) + 5.6 * ease((t - (kick - 1.9)) / 0.3) * (1 - ease((t - (kick - 1)) / 0.35)) - 1.2 * ease((t - (kick - 0.6)) / 0.3)) });
  else men.push({ role: 'mate', z: oz, x: lay((w.half ? real : LK) - 5 - r() * 4, (t) => line(t) * 0.8) });
  const pb = w.thrown ? 5 + r() * 3 : { through: 9, long: 14, step: 10, two: 9.5, counter: 8.5, dummy: 10 }[kind] + r() * 2.4, pz = w.thrown ? 6.5 : (kind === 'long' ? [19.4, 23.4] : [15.6, 18.6, 23.4]).sort((a, b) => Math.abs(b - tz) - Math.abs(a - tz))[Math.floor(r() * 2)]; men.push({ role: 'passer', z: pz, x: lay((w.half ? real : LK) - pb, kind === 'counter' ? (t) => line(t) + 0.8 * Math.sin(t) : (t) => (w.still || w.thrown ? 0 : 0.9 * (1 - ease((t - kick) / 0.3)))) });
  const p = men[men.length - 1], first = kick - 1.7;
  return { kind, men, kick, end, gap, offside: w.offside && !w.thrown, thrown: !!w.thrown, out: !!w.out, half: !!w.half, from: { x: place(p, first) - 3 - r() * 4, z: pz < 19 ? pz + 7 : pz - 7, t: first }, tell: w.seen ? 0.62 : 0.3 };
}

export interface Plan { kind: Kind; far: number; offside: boolean; thrown?: boolean; out?: boolean; half?: boolean; still?: boolean }
/** The twelve attacks of a match in order: two easy ones, then a mix, three of the hardest kind at the end, the closest one last. */
export function plan(w: Match, r: Rnd): Plan[] {
  const bag: Kind[] = []; for (const [k, c] of w.kinds) for (let i = 0; i < c; i++) bag.push(k); const main: Kind = w.kinds.some((k) => k[0] === 'counter') ? 'counter' : w.kinds[0][0], last: Kind[] = []; for (let i = 0; i < 3; i++) last.push(...bag.splice(bag.indexOf(main), 1)); for (let i = bag.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; }
  const l: Plan[] = [...bag, ...last].map((kind, i) => ({ kind, far: i < 2 ? 0.75 + r() * 0.25 : i === 11 ? r() * 0.12 : r(), offside: r() < 0.5 }));
  if (w.n === 0) { l[0] = { kind: 'through', far: 0.5, offside: false, still: true }; l[1] = { kind: 'through', far: 1, offside: true }; l[2].far = 0.8; }
  if ([3, 7, 11, 14].includes(w.n)) { const i = 4 + Math.floor(r() * 4); l[i] = { kind: l[i].kind === 'counter' ? 'counter' : 'through', far: 0.5 + r() * 0.4, offside: false, thrown: true }; } if (w.n >= 6) { const i = l.findIndex((x, j) => j > 2 && j < 9 && x.kind === 'long' && !x.thrown); if (i > 0) l[i].out = true; } if (w.n === 14 || w.n === 15) { const i = l.findIndex((x, j) => j > 1 && j < 11 && x.kind === 'counter'); if (i > 0) l[i].half = true; }
  return l;
}
export const wish = (w: Match, p: Plan, seen: Kind[]): Wish => ({ ...p, near: w.near, fast: w.fast, seen: seen.includes(p.kind) });
/** Feet or eyes: a wrong call that would also look so from where you stood was the feet's fault. */
export const feet = (a: Attack, me: number): boolean => !a.thrown && (seems(a, me, a.kick) > 0) !== a.offside;
export const rounds = (seed: number): Rnd => () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return ((seed ^ (seed >>> 15)) >>> 0) / 4294967296; };

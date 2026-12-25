// The rules of Just the Brooms: how a stone slows down and bends, what sweeping does to it, stones that touch, who scores;
// the captains who choose the shots and the sweepers who read the weight. No pictures, no engine. Metres and seconds.

/** The stone leaves the hand at x = 0 on the middle line; the centre of the rings lies at TEE. */
export const TEE = 28.35, HALF = 2.2, RING = 1.83, HOG = TEE - 6.4, BACK = TEE + RING, R = 0.2;
export const DRAG = 0.091, BEND = 0.0037, FARTHER = 0.16, STRAIGHT = 0.45, BREATH = 9, DT = 0.05, KEEP = 0.95;
export type Team = 0 | 1;
export interface Stone { x: number; y: number; vx: number; vy: number; team: Team; spin: number; /** Taken off the ice. */ off: boolean; hit: boolean }
export const speed = (s: Stone): number => Math.hypot(s.vx, s.vy);
export const dice = (seed: number) => (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
export const bell = (r: () => number): number => { const u = Math.max(1e-9, r()); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2832 * r()); };
const copy = (l: Stone[]): Stone[] => l.map((s) => ({ ...s }));

/** One step of time for all stones; `sweep` 0 to 1 works on `run` until it touches another. Tells who touched whom. */
export function tick(l: Stone[], run: Stone | null, sweep: number, dt = DT, touch?: (a: Stone, b: Stone, hard: number) => void): boolean {
  let moving = false;
  for (const s of l) {
    if (s.off) continue; const v = Math.hypot(s.vx, s.vy); if (v <= 0) continue; const w = s === run && !s.hit ? sweep : 0, n = v - DRAG * (1 - FARTHER * w) * dt; if (n <= 0) { s.vx = s.vy = 0; continue; }
    const g = s.hit ? 0 : BEND * s.spin * (1 - STRAIGHT * w) * dt, ux = s.vx / v, uy = s.vy / v; s.vx = ux * n - uy * g; s.vy = uy * n + ux * g; s.x += s.vx * dt; s.y += s.vy * dt; moving = true;
    if (Math.abs(s.y) > HALF - R || s.x > BACK + R || s.x < -1) { s.off = true; s.vx = s.vy = 0; }
  }
  if (!moving) return false;
  for (let i = 0; i < l.length; i++) { const a = l[i]; if (a.off) continue; for (let j = i + 1; j < l.length; j++) { const b = l[j]; if (b.off) continue; const dx = b.x - a.x, dy = b.y - a.y, q = dx * dx + dy * dy; if (q >= 4 * R * R || q === 0) continue; const d = Math.sqrt(q), nx = dx / d, ny = dy / d, along = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny, push = (2 * R - d) / 2 + 0.0005; a.x -= nx * push; a.y -= ny * push; b.x += nx * push; b.y += ny * push; if (along <= 0) continue; const k = (along * (1 + KEEP)) / 2; a.vx -= k * nx; a.vy -= k * ny; b.vx += k * nx; b.vy += k * ny; a.hit = b.hit = true; touch?.(a, b, along); } }
  return true;
}
/** A stone that stops short of the line is taken away. */
export function tidy(l: Stone[]): void { for (const s of l) if (!s.off && s.x < HOG) s.off = true; }
/** Lets everything come to rest; `plan(t)` is the sweeping of the running stone. Changes the stones given. */
export function rest(l: Stone[], run: Stone | null, plan?: (t: number) => number, dt = 0.1): Stone[] { let t = 0; while (t < 60 && tick(l, run, plan && run && !run.hit ? plan(t) : 0, dt)) t += dt; tidy(l); return l; }

export const far = (s: Stone): number => Math.hypot(s.x - TEE, s.y);
/** Points of an end: which team, how many. */
export function count(l: Stone[]): { team: Team; n: number } | null {
  const near = l.filter((s) => !s.off && far(s) < RING + R).sort((a, b) => far(a) - far(b)); if (!near.length) return null; const team = near[0].team; let n = 0; for (const s of near) { if (s.team !== team) break; n++; } return { team, n };
}

// ───────── Shots ─────────
/** 0 into the rings, 1 take out, 2 guard, 3 around, 4 tap. */
export type Call = 0 | 1 | 2 | 3 | 4;
export interface Shot { call: Call; /** Where the stone (or the hit) should be. */ x: number; y: number; spin: 1 | -1; v: number; a: number; /** The stone meant, by number. */ aim: number }
const reach = (d: number): number => Math.sqrt(2 * DRAG * d);
/** Speed and direction for a stone that would be `more` metres past the point if nothing were in the way. */
export function aimed(call: Call, x: number, y: number, spin: 1 | -1, more: number, aim = -1): Shot { const v = reach(x + more), e2 = Math.max(0.0001, v * v - 2 * DRAG * x), side = ((BEND * spin) / (DRAG * DRAG)) * ((v * v - e2) / 4 - (e2 / 4) * Math.log((v * v) / e2)); return { call, x, y, spin, v, a: Math.atan2(y - side, x), aim }; }
/** Leaves the hand; `len` metres too long and `dir` radians beside. */
export function release(s: Shot, team: Team, len = 0, dir = 0): Stone { const v = Math.max(1.6, Math.sqrt(Math.max(0.1, s.v * s.v + 2 * DRAG * len))), a = s.a + dir; return { x: 0, y: 0, vx: v * Math.cos(a), vy: v * Math.sin(a), team, spin: s.spin, off: false, hit: false }; }
export const SHORT = 0.7;
/** How far beside: grows a little with the weight error of the team. */
export const beside = (err: number): number => 0.0078 * Math.sqrt(err / 1.3);

export interface Style { calls: Call[]; guardFirst?: boolean; blank?: boolean; hits?: number }
export function worth(l: Stone[], team: Team, left: number, hammer: boolean, st: Style): number {
  const c = count(l); let v = c ? (c.team === team ? c.n : -c.n) : 0; if (left === 0) { if (st.blank && hammer && v === 0) return 0.9; if (hammer && v === 1) return 0.85; return v; }
  v *= 0.75; for (const s of l) { if (s.off) continue; const d = far(s), me = s.team === team ? 1 : -1; if (d < RING + R) v += me * 0.3 * (1 - d / 2.4); else if (s.x < TEE && Math.abs(s.y) < 0.7) v += 0.12 * me; } return v;
}
/** The captain throws every idea three times in the head and takes the best. */
export function captain(l: Stone[], team: Team, left: number, hammer: boolean, err: number, st: Style, rnd: () => number): Shot {
  const on = l.filter((s) => !s.off), all: Shot[] = [], can = (c: Call): boolean => st.calls.includes(c); if (st.guardFirst && can(2) && on.length < 2 && left > 4) return aimed(2, TEE - 3.1, rnd() * 0.5 - 0.25, rnd() < 0.5 ? 1 : -1, 0);
  for (const spin of [1, -1] as const) {
    for (const [x, y] of [[-0.35, 0], [-0.2, 0.75 * spin]]) all.push(aimed(0, TEE + x, y, spin, -SHORT)); if (can(2)) { const mine = on.filter((s) => s.team === team && far(s) < RING).sort((a, b) => far(a) - far(b))[0]; if (mine && left > 0) all.push(aimed(2, TEE - 3.1, mine.y, spin, -0.2)); }
    l.forEach((s, i) => { if (s.off) return; if (can(1) && s.team !== team) all.push(aimed(1, s.x - 2 * R, s.y, spin, 14, i)); if (can(3) && s.x < TEE - RING && Math.abs(s.y) < 1.2) all.push(aimed(3, TEE - 0.1, s.y * 0.7, spin, -SHORT, i)); if (can(4) && far(s) < RING + 0.3) all.push(aimed(4, s.x - 2 * R, s.y, spin, 0.75 - SHORT, i)); });
  }
  let best = all[0], most = -1e9; const noise = [[-0.45, -0.9], [0, 0.1], [0.5, 0.8]].map(([a, b]) => [a * err + SHORT * 0.8, b * beside(err)]);
  for (const s of all) { let v = 0; for (const [len, dir] of noise) { const q = copy(l), r = release(s, team, s.call === 1 ? len * 0.4 : len, dir); q.push(r); rest(q, r, undefined, 0.15); v += worth(q, team, left, hammer, st); } v = v / 3 + rnd() * 0.05 + (s.call === 1 ? st.hits ?? 0 : 0); if (v > most) { most = v; best = s; } } return best;
}

// ───────── Sweepers ─────────
/** Mistake in metres about where the stone will stop, judged at the release; it shrinks on the way. 9 never sweeps. */
export const EYES = [3.2, 1.9, 0.8];
export interface Sweeper { eye: number; bias: number; breath: number; on: boolean; next: number }
export const sweeper = (eye: number, rnd: () => number): Sweeper => ({ eye, bias: bell(rnd), breath: BREATH, on: false, next: 0 });
/** Asked all the time; thinks every 0.4 s. `power` is what a full stroke does. */
export function decide(w: Sweeper, t: number, l: Stone[], run: Stone, s: Shot, left: number, hammer: boolean, st: Style, power = 1): boolean {
  if (w.eye > 5 || run.hit || run.off || w.breath <= 0) return (w.on = false); if (t < w.next) return w.on; w.next = t + 0.4; const team = run.team, wrong = w.bias * w.eye * Math.max(0, (s.x - run.x) / TEE), v = speed(run), f = Math.sqrt(Math.max(0.01, v * v + 2 * DRAG * wrong)) / v;
  const guess = (secs: number): number => { const q = copy(l), r = q[l.indexOf(run)]; r.vx *= f; r.vy *= f; rest(q, r, (u) => (u < secs ? power : 0), 0.15); const o = worth(q, team, left, hammer, st), miss = s.call === 1 || r.off ? 0 : Math.min(3, Math.hypot(r.x - s.x, (r.y - s.y) * 0.6)); return o - miss * (s.call === 2 ? 0.5 : 0.16); };
  const none = guess(0), all = guess(w.breath), some = guess(w.breath * 0.4); return (w.on = Math.max(all, some) > none + 0.03);
}

// ───────── Ten matches ─────────
export interface Rival { err: number; eye: number; style: Style; place: number }
export const EVERY: Call[] = [0, 1, 2, 3, 4];
export const RIVALS: Rival[] = [
  { err: 1.4, eye: 9, style: { calls: [0] }, place: 0 }, { err: 1.4, eye: 9, style: { calls: [0, 2] }, place: 0 }, { err: 1.4, eye: 9, style: { calls: [0, 1, 2], guardFirst: true }, place: 1 }, { err: 2.7, eye: 0, style: { calls: [0, 1], hits: 0.3 }, place: 2 }, { err: 2.5, eye: 0, style: { calls: [0, 1, 2, 3], guardFirst: true }, place: 2 },
  { err: 2.3, eye: 0, style: { calls: [0, 1, 2], blank: true }, place: 1 }, { err: 2.2, eye: 1, style: { calls: [0, 1], hits: 0.2 }, place: 3 }, { err: 2.0, eye: 1, style: { calls: EVERY, guardFirst: true }, place: 3 }, { err: 2.1, eye: 1, style: { calls: EVERY, blank: true }, place: 4 }, { err: 2.0, eye: 2, style: { calls: EVERY }, place: 4 },
];
/** Metres the own thrower is off, on average about 1.3. */
export const OURS = 1.6;
/** What the own captain dares: guard, around and tap come with trust. */
export const ours = (trust: number): Call[] => [0, 1, ...((trust >= 16 ? [2, 3, 4] : trust >= 10 ? [2, 3] : trust >= 5 ? [2] : []) as Call[])];
export const ENDS = 4, EACH = 4;

/** Ways to sweep a stone: from which metre to which. The breath may end earlier. */
export const plans = (): [number, number][] => { const l: [number, number][] = []; for (let a = 0; a < 25; a += 3) for (const b of [5, 9, 30]) l.push([a, a + b]); return l; };
/** The stone of the day: a set house and one stone thrown a little wrong, where sweeping rightly is worth a point or more. */
export function oneStone(day: number): { l: Stone[]; shot: Shot; v: number; a: number; best: number; none: number } {
  const r = dice(day * 7919 + 13); let keep: ReturnType<typeof oneStone> | null = null; for (let n = 0; n < 60; n++) {
    const l: Stone[] = [], many = 3 + Math.floor(r() * 4); for (let i = 0; i < many * 3 && l.length < many; i++) { const guard = r() < 0.4, a = r() * 6.2832, q = Math.sqrt(r()) * 1.7, s: Stone = { x: guard ? HOG + 1.2 + r() * 2.6 : TEE + Math.cos(a) * q, y: guard ? (r() - 0.5) * 1.5 : Math.sin(a) * q, vx: 0, vy: 0, team: r() < 0.6 ? 1 : 0, spin: 1, off: false, hit: false }; if (!l.some((o) => Math.hypot(o.x - s.x, o.y - s.y) < 0.55)) l.push(s); }
    const shot = aimed(0, TEE - 0.2 + (r() - 0.5) * 0.6, (r() - 0.5) * 1.2, r() < 0.5 ? 1 : -1, 0), s = release(shot, 0, -0.4 - r() * 2.2, bell(r) * 0.006), v = speed(s), a = Math.atan2(s.vy, s.vx);
    const go = (p: [number, number] | null): number => { const q = l.map((o) => ({ ...o })), m = { ...s }; q.push(m); let b = BREATH; rest(q, m, () => { if (!p || m.x < p[0] || m.x > p[1] || b <= 0) return 0; b -= 0.1; return 1; }); const c = count(q); return c ? (c.team ? -c.n : c.n) : 0; };
    const none = go(null), all = plans().map(go), best = Math.max(none, ...all), good = all.filter((x) => x === best).length / all.length; keep = { l, shot, v, a, best, none }; if (best > 0 && best > none && good > 0.05 && good < 0.45) return keep;
  } return keep!;
}

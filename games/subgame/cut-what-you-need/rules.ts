// A day in the reeds without any drawing: what comes, who sees whom, what is cut and what stands.
// The field is a small plain object; `step` moves it on with one hand's wishes, so a day can be played by anybody or anything.

export const W = 15, H = 11, ALL = W * H;
export type Kind = 'badger' | 'snake' | 'crow' | 'thief' | 'dog' | 'boar';
export interface About { hp: number; speed: number; /** Hearts lost in the reeds and in the open. */ hurt: [number, number]; /** Time between raising and biting, in the reeds and in the open. */ wind: [number, number] }
export const KINDS: Record<Kind, About> = {
  badger: { hp: 3, speed: 1.7, hurt: [1, 1], wind: [0.6, 0.62] }, snake: { hp: 2, speed: 1.7, hurt: [2, 1], wind: [0.4, 0.66] }, crow: { hp: 2, speed: 2.2, hurt: [1, 1], wind: [0.66, 0.46] },
  thief: { hp: 2, speed: 1.1, hurt: [1, 1], wind: [0.55, 0.55] }, dog: { hp: 3, speed: 2.6, hurt: [1, 1], wind: [0.58, 0.5] }, boar: { hp: 8, speed: 2.2, hurt: [3, 1], wind: [0.95, 1] },
};
export interface Plot { id: number; waves: Kind[][]; need: number; keep: number; mul: number; gust?: boolean }
const p = (id: number, waves: string, need: number, keep: number, mul: number, gust = false): Plot => ({ id, waves: waves.split('/').map((w) => w.trim().split(' ') as Kind[]), need, keep, mul, gust });
export const PLOTS: Plot[] = [
  p(1, 'badger / badger badger', 0, 90, 1), p(2, 'badger snake / snake badger badger', 30, 95, 1.4), p(3, 'crow badger / crow crow snake / badger badger snake', 30, 115, 2), p(4, 'thief badger / thief thief / snake thief badger', 35, 118, 2.4), p(5, 'dog badger / thief dog / dog dog snake', 30, 122, 2.4),
  p(6, 'boar / thief thief crow / boar snake', 30, 122, 1.9), p(7, 'thief thief crow / thief dog dog / boar snake snake', 32, 122, 1.9), p(8, 'thief thief crow / snake snake snake / dog dog thief', 30, 122, 3), p(9, 'crow crow thief thief / snake boar / dog dog snake snake', 32, 122, 2, true), p(10, 'dog dog thief / thief thief thief / boar snake crow / boar boar', 38, 118, 1.7),
];
export type Tool = 'whet' | 'guard' | 'haft' | 'narrow';
export const PRICES: Record<Tool, number[]> = { whet: [20, 36, 60], guard: [24, 36, 60], haft: [30, 40], narrow: [40] };
export type Gear = Record<Tool, number>;
export const NONE: Gear = { whet: 0, guard: 0, haft: 0, narrow: 0 };
export const swingTime = (g: Gear): number => 0.8 * (1 - 0.12 * g.haft) * (g.narrow ? 0.9 : 1), strength = (g: Gear): number => 1 + 0.35 * g.whet;

export type Mood = 'roam' | 'come' | 'wind' | 'dash' | 'back' | 'tired' | 'flee' | 'gone';
export interface Foe { id: number; k: Kind; x: number; y: number; hp: number; full: number; st: Mood; t: number; /** Knows where you are. */ sees: boolean; lost: number; tx: number; ty: number; dx: number; dy: number; hit: boolean; thrown: number; /** How much it moved in this step: the tips over it. */ go: number }
export interface Clod { x: number; y: number; fx: number; fy: number; tx: number; ty: number; t: number; long: number }
export type Say = { k: 'swing' | 'cut' | 'sneak' | 'hit' | 'hurt' | 'dodge' | 'away' | 'throw' | 'land' | 'wave' | 'calm' | 'raise' | 'end'; x: number; y: number; foe?: Kind; n?: number };
export interface Day {
  plot: Plot; gear: Gear; stand: boolean[]; x: number; y: number; fx: number; fy: number; hearts: number; most: number; cool: number; roll: number; rest: number; still: number; safe: number; shear: number; moving: boolean;
  foes: Foe[]; clods: Clod[]; mode: 'calm' | 'wave' | 'dusk' | 'won' | 'less' | 'over' | 'down'; wave: number; t: number; time: number; said: Say[]; seed: number; from: { x: number; y: number; k: Kind; open: boolean } | null; next: number;
}
export interface Hand { mx: number; my: number; swing?: boolean; cut?: boolean; dodge?: boolean; /** Where the blade goes; left out it goes where you look. */ ax?: number; ay?: number; ready?: boolean }

const rnd = (d: Day): number => { d.seed = (d.seed + 0x6d2b79f5) | 0; let t = Math.imul(d.seed ^ (d.seed >>> 15), 1 | d.seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Quiet before every wave, and the last light when the village still wants reeds. */
export const CALM = 11, DUSK = 8;
export function newDay(plot: Plot, gear: Gear, more: number, seed: number): Day { const most = 5 + gear.guard; return { plot, gear, stand: Array.from({ length: ALL }, () => true), x: W / 2, y: H / 2, fx: 0, fy: -1, hearts: most + more, most: most + more, cool: 0, roll: 0, rest: 0, still: 0, safe: 0, shear: 0, moving: false, foes: [], clods: [], mode: 'calm', wave: 0, t: CALM, time: 0, said: [], seed, from: null, next: 1 }; }
export const cell = (x: number, y: number): number => (x < 0 || y < 0 || x >= W || y >= H ? -1 : Math.floor(y) * W + Math.floor(x));
export const standing = (d: Day): number => d.stand.reduce((a, b) => a + (b ? 1 : 0), 0);
export const cutSo = (d: Day): number => ALL - standing(d);
export const inReeds = (d: Day, x = d.x, y = d.y): boolean => { const c = cell(x, y); return c >= 0 && d.stand[c]; };
/** Nothing stands between the two, their own places aside. */
export function clear(d: Day, x: number, y: number, a: number, b: number): boolean { const l = Math.hypot(a - x, b - y), n = Math.ceil(l / 0.4); for (let i = 1; i < n; i++) { const k = (i * 0.4) / l; if (k * l < 0.7 || (1 - k) * l < 0.7) continue; if (inReeds(d, x + (a - x) * k, y + (b - y) * k)) return false; } return true; }
export const seen = (d: Day, f: Foe): boolean => f.k === 'crow' || f.st === 'tired' || !inReeds(d, f.x, f.y) || Math.hypot(f.x - d.x, f.y - d.y) < (f.k === 'snake' ? 0.95 : 1.5);
/** The wind of the ninth field: seven seconds of ten. */
export const gusty = (d: Day): boolean => !!d.plot.gust && d.time % 10 < 7;

/** The places a blow of the scythe or the slow round cut would take next, nearest first. */
export function reach(d: Day, ax: number, ay: number, far: number, wide: number, own = false): number[] { const l: [number, number][] = [], me = cell(d.x, d.y); for (let r = Math.max(0, Math.floor(d.y - far)); r <= Math.min(H - 1, d.y + far); r++) for (let c = Math.max(0, Math.floor(d.x - far)); c <= Math.min(W - 1, d.x + far); c++) { const i = r * W + c, x = c + 0.5 - d.x, y = r + 0.5 - d.y, q = Math.hypot(x, y); if (!d.stand[i] || q > far || (i === me && !own)) continue; if (i !== me && (x * ax + y * ay) / (q || 1) < wide) continue; l.push([q, i]); } return l.sort((a, b) => a[0] - b[0]).map((q) => q[1]); }
const fell = (d: Day, i: number): void => { d.stand[i] = false; d.said.push({ k: 'cut', x: (i % W) + 0.5, y: Math.floor(i / W) + 0.5 }); };
export const ROUND = 2.75;

function spawn(d: Day, k: Kind, n: number, all: number, turn: number): Foe { const a = turn + (n / all) * 6.283 + (rnd(d) - 0.5) * 0.7, far = 5 + rnd(d) * 2, x = Math.max(0.3, Math.min(W - 0.3, d.x + Math.cos(a) * far * 1.15)), y = Math.max(0.3, Math.min(H - 0.3, d.y + Math.sin(a) * far)), hp = KINDS[k].hp * d.plot.mul; return { id: d.next++, k, x, y, hp, full: hp, st: 'roam', t: 0, sees: false, lost: 0, tx: d.x, ty: d.y, dx: 0, dy: 0, hit: false, thrown: 1.4 + rnd(d), go: 0 }; }
function hurt(d: Day, k: Kind, n: number, x: number, y: number): void { if (d.safe > 0 || d.roll > 0) { if (d.roll > 0) d.said.push({ k: 'dodge', x: d.x, y: d.y }); return; } d.hearts = Math.max(0, d.hearts - n); d.safe = 1.1; d.from = { x, y, k, open: !inReeds(d) }; d.said.push({ k: 'hurt', x: d.x, y: d.y, foe: k, n }); if (d.hearts <= 0) { d.mode = 'down'; d.said.push({ k: 'end', x: d.x, y: d.y }); } }
const gone = (f: Foe): boolean => f.st === 'gone' || f.st === 'flee';

export function step(d: Day, h: Hand, dt: number): void {
  if (d.mode !== 'calm' && d.mode !== 'wave' && d.mode !== 'dusk') return; d.time += dt; d.cool = Math.max(0, d.cool - dt); d.roll = Math.max(0, d.roll - dt); d.rest = Math.max(0, d.rest - dt); d.safe = Math.max(0, d.safe - dt);
  // You
  let l = Math.hypot(h.mx, h.my), mx = l > 1 ? h.mx / l : h.mx, my = l > 1 ? h.my / l : h.my; l = Math.min(1, l); if (l < 0.15) mx = my = l = 0; if (h.dodge && d.rest <= 0) { d.roll = 0.36; d.rest = 0.95; if (l) { d.fx = mx / l; d.fy = my / l; } else if (h.ax !== undefined) { d.fx = h.ax; d.fy = h.ay!; } d.still = 0; d.said.push({ k: 'dodge', x: d.x, y: d.y, n: 1 }); }
  const deep = inReeds(d), v = d.roll > 0 ? 6 : 2.4 * (deep ? 0.8 : 1) * (h.cut ? 0.55 : 1), gx = d.roll > 0 ? d.fx : mx, gy = d.roll > 0 ? d.fy : my; d.moving = d.roll > 0 || l > 0; if (d.moving) { d.x = Math.max(0.4, Math.min(W - 0.4, d.x + gx * v * dt)); d.y = Math.max(0.4, Math.min(H - 0.4, d.y + gy * v * dt)); if (d.roll <= 0) { d.fx = mx / l; d.fy = my / l; } d.still = 0; } else d.still += dt; if (h.ax !== undefined && (h.swing || h.cut)) { const q = Math.hypot(h.ax, h.ay!) || 1; d.fx = h.ax / q; d.fy = h.ay! / q; }
  if (h.cut && d.roll <= 0) { d.still = 0; d.shear += dt; while (d.shear >= 0.13) { d.shear -= 0.13; const c = d.moving ? reach(d, d.fx, d.fy, 1.5, 0.2, true)[0] : reach(d, d.fx, d.fy, ROUND, -2, true)[0]; if (c !== undefined) fell(d, c); } } else d.shear = 0;
  if (h.swing && d.cool <= 0 && d.roll <= 0) {
    d.cool = swingTime(d.gear); d.still = 0; d.said.push({ k: 'swing', x: d.x, y: d.y }); const hidden = inReeds(d), power = strength(d.gear);
    for (const f of d.foes) { if (gone(f)) continue; const x = f.x - d.x, y = f.y - d.y, q = Math.hypot(x, y); if (q > 1.55 || (q > 0.5 && (x * d.fx + y * d.fy) / q < 0.3)) continue; if (f.k === 'crow' && !f.sees) continue; const sneak = hidden && !f.sees; f.hp -= power * (sneak ? 3 : f.st === 'tired' ? 2 : 1); d.said.push({ k: sneak ? 'sneak' : 'hit', x: f.x, y: f.y, foe: f.k }); f.sees = true; f.lost = 0; if (f.hp <= 0.01) { f.st = 'flee'; f.t = 0; d.said.push({ k: 'away', x: f.x, y: f.y, foe: f.k }); } else if (f.k !== 'boar' || f.st === 'tired') { f.st = f.k === 'boar' ? 'tired' : 'back'; f.t = f.k === 'boar' ? Math.max(0, f.t - 0.2) : 0.7; if (f.k !== 'boar') { f.x += (x / (q || 1)) * 0.35; f.y += (y / (q || 1)) * 0.35; } } }
    for (const i of reach(d, d.fx, d.fy, 1.45, 0.35).slice(0, d.gear.narrow ? 2 : 3 - (d.gear.whet > 1 ? 1 : 0))) fell(d, i);
  }
  // The clods of earth
  for (const c of [...d.clods]) { c.t += dt; const k = Math.min(1, c.t / c.long); c.x = c.fx + (c.tx - c.fx) * k; c.y = c.fy + (c.ty - c.fy) * k; if (k >= 1) { d.clods.splice(d.clods.indexOf(c), 1); d.said.push({ k: 'land', x: c.x, y: c.y }); if (Math.hypot(c.x - d.x, c.y - d.y) < 0.62) hurt(d, 'thief', 1, c.fx, c.fy); } }
  for (const f of d.foes) if (f.st !== 'gone') act(d, f, dt); if ((d.mode as string) === 'down') return;
  if (d.mode === 'dusk') { d.t -= dt; if (d.t <= 0 || cutSo(d) >= d.plot.need) close(d); return; }
  // Quiet, and what follows
  if (d.mode === 'calm') { d.t -= dt; if (h.ready && d.t > 0.6) d.t = 0.6; if (d.t <= 0) { d.mode = 'wave'; const w = d.plot.waves[d.wave], turn = rnd(d) * 6.283; d.foes = w.map((k, i) => spawn(d, k, i, w.length, turn)); d.said.push({ k: 'wave', x: 0, y: 0, n: d.wave }); } }
  else if (d.foes.every(gone) && !d.clods.length) { d.wave++; if (d.wave >= d.plot.waves.length) { if (cutSo(d) < d.plot.need) { d.mode = 'dusk'; d.t = DUSK; } else close(d); } else { d.mode = 'calm'; d.t = CALM; d.hearts = Math.min(d.most, d.hearts + 1); d.said.push({ k: 'calm', x: d.x, y: d.y }); } }
}

const close = (d: Day): void => { const s = standing(d); d.mode = s < d.plot.keep ? 'over' : ALL - s < d.plot.need ? 'less' : 'won'; d.said.push({ k: 'end', x: d.x, y: d.y }); };
function act(d: Day, f: Foe, dt: number): void {
  const a = KINDS[f.k], x = d.x - f.x, y = d.y - f.y, q = Math.hypot(x, y) || 0.01, ux = x / q, uy = y / q, hid = inReeds(d), deep = inReeds(d, f.x, f.y), bx = f.x, by = f.y; f.t = Math.max(0, f.t - dt);
  const walk = (gx: number, gy: number, v: number): void => { f.x += gx * v * dt; f.y += gy * v * dt; if (f.st !== 'flee') { f.x = Math.max(0.3, Math.min(W - 0.3, f.x)); f.y = Math.max(0.3, Math.min(H - 0.3, f.y)); } f.dx = gx; f.dy = gy; };
  if (f.st === 'flee') { f.t += 2 * dt; walk(-ux, -uy, 5); if (f.x < -1 || f.y < -1 || f.x > W + 1 || f.y > H + 1 || f.t > 3) f.st = 'gone'; f.go = 5; return; }
  // Does it know where you are?
  const open = !hid && clear(d, f.x, f.y, d.x, d.y), near = f.k === 'crow' ? (hid ? 0.9 : 20) : f.k === 'boar' ? (hid ? 2.6 : 6) : open ? (f.k === 'thief' ? 9 : 6) : d.still > 0.5 ? 0.85 : 1.5; if (q < near) { f.sees = true; f.lost = 0; } else { f.lost += dt; if (f.lost > 2.5) f.sees = false; }
  const mates = d.foes.filter((o) => o !== f && !gone(o) && (o.k === 'dog' || o.k === 'badger') && Math.hypot(o.x - d.x, o.y - d.y) < 2.4).length, wind = a.wind[hid ? 0 : 1] * (f.k === 'dog' && !hid && mates ? 0.78 : 1);
  if (f.st === 'tired') { if (f.t <= 0) f.st = 'come'; }
  else if (f.st === 'back') { walk(-ux * 0.8 + uy * 0.5, -uy * 0.8 - ux * 0.5, a.speed * 0.8); if (f.t <= 0) f.st = f.sees ? 'come' : 'roam'; }
  else if (f.st === 'wind') { if (f.t <= 0) { if (f.k === 'boar') { f.st = 'dash'; f.t = 0.85; f.hit = false; } else { if (q < 1.25) hurt(d, f.k, a.hurt[hid ? 0 : 1], f.x, f.y); f.st = 'back'; f.t = 0.9 + rnd(d) * 0.5; } } else if (f.k === 'boar' && f.t > 0.25) { f.tx = ux; f.ty = uy; } }
  else if (f.st === 'dash') { walk(f.tx, f.ty, 6); if (!f.hit && q < 0.95) { f.hit = true; hurt(d, 'boar', a.hurt[deep || hid ? 0 : 1], f.x, f.y); } if (f.t <= 0 || f.x < 0.4 || f.y < 0.4 || f.x > W - 0.4 || f.y > H - 0.4) { f.st = 'tired'; f.t = 2.4; } }
  else if (!f.sees) { f.st = 'roam'; if (Math.hypot(f.tx - f.x, f.ty - f.y) < 0.35 || f.t <= 0) { const g = rnd(d) * 6.283, r = 0.3 + rnd(d) * 2.6; f.tx = Math.max(0.5, Math.min(W - 0.5, d.x + Math.cos(g) * r)); f.ty = Math.max(0.5, Math.min(H - 0.5, d.y + Math.sin(g) * r)); f.t = 3.4; } const e = Math.hypot(f.tx - f.x, f.ty - f.y) || 1; walk((f.tx - f.x) / e, (f.ty - f.y) / e, a.speed * (f.k === 'thief' ? 0.8 : 0.62)); }
  else {
    f.st = 'come'; if (f.k === 'thief' && open && q > 1.5) { f.thrown -= dt; f.dx = ux; f.dy = uy; if (f.thrown <= 0) { f.thrown = 1.6 + rnd(d) * 0.6; const long = 0.45 + q / 9; d.clods.push({ x: f.x, y: f.y, fx: f.x, fy: f.y, tx: d.x, ty: d.y, t: 0, long }); d.said.push({ k: 'throw', x: f.x, y: f.y }); } if (q > 5) walk(ux, uy, a.speed * 0.5); }
    else if (f.k === 'boar' ? q < 5 && q > 1.2 || q <= 1.2 : q < 1.02) { f.st = 'wind'; f.t = wind; f.tx = ux; f.ty = uy; d.said.push({ k: 'raise', x: f.x, y: f.y, foe: f.k }); }
    else { const side = f.k === 'dog' ? (f.id % 2 ? 0.45 : -0.45) * Math.min(1, q / 3) : 0; walk(ux + uy * side, uy - ux * side, a.speed * (deep && f.k === 'dog' ? 0.85 : 1)); }
  }
  f.go = Math.hypot(f.x - bx, f.y - by) / Math.max(0.001, dt);
}

export const wage = (n: number, stand: number): number => 12 + 2 * (n - 1) + Math.max(0, Math.min(5, stand - PLOTS[n - 1].keep));
/** Bundles that go onto the roofs from a day: only what the village asked for. */
export const ROOFS = 8;
export const roofs = (done: number): number => { let n = 0; for (let i = 0; i < done; i++) n += PLOTS[i].need; return Math.min(ROOFS, n / 36 + (done >= 10 ? 1 : 0)); };

// ───────── Made-up reed cutters, for the checking script ─────────
export type Way = 'none' | 'cross' | 'small' | 'large';
export const TAKES: Record<Way, number> = { none: 0, cross: 16, small: 21, large: 55 };
export interface Mind { react: number; dodge: number; aim: number }
export const MINDS: Record<string, Mind> = { good: { react: 0.2, dodge: 0.9, aim: 0.95 }, usual: { react: 0.3, dodge: 0.74, aim: 0.85 }, weak: { react: 0.42, dodge: 0.52, aim: 0.7 } };
export function playDay(plot: Plot, gear: Gear, more: number, ways: Way[], m: Mind, seed: number): Day {
  const d = newDay(plot, gear, more, seed), dt = 1 / 30; let left = 0, was = -1, clodOn: Clod | null = null, jump = false, dodgeOn = -1, dodgeAt = 0, will = false, think = 0; let r2 = seed * 7 + 3; const rand = (): number => { r2 = (Math.imul(r2, 1103515245) + 12345) & 0x7fffffff; return r2 / 0x7fffffff; };
  for (let i = 0; i < 30 * 400 && (d.mode === 'calm' || d.mode === 'wave' || d.mode === 'dusk'); i++) {
    const h: Hand = { mx: 0, my: 0 }; d.said.length = 0;
    if (d.mode === 'calm') { if (was !== d.wave) { was = d.wave; left = standing(d) - TAKES[ways[d.wave] ?? 'none']; left = Math.max(left, plot.keep + 5 + 5 * (plot.waves.length - d.wave)); } const s = standing(d); if (s > left) { if (ways[d.wave] === 'cross') { const c = d.t % 4; h.cut = true; h.mx = c > 3 ? 1 : c > 2 ? -1 : 0; h.my = c < 1 ? 1 : c < 2 ? -1 : 0; } else h.cut = true; if (!reach(d, d.fx, d.fy, ROUND, -2, true).length) { const c = nearReed(d); if (c) { h.mx = c[0]; h.my = c[1]; } } } else { if (ways[d.wave] === 'none' && !inReeds(d)) { const c = nearReed(d); if (c) { h.mx = c[0]; h.my = c[1]; } } else h.ready = true; } }
    else if (d.mode === 'dusk') { h.cut = true; if (!reach(d, d.fx, d.fy, ROUND, -2, true).length) { const c = nearReed(d); if (c) { h.mx = c[0]; h.my = c[1]; } } }
    else {
      const all = d.foes.filter((f) => !gone(f)), known = all.filter((f) => seen(d, f) || (f.k !== 'snake' && f.go > 0.3)), at = known.map((f) => ({ f, q: Math.hypot(f.x - d.x, f.y - d.y) })).sort((a, b) => a.q - b.q)[0], thrower = all.some((f) => (f.k === 'thief' || f.k === 'crow') && !gone(f)), threat = all.find((f) => ((f.st === 'wind' && Math.hypot(f.x - d.x, f.y - d.y) < (f.k === 'boar' ? 6 : 1.7)) || (f.st === 'dash' && Math.hypot(f.x - d.x, f.y - d.y) < 3)) && seen2(d, f));
      if (threat) { if (dodgeOn !== threat.id) { dodgeOn = threat.id; dodgeAt = threat.st === 'wind' ? Math.max(m.react * (0.8 + rand() * 0.5), threat.t - 0.18) : 0.05; will = rand() < m.dodge * (threat.k === 'snake' && inReeds(d) ? 0.62 : 1); } dodgeAt -= dt; if (will && dodgeAt <= 0 && d.rest <= 0) { const q = Math.hypot(threat.x - d.x, threat.y - d.y) || 1, s = rand() < 0.5 ? 1 : -1; h.mx = (-(threat.y - d.y) / q) * s; h.my = ((threat.x - d.x) / q) * s; h.dodge = true; dodgeAt = 9; } } else dodgeOn = -1;
      const clod = d.clods.find((c) => Math.hypot(c.tx - d.x, c.ty - d.y) < 0.8 && c.t > m.react); if (clod && clodOn !== clod) { clodOn = clod; jump = rand() < m.dodge * 0.9; } if (clod && jump && !h.dodge) { h.mx = -(clod.ty - clod.fy); h.my = clod.tx - clod.fx; }
      else if (!h.dodge && at) { const x = at.f.x - d.x, y = at.f.y - d.y, worn = all.find((f) => f.st === 'tired' && Math.hypot(f.x - d.x, f.y - d.y) > 1.2); if (worn) { const e = Math.hypot(worn.x - d.x, worn.y - d.y); h.mx = (worn.x - d.x) / e; h.my = (worn.y - d.y) / e; } if (at.q < 1.45 && d.cool <= 0) { think += dt; if (think > m.react * 0.5) { think = 0; h.swing = true; const e = (1 - m.aim) * (rand() - 0.5) * 4; h.ax = x / at.q + e; h.ay = y / at.q + e; } } else if (worn) { /* on the way to it */ } else if (thrower && !inReeds(d)) { const c = nearReed(d); if (c) { h.mx = c[0]; h.my = c[1]; } } else if (at.f.k === 'thief' && at.q > 1.4 && at.q < 4 && !clear(d, d.x, d.y, at.f.x, at.f.y)) { h.mx = x / at.q; h.my = y / at.q; } }
    }
    step(d, h, dt);
  }
  return d;
}
const seen2 = (d: Day, f: Foe): boolean => seen(d, f) || f.k === 'boar';
function nearReed(d: Day): [number, number] | null { let best = 9, v: [number, number] | null = null; for (let i = 0; i < ALL; i++) if (d.stand[i]) { const x = (i % W) + 0.5 - d.x, y = Math.floor(i / W) + 0.5 - d.y, q = Math.hypot(x, y); if (q < best) { best = q; v = [x / (q || 1), y / (q || 1)]; } } return v; }

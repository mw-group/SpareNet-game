// One yard of a street without any drawing: who runs where, what flies, what meets the shield, what breaks.
// The yard is a small plain object; `step` moves it on with the wishes of two hands, so each of the two can be anybody or anything.

export type Kind = 'kettle' | 'pot' | 'cupboard' | 'bell' | 'rack' | 'stove';
export interface About { hp: number; /** Metres it flies when it is butted. */ far: number; /** Seconds between two blows of its own. */ rest: number; /** Seconds until it loses its temper. */ rage: number; speed: number; reach: number; parts: number }
export const KINDS: Record<Kind, About> = {
  kettle: { hp: 1, far: 5, rest: 2.5, rage: 8, speed: 1.7, reach: 1.05, parts: 1 }, pot: { hp: 1, far: 8, rest: 2.2, rage: 8, speed: 2.2, reach: 1.05, parts: 1.4 }, cupboard: { hp: 2, far: 3.2, rest: 2.8, rage: 10, speed: 1.2, reach: 1.2, parts: 2 },
  bell: { hp: 3, far: 2.6, rest: 3.1, rage: 14, speed: 1, reach: 1.25, parts: 3 }, rack: { hp: 2, far: 4.5, rest: 2.6, rage: 9, speed: 1.5, reach: 2.3, parts: 2.4 }, stove: { hp: 8, far: 2.2, rest: 1.9, rage: 16, speed: 0.75, reach: 1.35, parts: 6 },
};
const LETTER: Record<string, Kind> = { k: 'kettle', p: 'pot', c: 'cupboard', b: 'bell', r: 'rack', s: 'stove' };
export interface Street { id: number; yards: Kind[][][]; parts: number; w: number; h: number; /** Metres more on wet or icy ground. */ slip: number; /** The yard with a row of barrels in the middle, counted from 0. */ barrels?: number }
const st = (id: number, t: string, parts: number, slip = 0, barrels?: number, w = 16, h = 12): Street => ({ id, parts, slip, barrels, w, h, yards: t.split(';').map((y) => y.trim().split('/').map((q) => [...q].map((c) => LETTER[c]))) });
export const STREETS: Street[] = [
  st(1, 'kk/kkk/kkk; kk/kkk/kkkk', 17, 0, 1), st(2, 'pk/pkk/pkk; kk/pp/kkpp', 19, 0.6), st(3, 'c/cp/cpk; pk/ckk/kkpp; pc/kkc/kkcp', 34), st(4, 'b/bk/cck; kkc/bc/cckk; kb/cb/bb', 42), st(5, 'b/cpp/kkkkc; pkk/bpk/pkkb; kpc/kkkb/kpcb', 47, 0, undefined, 19, 8),
  st(6, 'ck/ppkk/ckkkk; ckp/ckpp/pppc; kkpp/kkcp/sc', 48), st(7, 'rc/rck/kkkkr; rc/rkc/rrr; kkr/kkrc/kkkkkk', 50), st(8, 'rp/bb/rppp; bp/rppp/bppr; pb/prb/bbr; rb/bpr/bbr', 76, 1), st(9, 'bk/br/rbkk; br/bb/kkkrr; kkb/brkk/bbkkk; kkkb/krrr/bbkkkk', 82), st(10, 'bc/rrp/bppr; rb/cccp/rrcp; pppc/bppp/cpbb; ppb/rccp/sppb', 89),
];
export type Tool = 'feet' | 'wide' | 'cap' | 'heavy';
export const PRICES: Record<Tool, number[]> = { feet: [20, 40, 60], wide: [30, 50, 80], cap: [50, 100], heavy: [60, 90, 120] };
export type Gear = Record<Tool, number>;
export const NONE: Gear = { feet: 0, wide: 0, cap: 0, heavy: 0 };

export type Role = 'hammer' | 'anvil';
export interface Man { role: Role; x: number; y: number; fx: number; fy: number; hearts: number; /** Bending before the butt, running into it, standing up after it. */ wind: number; dash: number; rest: number; hold: boolean; held: number; /** Sitting after a knock; cannot stand firm. */ sit: number; safe: number; /** Seconds on the ground without hearts; -1 while up. */ down: number; go: boolean }
export interface Foe { id: number; k: Kind; x: number; y: number; hp: number; st: 'land' | 'walk' | 'raise' | 'fly' | 'daze'; t: number; next: number; age: number; vx: number; vy: number; left: number; /** Flew without meeting the shield. */ missed: boolean; fx: number; fy: number; on: Role; /** Whom it strikes at now: one at a time for each of the two. */ on2?: Role; ox: number; oy: number }
export type Say = { k: 'butt' | 'fly' | 'ring' | 'break' | 'miss' | 'hurt' | 'block' | 'hook' | 'down' | 'up' | 'wave' | 'clear' | 'again' | 'raise' | 'firm' | 'none' | 'row'; x: number; y: number; foe?: Kind; n?: number; role?: Role; ox?: number; oy?: number };
export interface Yard { street: number; yard: number; w: number; h: number; slip: number; gear: Gear; men: Record<Role, Man>; foes: Foe[]; wave: number; waves: Kind[][]; t: number; time: number; saves: number; mode: 'play' | 'clear' | 'again'; said: Say[]; next: number; seed: number; barrels: [number, number][]; broken: number; hits: number; tries: number }
export interface Hand { mx: number; my: number; /** Held down. */ act: boolean; /** Went down in this step. */ press?: boolean }
export const STILL: Hand = { mx: 0, my: 0, act: false };

const rnd = (d: Yard): number => { d.seed = (d.seed + 0x6d2b79f5) | 0; let t = Math.imul(d.seed ^ (d.seed >>> 15), 1 | d.seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const heartsOf = (g: Gear): number => 3 + g.cap;
export const speedOf = (r: Role, g: Gear): number => (r === 'hammer' ? 3.4 + 0.5 * g.feet : 2.1 + 0.4 * g.feet) - 0.12 * g.cap;
/** Half the width of the shield, and how far beside the line something is still taken along. */
export const halfOf = (g: Gear): number => 0.75 + 0.2 * g.wide;
export const BESIDE = (g: Gear): number => 0.7 + 0.1 * g.wide;
export const farOf = (d: Yard, k: Kind): number => KINDS[k].far + d.slip + 0.9 * d.gear.heavy;
export const forceOf = (g: Gear, k: Kind): number => (g.heavy >= 2 && (k === 'bell' || k === 'stove') ? 2 : 1);
const man = (role: Role, x: number, y: number, g: Gear): Man => ({ role, x, y, fx: role === 'hammer' ? 1 : -1, fy: 0, hearts: heartsOf(g), wind: 0, dash: 0, rest: 0, hold: false, held: 0, sit: 0, safe: 0, down: -1, go: false });
/** `soft`: after two lost tries every wave comes in two halves. */
export function newYard(street: number, yard: number, gear: Gear, seed: number, tries = 0): Yard {
  const s = STREETS[street], waves = tries >= 3 ? s.yards[yard].flatMap((w) => (w.length > 1 ? [w.slice(0, Math.ceil(w.length / 2)), w.slice(Math.ceil(w.length / 2))] : [w])) : s.yards[yard];
  return { street, yard, w: s.w, h: s.h, slip: s.slip, gear, men: { hammer: man('hammer', s.w / 2 - 2, s.h / 2, gear), anvil: man('anvil', s.w / 2 + 2, s.h / 2, gear) }, foes: [], wave: -1, waves, t: 1.2, time: 0, saves: 3, mode: 'play', said: [], next: 1, seed, barrels: s.barrels === yard ? [6.2, 7.1, 8, 8.9, 9.8].map((x) => [x, 6]) : [], broken: 0, hits: 0, tries };
}
function drop(d: Yard): void { d.wave++; const w = d.waves[d.wave]; d.said.push({ k: 'wave', x: d.w / 2, y: 0, n: d.wave }); w.forEach((k, i) => { const side = (i + d.wave) % 2 ? 1 : -1, x = Math.max(1, Math.min(d.w - 1, d.w / 2 + side * (d.w * 0.2 + rnd(d) * d.w * 0.25))), y = i % 3 === 2 ? d.h - 1 - rnd(d) : 1 + rnd(d) * 1.6; d.foes.push({ id: d.next++, k, x, y, hp: KINDS[k].hp, st: 'land', t: 0.8 + i * 0.3, next: 1 + rnd(d) * 1.5, age: 0, vx: 0, vy: 0, left: 0, missed: false, fx: 0, fy: 1, on: i % 3 === 1 ? 'anvil' : 'hammer', ox: x, oy: y }); }); }

/** What a butt would take from here: the first thing in front within `far`, and where it would go. */
export function aim(d: Yard, far = 3): { foe: Foe; ux: number; uy: number; to: [number, number]; meets: boolean } | null {
  const h = d.men.hammer, a = d.men.anvil; let best: Foe | null = null, q = 9; for (const f of d.foes) { if (f.st === 'land' || f.st === 'fly') continue; const x = f.x - h.x, y = f.y - h.y, l = Math.hypot(x, y); if (l > far) continue; const cos = (x * h.fx + y * h.fy) / (l || 1), v = l * (cos > 0.9 ? 0.6 : cos > 0.5 ? 1 : cos > 0 ? 1.8 : 9); if (cos > 0 || l < 0.9) if (v < q) { q = v; best = f; } }
  if (!best) return null; let ux = best.x - h.x, uy = best.y - h.y; const l = Math.hypot(ux, uy) || 1; ux /= l; uy /= l; const ax = a.x - best.x, ay = a.y - best.y, al = Math.hypot(ax, ay) || 1, along = farOf(d, best.k), cos = (ax * ux + ay * uy) / al, off = Math.abs(ax * uy - ay * ux); let meets = a.down < 0 && cos > 0 && al < along + 0.9 && off < halfOf(d.gear);
  // A nearly true line is made true: nobody aims to a degree while running.
  if (cos > 0.985 && al < along + 0.9 && a.down < 0) { ux = ax / al; uy = ay / al; meets = true; } return { foe: best, ux, uy, to: [best.x + ux * along, best.y + uy * along], meets };
}
const wall = (d: Yard, o: { x: number; y: number }, r: number): boolean => { const x = Math.max(r, Math.min(d.w - r, o.x)), y = Math.max(r, Math.min(d.h - r, o.y)); const hit = x !== o.x || y !== o.y; o.x = x; o.y = y; return hit; };
const barrel = (d: Yard, o: { x: number; y: number }, r: number): boolean => { let hit = false; for (const [x, y] of d.barrels) { const a = o.x - x, b = o.y - y, l = Math.hypot(a, b) || 0.01, m = r + 0.42; if (l < m) { o.x = x + (a / l) * m; o.y = y + (b / l) * m; hit = true; } } return hit; };
/** Around the row of barrels: the end of the row to head for, when it lies between here and there. */
const detour = (d: Yard, x: number, y: number, a: number, b: number): [number, number] | null => { if (!d.barrels.length) return null; const Y = d.barrels[0][1], l = d.barrels[0][0] - 1.1, r = d.barrels[d.barrels.length - 1][0] + 1.1; if ((y - Y) * (b - Y) > 0) return null; const k = (Y - y) / (b - y || 0.01), at = x + (a - x) * k; if (at < l + 0.1 || at > r - 0.1) return null; const left = Math.abs(x - l) + Math.abs(a - l) < Math.abs(x - r) + Math.abs(a - r); return Math.abs(y - Y) < 0.5 ? null : [left ? l : r, Y + Math.sign(y - Y) * (Math.abs(x - (left ? l : r)) < 0.35 ? -0.8 : 0.75)]; };
const up = (m: Man): boolean => m.down < 0;
function hurt(d: Yard, m: Man, f: Foe, hook = false): void { if (m.safe > 0 || !up(m) || m.dash > 0) return; m.hearts--; m.safe = 1.3; m.sit = 1; m.hold = false; m.wind = 0; d.said.push({ k: hook ? 'hook' : 'hurt', x: m.x, y: m.y, foe: f.k, role: m.role }); const x = m.x - f.x, y = m.y - f.y, l = Math.hypot(x, y) || 1; m.x += (x / l) * 0.7; m.y += (y / l) * 0.7; wall(d, m, 0.45); if (m.hearts <= 0) { m.hearts = 0; m.down = 0; d.said.push({ k: 'down', x: m.x, y: m.y, role: m.role }); } }
const facing = (m: Man, x: number, y: number, least: number): boolean => { const a = x - m.x, b = y - m.y, l = Math.hypot(a, b) || 1; return (a * m.fx + b * m.fy) / l > least; };

export function step(d: Yard, hands: Record<Role, Hand>, dt: number): void {
  if (d.mode !== 'play') return; d.time += dt; const { hammer: h, anvil: a } = d.men;
  for (const m of [h, a]) {
    const w = hands[m.role]; m.safe = Math.max(0, m.safe - dt); m.sit = Math.max(0, m.sit - dt); m.rest = Math.max(0, m.rest - dt); let l = Math.hypot(w.mx, w.my), x = l > 1 ? w.mx / l : w.mx, y = l > 1 ? w.my / l : w.my; if (l < 0.15) { l = 0; x = y = 0; } m.go = false;
    if (!up(m)) { m.down += dt; const o = m === h ? a : h; if (up(o) && Math.hypot(o.x - m.x, o.y - m.y) < 1.1) { if (d.saves > 0) { d.saves--; m.down = -1; m.hearts = 1; m.safe = 2; d.said.push({ k: 'up', x: m.x, y: m.y, role: m.role, n: d.saves }); } else m.down = 99; } if (m.down > 8 || !up(o)) { d.mode = 'again'; d.said.push({ k: 'again', x: m.x, y: m.y }); return; } continue; }
    const can = m.sit <= 0, v = speedOf(m.role, d.gear);
    if (m === h) {
      if (h.dash > 0) { h.dash -= dt; h.x += h.fx * 10 * dt; h.y += h.fy * 10 * dt; const hitWall = wall(d, h, 0.45) || barrel(d, h, 0.35); const f = d.foes.filter((q) => q.st !== 'land' && q.st !== 'fly' && Math.hypot(q.x - h.x, q.y - h.y) < 0.95).sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; if (f) { launch(d, f); h.dash = 0; h.rest = 0.8 - 0.08 * d.gear.heavy; } else if (hitWall || h.dash <= 0) { h.dash = 0; h.rest = 0.8 - 0.08 * d.gear.heavy; } h.go = true; continue; }
      if (h.wind > 0) { h.wind -= dt; if (h.wind <= 0) { h.wind = 0; h.dash = 0.27; h.safe = Math.max(h.safe, 0.3); d.said.push({ k: 'butt', x: h.x, y: h.y }); } continue; }
      if (w.press && can && h.rest <= 0) { const q = aim(d); if (q) { h.fx = (q.foe.x - h.x) / (Math.hypot(q.foe.x - h.x, q.foe.y - h.y) || 1); h.fy = (q.foe.y - h.y) / (Math.hypot(q.foe.x - h.x, q.foe.y - h.y) || 1); } h.wind = 0.25; continue; }
      if (can && l) { const k = h.rest > 0 ? 0.35 : 1; h.x += x * v * k * dt; h.y += y * v * k * dt; h.fx = x / l; h.fy = y / l; h.go = true; }
    } else {
      const hold = w.act && can; if (hold && !a.hold) { a.held = 0; d.said.push({ k: 'firm', x: a.x, y: a.y }); if (!l) { const f = near(d, a); if (f) { const q = Math.hypot(f.x - a.x, f.y - a.y) || 1; a.fx = (f.x - a.x) / q; a.fy = (f.y - a.y) / q; } } } a.hold = hold; if (hold) { a.held += dt; if (l) turn(a, x / l, y / l, 7 * dt); else { const f = near(d, a); if (f) { const q = Math.hypot(f.x - a.x, f.y - a.y) || 1; turn(a, (f.x - a.x) / q, (f.y - a.y) / q, 2.2 * dt); } } } else if (can && l) { a.x += x * v * dt; a.y += y * v * dt; a.fx = x / l; a.fy = y / l; a.go = true; }
    }
    wall(d, m, 0.45); barrel(d, m, 0.35);
  }
  for (const f of [...d.foes]) act(d, f, dt);
  if (!d.foes.length) { d.t -= dt; if (d.t <= 0) { if (d.wave + 1 >= d.waves.length) { d.mode = 'clear'; d.said.push({ k: 'clear', x: a.x, y: a.y }); } else { drop(d); d.t = 0.9; } } }
}
const turn = (m: Man, x: number, y: number, most: number): void => { const a = Math.atan2(m.fy, m.fx); let b = Math.atan2(y, x) - a; while (b > Math.PI) b -= 6.2832; while (b < -Math.PI) b += 6.2832; const c = a + Math.max(-most, Math.min(most, b)); m.fx = Math.cos(c); m.fy = Math.sin(c); };
/** What the shield turns to by itself: something that flies or is about to strike first, else the nearest. */
const near = (d: Yard, a: Man): Foe | null => { let b: Foe | null = null, q = 99; for (const f of d.foes) { if (f.st === 'land') continue; const l = Math.hypot(f.x - a.x, f.y - a.y), v = f.st === 'fly' ? l - 6 : f.st === 'raise' ? l - 3 : l; if (v < q) { q = v; b = f; } } return b; };

function launch(d: Yard, f: Foe): void {
  const h = d.men.hammer, a = d.men.anvil; h.fx = (f.x - h.x) / (Math.hypot(f.x - h.x, f.y - h.y) || 1); h.fy = (f.y - h.y) / (Math.hypot(f.x - h.x, f.y - h.y) || 1); let ux = h.fx, uy = h.fy; const ax = a.x - f.x, ay = a.y - f.y, al = Math.hypot(ax, ay) || 1, far = farOf(d, f.k); if ((ax * ux + ay * uy) / al > 0.985 && al < far + 0.9 && up(a)) { ux = ax / al; uy = ay / al; } d.tries += 0; let n = 0;
  // Whatever stands in the way on the same line is taken along.
  for (const o of d.foes) { if (o.st === 'land' || o.st === 'fly') continue; const x = o.x - f.x, y = o.y - f.y, along = x * ux + y * uy; if (o !== f && (along < -0.2 || along > far || Math.abs(x * uy - y * ux) > BESIDE(d.gear))) continue; if (o !== f && up(a) && along > (a.x - f.x) * ux + (a.y - f.y) * uy) continue; o.st = 'fly'; o.vx = ux; o.vy = uy; o.left = (o === f ? far : Math.max(1.2, far - along)); o.missed = true; o.ox = o.x; o.oy = o.y; n++; }
  d.said.push({ k: 'fly', x: f.x, y: f.y, foe: f.k, n }); d.hits = 0;
}
function act(d: Yard, f: Foe, dt: number): void {
  const K = KINDS[f.k], { hammer: h, anvil: a } = d.men; f.t = Math.max(0, f.t - dt);
  if (f.st === 'land') { if (f.t <= 0) f.st = 'walk'; return; } f.age += dt; const angry = f.age > K.rage;
  if (f.st === 'fly') {
    const v = 3 + 9 * Math.min(1, f.left / 2.4), go = Math.min(f.left, v * dt); f.x += f.vx * go; f.y += f.vy * go; f.left -= go;
    if (up(a) && Math.hypot(f.x - a.x, f.y - a.y) < halfOf(d.gear) + 0.35 && (a.x - f.x) * f.vx + (a.y - f.y) * f.vy > -0.2) {
      if (a.hold && facing(a, f.x, f.y, 0.2)) { const n = forceOf(d.gear, f.k); f.hp -= n; f.missed = false; d.hits++; d.said.push({ k: 'ring', x: f.x, y: f.y, foe: f.k, n: d.hits }); if (f.hp <= 0) { d.broken++; d.foes.splice(d.foes.indexOf(f), 1); d.said.push({ k: 'break', x: f.x, y: f.y, foe: f.k, n: d.hits }); if (d.hits === 3) d.said.push({ k: 'row', x: a.x, y: a.y }); return; } f.st = 'daze'; f.t = 1.2; f.next = Math.max(f.next, 0.9); f.x = a.x + a.fx * (halfOf(d.gear) + 0.3); f.y = a.y + a.fy * (halfOf(d.gear) + 0.3); wall(d, f, 0.5); return; }
      hurt(d, a, f); f.st = 'daze'; f.t = 0.5; return;
    }
    if (wall(d, f, 0.5) || barrel(d, f, 0.45) || f.left <= 0.02) { if (f.missed) d.said.push({ k: 'miss', x: f.x, y: f.y, foe: f.k, ox: f.ox, oy: f.oy }); f.st = 'daze'; f.t = 0.55; } return;
  }
  if (f.st === 'daze') { if (f.t <= 0) f.st = 'walk'; return; }
  const own = d.men[f.on], other = f.on === 'hammer' ? a : h, m = up(own) ? own : other, x = m.x - f.x, y = m.y - f.y, l = Math.hypot(x, y) || 0.01; f.next -= dt * (angry ? 2 : 1);
  if (f.st === 'raise') { if (f.t <= 0) { f.st = 'walk'; f.next = K.rest * (0.85 + rnd(d) * 0.3); if (l < K.reach + (f.k === 'rack' ? 0 : 0.2)) { if (m === a && a.hold && facing(a, f.x, f.y, 0.25)) { d.said.push({ k: 'block', x: (f.x + a.x) / 2, y: (f.y + a.y) / 2, foe: f.k }); f.st = 'daze'; f.t = 0.5; } else hurt(d, m, f, f.k === 'rack' && m === a); } } return; }
  f.fx = x / l; f.fy = y / l; if (l < K.reach && f.next <= 0 && d.foes.some((o) => o !== f && o.on2 === m.role && o.st === 'raise')) f.next = 0.35; if (l < K.reach && f.next <= 0) { f.on2 = m.role; f.st = 'raise'; f.t = f.k === 'rack' ? 0.9 : 0.62 * (angry ? 0.85 : 1); d.said.push({ k: 'raise', x: f.x, y: f.y, foe: f.k }); return; }
  const stop = f.k === 'rack' ? 1.9 : 0.85; if (l > stop) { const v = K.speed * (angry ? 1.25 : 1); let gx = x / l, gy = y / l; const way = detour(d, f.x, f.y, m.x, m.y); if (way) { const e = Math.hypot(way[0] - f.x, way[1] - f.y) || 1; gx = (way[0] - f.x) / e; gy = (way[1] - f.y) / e; } for (const o of d.foes) { if (o === f || o.st === 'fly') continue; const p = f.x - o.x, q = f.y - o.y, e = Math.hypot(p, q) || 0.01; if (e < 0.85) { gx += (p / e) * 0.9; gy += (q / e) * 0.9; } } f.x += gx * v * dt; f.y += gy * v * dt; } wall(d, f, 0.5); barrel(d, f, 0.42);
}

/** Between two yards: two hearts each, the rest is full again. */
export function onward(d: Yard, seed: number): Yard { const n = newYard(d.street, d.yard + 1, d.gear, seed), most = heartsOf(d.gear); for (const r of ['hammer', 'anvil'] as Role[]) n.men[r].hearts = Math.min(most, Math.max(1, d.men[r].hearts) + 2); return n; }
export const pay = (street: number, first: boolean): number => (first ? STREETS[street].parts : Math.round(STREETS[street].parts * 0.4));

// ───────── The mason, and made-up players for the checking script ─────────
export interface Mind { react: number; sure: number; /** Error of the line, in radians. */ off: number }
export const MINDS: Record<'good' | 'usual' | 'weak' | 'mason', Mind> = { good: { react: 0.14, sure: 0.97, off: 0.04 }, usual: { react: 0.28, sure: 0.86, off: 0.11 }, weak: { react: 0.42, sure: 0.68, off: 0.2 }, mason: { react: 0.24, sure: 0.92, off: 0.06 } };
/** A wish of the friend: come here, or this one, or as you like. */
export interface Order { k: 'free' | 'here' | 'that' | 'follow'; x: number; y: number; id: number }
export interface Brain { t: number; pick: number; err: number; side: number; seen: number; will: boolean; wait: number; hold: number; r: number }
export const newBrain = (seed: number): Brain => ({ t: 0, pick: -1, err: 0, side: 1, seen: -1, will: true, wait: 0, hold: 0, r: seed });
const roll = (b: Brain): number => { b.r = (Math.imul(b.r, 1103515245) + 12345) & 0x7fffffff; return b.r / 0x7fffffff; };
const DIST = (d: Yard, k: Kind): number => Math.max(1.5, Math.min(3.4, farOf(d, k) * 0.62));
export function think(d: Yard, role: Role, m: Mind, b: Brain, dt: number, order: Order = { k: 'free', x: 0, y: 0, id: 0 }): Hand {
  const me = d.men[role], o = d.men[role === 'hammer' ? 'anvil' : 'hammer'], w: Hand = { mx: 0, my: 0, act: false }; if (!up(me)) return w; b.t -= dt; b.wait -= dt; b.hold -= dt; const to = (x: number, y: number, near = 0.15): boolean => { const way = detour(d, me.x, me.y, x, y); if (way) { x = way[0]; y = way[1]; near = 0.05; } const a = x - me.x, c = y - me.y, l = Math.hypot(a, c); if (l < near) return true; const k = Math.min(1, l / 0.4); w.mx = (a / l) * k; w.my = (c / l) * k; return false; };
  if (!up(o) && d.saves > 0) { to(o.x, o.y, 0.3); return w; }
  const awake = d.foes.filter((f) => f.st !== 'land'); if (b.t <= 0) { b.t = m.react + 0.15; b.err = (roll(b) - 0.5) * 2 * m.off; const list = awake.filter((f) => f.st !== 'fly'), cost = (f: Foe): number => { const a = d.men.anvil, h = d.men.hammer; return Math.hypot(f.x - h.x, f.y - h.y) * 0.7 + Math.hypot(f.x - a.x, f.y - a.y) * 0.6 - (f.st === 'daze' && f.t > 0.5 ? 2 : 0) - (f.age > KINDS[f.k].rage ? 1 : 0) + (f.k === 'stove' ? 3 : 0) - (f.id === b.pick ? 1.2 : 0); }; list.sort((p, q) => cost(p) - cost(q)); const want = order.k === 'that' ? list.find((f) => f.id === order.id) : null; b.pick = (want ?? list[0])?.id ?? -1; }
  // Something is about to strike me
  const blow = awake.find((f) => f.st === 'raise' && Math.hypot(f.x - me.x, f.y - me.y) < KINDS[f.k].reach + 0.35); if (blow && b.seen !== blow.id * 1000 + Math.floor(blow.age * 2)) { if (b.seen < 0 || Math.floor(b.seen / 1000) !== blow.id) { b.will = roll(b) < m.sure; b.wait = m.react * (0.8 + roll(b) * 0.4); } b.seen = blow.id * 1000 + Math.floor(blow.age * 2); } if (!blow) b.seen = -1;
  const f = awake.find((q) => q.id === b.pick), fly = awake.find((q) => q.st === 'fly');
  if (role === 'anvil') {
    if (fly) { w.act = b.will || roll(b) < 0.5 || me.hold; const l = Math.hypot(fly.x - me.x, fly.y - me.y) || 1; w.mx = (fly.x - me.x) / l; w.my = (fly.y - me.y) / l; if (w.act) return w; }
    if (blow && b.will && b.wait < 0) { w.act = true; const l = Math.hypot(blow.x - me.x, blow.y - me.y) || 1; w.mx = (blow.x - me.x) / l; w.my = (blow.y - me.y) / l; return w; }
    if (o.wind > 0 || o.dash > 0) { w.act = roll(b) < 0.9 || me.hold; if (w.act) return w; }
    if (order.k === 'here') { if (to(order.x, order.y, 0.2)) w.act = true; return w; } if (order.k === 'follow') { to(o.x - o.fx * 1.6, o.y - o.fy * 1.6, 0.5); return w; }
    if (!f) { to(d.w / 2 + 1.5, d.h / 2, 0.6); return w; }
    let ux = f.x - o.x, uy = f.y - o.y; const l = Math.hypot(ux, uy) || 1; ux /= l; uy /= l; const g = Math.atan2(uy, ux) + b.err, far = DIST(d, f.k); let x = f.x + Math.cos(g) * far, y = f.y + Math.sin(g) * far; x = Math.max(0.8, Math.min(d.w - 0.8, x)); y = Math.max(0.8, Math.min(d.h - 0.8, y)); if (d.barrels.length && Math.abs(x - 8) < 3 && (y - 6) * (f.y - 6) < 0) y = 6 + Math.sign(f.y - 6) * 1; const e = Math.hypot(x - me.x, y - me.y), sees = Math.hypot(f.x - me.x, f.y - me.y); if (e < (me.hold ? 0.75 : 0.3) && sees > 1) { w.act = true; } else { around(d, me, f, x, y, b, w, to); } return w;
  }
  if (blow && b.will && b.wait < 0 && me.rest <= 0.2) { const l = Math.hypot(me.x - blow.x, me.y - blow.y) || 1; w.mx = (me.x - blow.x) / l; w.my = (me.y - blow.y) / l; if (me.x < 1 || me.x > d.w - 1) w.my = Math.sign(d.h / 2 - me.y) || 1; if (me.y < 1 || me.y > d.h - 1) w.mx = Math.sign(d.w / 2 - me.x) || 1; return w; }
  if (order.k === 'follow') { to(o.x - 1.5, o.y, 0.5); return w; } if (!f) { to(d.w / 2 - 1.5, d.h / 2, 0.6); return w; } if (f.st === 'fly') return w;
  let ux = o.x - f.x, uy = o.y - f.y; const l = Math.hypot(ux, uy) || 1; ux /= l; uy /= l; const g = Math.atan2(uy, ux) + b.err, x = Math.max(0.6, Math.min(d.w - 0.6, f.x - Math.cos(g) * 1.35)), y = Math.max(0.6, Math.min(d.h - 0.6, f.y - Math.sin(g) * 1.35)); const hx = f.x - me.x, hy = f.y - me.y, hl = Math.hypot(hx, hy) || 1, off = Math.abs((ux * hy - uy * hx) / hl), front = (ux * hx + uy * hy) / hl;
  const ready = o.hold || o.held > 0.3 || roll(b) < 0.02; if (me.rest <= 0 && hl < 2.4 && front > 0.9 && off < 0.1 + m.off && l < farOf(d, f.k) + 0.5 && l > 0.9 && ready && up(o)) { if (b.wait < -m.react * 0.6) { me.fx = hx / hl; me.fy = hy / hl; w.press = true; w.act = true; b.wait = 0.3; return w; } } else around(d, me, f, x, y, b, w, to); return w;
}
/** Goes to a place without walking through the thing in question. */
function around(d: Yard, me: Man, f: Foe, x: number, y: number, b: Brain, w: Hand, to: (x: number, y: number, n?: number) => boolean): void { const a = f.x - me.x, c = f.y - me.y, l = Math.hypot(a, c) || 1, gx = x - me.x, gy = y - me.y, g = Math.hypot(gx, gy) || 1, ahead = (a * gx + c * gy) / (l * g); if (l < 2.1 && l < g + 0.4 && ahead > 0.35) { const cross = a * gy - c * gx; let s = cross > 0 ? 1 : -1; const px = f.x + (-c / l) * 1.5 * s, py = f.y + (a / l) * 1.5 * s; if (px < 0.6 || py < 0.6 || px > d.w - 0.6 || py > d.h - 0.6) s = -s; w.mx = (-c / l) * s * 0.95 + (a / l) * 0.12; w.my = (a / l) * s * 0.95 + (c / l) * 0.12; if (l < 1.15) { w.mx -= (a / l) * 0.6; w.my -= (c / l) * 0.6; } return; } void b; to(x, y, 0.12); }

/** A whole yard by two made-up players; `slow` = seconds a command to the mason takes. */
export function playYard(street: number, yard: number, gear: Gear, hammer: Mind, anvil: Mind, seed: number, hearts?: Record<Role, number>): Yard { const d = newYard(street, yard, gear, seed), a = newBrain(seed * 3 + 1), b = newBrain(seed * 5 + 2), dt = 1 / 30; if (hearts) { d.men.hammer.hearts = hearts.hammer; d.men.anvil.hearts = hearts.anvil; } for (let i = 0; i < 30 * 240 && d.mode === 'play'; i++) { d.said.length = 0; const A = think(d, 'hammer', hammer, a, dt), B = think(d, 'anvil', anvil, b, dt); step(d, { hammer: A, anvil: B }, dt); } return d; }
export function playStreet(street: number, gear: Gear, hammer: Mind, anvil: Mind, seed: number): { won: boolean; time: number; yard: number } { let time = 0, hearts: Record<Role, number> | undefined; const n = STREETS[street].yards.length; for (let y = 0; y < n; y++) { const d = playYard(street, y, gear, hammer, anvil, seed + y * 7919, hearts); time += d.time; if (d.mode !== 'clear') return { won: false, time, yard: y }; const most = heartsOf(gear); hearts = { hammer: Math.min(most, Math.max(1, d.men.hammer.hearts) + 2), anvil: Math.min(most, Math.max(1, d.men.anvil.hearts) + 2) }; } return { won: true, time, yard: n }; }

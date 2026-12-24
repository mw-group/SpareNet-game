// A street without a screen: seven corks, who has them, who wants them. Lengths in cells (16 x 10), y runs down.
import { full, SQUARE, type Street, TOWNS } from './towns';

export type Kind = 'folk' | 'stout' | 'quick' | 'thief' | 'parasol' | 'twogun' | 'hatter' | 'twin' | 'mayor';
export interface Spec { hats: number; walk: number; aim: number; spread: number; hold: number }
export const SPEC: Record<Kind, Spec> = {
  folk: { hats: 1, walk: 2.3, aim: 1.0, spread: 9, hold: 1 }, stout: { hats: 2, walk: 1.8, aim: 1.1, spread: 7, hold: 1 }, quick: { hats: 1, walk: 2.6, aim: 0.6, spread: 9, hold: 1 }, thief: { hats: 1, walk: 3.0, aim: 99, spread: 0, hold: 3 },
  parasol: { hats: 1, walk: 2.0, aim: 1.1, spread: 8, hold: 1 }, twogun: { hats: 1, walk: 2.5, aim: 0.8, spread: 8, hold: 2 }, hatter: { hats: 6, walk: 2.5, aim: 0.8, spread: 6, hold: 1 }, twin: { hats: 4, walk: 2.7, aim: 0.65, spread: 6, hold: 2 }, mayor: { hats: 10, walk: 2.4, aim: 0.7, spread: 5, hold: 2 },
};
export const KINDS = Object.keys(SPEC) as Kind[];
export const isStar = (k: Kind): boolean => k === 'hatter' || k === 'twin' || k === 'mayor';
export const WIDE = 16, HIGH = 10, FAST = 14, BODY = 0.5, ROLL = 0.35, REST = 0.9, GAP = 0.45, SAFE = 1.5, SOON = 9, LATE = 12, TRAIN = 20, BELL = 3;

export interface Gear { band: number; shoes: number; roll: number; pocket: number; ricochet: number }
export const NO_GEAR: Gear = { band: 0, shoes: 0, roll: 0, pocket: 0, ricochet: 0 };
export interface Part { id: keyof Gear; prices: number[]; from: number }
/** `from`: towns won before the shop offers it. */
export const PARTS: Part[] = [{ id: 'band', prices: [60, 130, 240], from: 0 }, { id: 'shoes', prices: [70, 160, 280], from: 0 }, { id: 'roll', prices: [80, 180, 320], from: 1 }, { id: 'pocket', prices: [90, 260], from: 2 }, { id: 'ricochet', prices: [150, 300], from: 4 }];
export const hatsOf = (g: Gear): number => 4 + g.band;
export const streetPay = (town: number): number => 15 + 3 * town;

/** Where a cork is: in the air, rolling, lying, thrown by the crowd, under a stall, in the well, on the train. Held corks are only counted. */
export interface Cork { id: number; x: number; y: number; vx: number; vy: number; st: 'fly' | 'roll' | 'rest' | 'crowd' | 'under' | 'well' | 'train'; by: number; left: number; far: number; wait: number; turned: boolean }
export interface Man {
  id: number; kind: Kind; x: number; y: number; hats: number; held: number; face: number; walks: boolean;
  /** Seconds: raising the gun, dazed, still coming in, with full pockets, until the next shot, until a new place to stroll to. */
  aim: number; stun: number; born: number; full: number; next: number; idle: number;
  /** The cork it runs for; the place it strolls to; the direction of the coming shot, fixed at the last moment. */
  want: number; px: number; py: number; ang: number; locked: boolean; stow: number; lost: number;
}
/** A hat kicked by the hatter: a cover that slides for a moment. */
export interface Block { x: number; y: number; vx: number; vy: number; t: number }
export type Happening =
  | { what: 'pick'; who: number; x: number; y: number } | { what: 'pop'; who: number; x: number; y: number; ang: number } | { what: 'hat'; who: number; kind: Kind | null; x: number; y: number; ang: number; left: number } | { what: 'out'; who: number; kind: Kind; x: number; y: number; ang: number }
  | { what: 'tock'; x: number; y: number } | { what: 'brim'; who: number; kind: Kind } | { what: 'shield'; x: number; y: number } | { what: 'come'; who: number; kind: Kind } | { what: 'roll' } | { what: 'catch' } | { what: 'fall'; x: number; y: number; tx: number; ty: number }
  | { what: 'look'; who: number } | { what: 'bray'; who: number } | { what: 'bell' } | { what: 'train' } | { what: 'spill'; x: number; y: number; n: number } | { what: 'rule'; rule: number } | { what: 'won' | 'lost' };

export interface World {
  town: number; street: number; seed: number; ids: number; t: number; over: '' | 'won' | 'lost'; n: number;
  grid: string[]; version: number; rain: boolean; night: boolean; rails: number[]; train: number; belled: boolean;
  me: { x: number; y: number; hats: number; held: number; face: number; roll: number; rest: number; rx: number; ry: number; safe: number; wait: number; full: number; walks: boolean; shoved: number };
  corks: Cork[]; men: Man[]; blocks: Block[]; queue: Kind[]; alive: number; spawn: number; keen: number;
  down: number; lostHats: number; shots: number; caught: number; hats: Partial<Record<Kind, number>>; gear: Gear; endless: boolean; rule: number; noPick: boolean; events: Happening[];
}

export function random(w: World): number { w.seed = (Math.imul(w.seed, 1664525) + 1013904223) >>> 0; return (w.seed >>> 8) / 2 ** 24; }
const norm = (a: number): number => Math.atan2(Math.sin(a), Math.cos(a)), hyp = Math.hypot;
const gauss = (w: World): number => (random(w) + random(w) + random(w) + random(w) - 2) * 1.73;
const SOLID = '#otcWmMkb', cell = (w: World, x: number, y: number): string => w.grid[Math.floor(y)]?.[Math.floor(x)] ?? '#';
const post = (c: string, x: number, y: number): boolean => c === 'p' && Math.abs((x % 1) - 0.5) < 0.24 && Math.abs((y % 1) - 0.5) < 0.24;
/** Whether a cork cannot be here; whether a person cannot walk through this cell. */
const stops = (w: World, x: number, y: number): boolean => { if (x < 0 || y < 0 || x >= WIDE || y >= HIGH) return true; const c = cell(w, x, y); return SOLID.includes(c) || post(c, x, y); };
export const shut = (w: World, i: number, j: number): boolean => { const c = w.grid[j]?.[i] ?? '#'; return SOLID.includes(c) || c === 'p' || c === 'w' || c === '/' || c === '\\'; };

/** Everybody a town sends, in the order they come; the one with a name comes last. */
export function crowdOf(town: number, street: number): Kind[] {
  const all: Kind[] = [], stars: Kind[] = []; for (const [k, n] of Object.entries(TOWNS[town].people) as [Kind, number][]) if (isStar(k)) stars.push(k); else for (let i = 0; i < n; i++) all.push(k);
  // Mixed by fixed steps, so that a town is the same for everybody.
  let s = town * 97 + 13; for (let i = all.length - 1; i > 0; i--) { s = (s * 73 + 41) % 1009; const j = s % (i + 1); [all[i], all[j]] = [all[j], all[i]]; }
  const a = Math.round(all.length * 0.28), b = Math.round(all.length * 0.6); return street === 0 ? all.slice(0, a) : street === 1 ? all.slice(a, b) : [...all.slice(b), ...stars.flatMap((k) => (k === 'twin' ? [k, k] : [k]))];
}

const SPOTS: Record<string, [number, number][]> = { top: [[2, 0], [4, 1], [6, 0], [8, 1], [10, 0], [12, 1], [14, 0]], sides: [[1, 2], [2, 5], [1, 8], [14, 2], [13, 5], [14, 8], [8, 1]], about: [[4, 7], [11, 7], [8, 6], [3, 3], [12, 3], [6, 2], [9, 2]] };
function open(street: Street, gear: Gear, seed: number, n: number, hats: number): World {
  const w: World = {
    town: 0, street: 0, seed: seed >>> 0, ids: 1, t: 0, over: '', n, grid: full(street.map), version: 0, rain: false, night: false, rails: [], train: -1, belled: false,
    me: { x: 8, y: 8.5, hats, held: 0, face: -Math.PI / 2, roll: 0, rest: 0, rx: 0, ry: 0, safe: 0, wait: 0, full: 0, walks: false, shoved: 0 },
    corks: [], men: [], blocks: [], queue: [], alive: 3, spawn: 0.6, keen: 0, down: 0, lostHats: 0, shots: 0, caught: 0, hats: {}, gear, endless: false, rule: 0, noPick: false, events: [],
  };
  w.grid.forEach((r, j) => { if (r.includes('=')) w.rails.push(j); });
  const well = street.corks === 'well', spots = SPOTS[street.corks ?? 'about'] ?? SPOTS.about;
  for (let i = 0; i < n; i++) { let [x, y] = spots[i % 7]; while (shut(w, x, y)) x = (x + 1) % WIDE; w.corks.push({ id: i, x: x + 0.5, y: y + 0.5, vx: 0, vy: 0, st: well ? 'well' : 'rest', by: -1, left: 0, far: 0, wait: well ? 0.6 + i * 1.3 : 0, turned: false }); }
  return w;
}
export function openStreet(town: number, street: number, gear: Gear, hats: number, seed = 1): World {
  const t = TOWNS[town], w = open(t.streets[street], gear, seed, 7, hats); w.town = town; w.street = street; w.queue = crowdOf(town, street); w.alive = t.alive; w.keen = town / 13; w.rain = !!t.rain; w.night = !!t.night; if (w.rails.length) w.train = TRAIN - 8; return w;
}
export type Odd = 'three' | 'five' | 'quick' | 'catch';
export function openFair(gear: Gear, seed: number, odd?: Odd): World {
  const w = open(SQUARE, gear, seed, odd === 'three' ? 3 : odd === 'five' ? 5 : 7, hatsOf(gear)); w.town = -1; w.endless = !odd; w.alive = 4; w.keen = 0.5; w.noPick = odd === 'catch';
  if (odd) for (let i = 0; i < (odd === 'catch' ? 18 : 36); i++) w.queue.push(odd === 'quick' ? 'quick' : (['folk', 'quick', 'stout', 'folk', 'twogun', 'quick'] as Kind[])[i % 6]);
  return w;
}
export const pocketOf = (w: World): number => 2 + w.gear.pocket;
export const speedOf = (w: World): number => 3.4 * (1 + 0.07 * w.gear.shoes) * (1 - 0.05 * w.me.held);
/** Must always be w.n. */
export const count = (w: World): number => w.corks.length + w.me.held + w.men.reduce((n, m) => n + m.held + m.stow, 0);

// ───────── Ways ─────────

/** Straight line for a cork (`walk` false: fences are open) or for a person (true). Sheets stop the eye if `eye`. */
export function clear(w: World, x: number, y: number, tx: number, ty: number, walk = false, eye = false): boolean {
  const d = hyp(tx - x, ty - y), n = Math.ceil(d / 0.2);
  for (let i = 1; i < n; i++) { const px = x + ((tx - x) * i) / n, py = y + ((ty - y) * i) / n, c = cell(w, px, py); if (walk ? shut(w, Math.floor(px), Math.floor(py)) : stops(w, px, py) || c === '/' || c === '\\') return false; if (eye && c === 's') return false; }
  if (walk && d > 0.4) { const ox = ((ty - y) / d) * 0.3, oy = ((x - tx) / d) * 0.3; for (const k of [-1, 1]) for (let i = 1; i < n; i++) if (shut(w, Math.floor(x + ((tx - x) * i) / n + ox * k), Math.floor(y + ((ty - y) * i) / n + oy * k))) return false; }
  return true;
}
const ways = new WeakMap<World, { version: number; at: Map<number, Int16Array> }>();
function wayTo(w: World, i: number, j: number): Int16Array {
  let m = ways.get(w); if (!m || m.version !== w.version) { m = { version: w.version, at: new Map() }; ways.set(w, m); }
  const key = j * WIDE + i, had = m.at.get(key); if (had) return had;
  const d = new Int16Array(WIDE * HIGH).fill(999), q = [key]; d[key] = 0;
  for (let h = 0; h < q.length; h++) { const a = q[h], x = a % WIDE, y = (a - x) / WIDE; for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + u, ny = y + v, b = ny * WIDE + nx; if (nx < 0 || ny < 0 || nx >= WIDE || ny >= HIGH || d[b] !== 999 || shut(w, nx, ny)) continue; d[b] = d[a] + 1; q.push(b); } }
  m.at.set(key, d); return d;
}
/** The direction to walk from here to there, round the houses. */
export function lead(w: World, x: number, y: number, tx: number, ty: number): [number, number] {
  const d = hyp(tx - x, ty - y) || 1; if (clear(w, x, y, tx, ty, true)) return [(tx - x) / d, (ty - y) / d];
  const i = Math.floor(x), j = Math.floor(y), way = wayTo(w, Math.floor(tx), Math.floor(ty)); let bx = tx, by = ty, least = way[j * WIDE + i] ?? 999;
  for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const nx = i + u, ny = j + v; if (nx < 0 || ny < 0 || nx >= WIDE || ny >= HIGH || shut(w, nx, ny) || (u && v && (shut(w, nx, j) || shut(w, i, ny)))) continue; const k = way[ny * WIDE + nx] - (u && v ? 0.5 : 0); if (k < least) { least = k; bx = nx + 0.5; by = ny + 0.5; } }
  const q = hyp(bx - x, by - y) || 1; return [(bx - x) / q, (by - y) / q];
}
/** Moves a person, who slides along walls. */
function walk(w: World, p: { x: number; y: number }, dx: number, dy: number): void {
  const r = 0.28, ok = (x: number, y: number): boolean => { if (x < r || y < r || x > WIDE - r || y > HIGH - r) return false; for (const u of [-r, r]) for (const v of [-r, r]) if (shut(w, Math.floor(x + u), Math.floor(y + v))) return false; return true; };
  if (ok(p.x + dx, p.y)) p.x += dx; if (ok(p.x, p.y + dy)) p.y += dy;
  if (!ok(p.x, p.y)) { const [i, j] = [Math.floor(p.x), Math.floor(p.y)]; if (shut(w, i, j)) { const d = lead(w, p.x, p.y, 8, 8.5); p.x += d[0] * 0.05; p.y += d[1] * 0.05; } else { p.x += (i + 0.5 - p.x) * 0.1; p.y += (j + 0.5 - p.y) * 0.1; } }
}

// ───────── Corks ─────────

const fresh = (w: World): Cork => ({ id: 100 + w.ids++, x: 0, y: 0, vx: 0, vy: 0, st: 'rest', by: -1, left: 0, far: 0, wait: 0, turned: false });
function launch(c: Cork, x: number, y: number, ang: number, speed: number, st: Cork['st'], by = -1, left = 0): Cork { return Object.assign(c, { x, y, vx: Math.cos(ang) * speed, vy: Math.sin(ang) * speed, st, by, left, far: 0, wait: 0, turned: false }); }
/** A cork leaves a pocket and lies about near somebody. */
const drop = (w: World, x: number, y: number): void => { w.corks.push(launch(fresh(w), x, y, random(w) * 6.283, 2.5 + random(w) * 3, 'roll')); };
/** One small step; says whether something was in the way and turns the flight round there. */
function glide(w: World, c: Cork, dt: number): boolean {
  let hit = false; const nx = c.x + c.vx * dt, ny = c.y + c.vy * dt, ch = cell(w, c.x, c.y);
  if (ch === '/' || ch === '\\') { const f = (x: number, y: number): number => { const u = x - Math.floor(c.x), v = y - Math.floor(c.y); return ch === '/' ? u + v - 1 : u - v; }; if (f(c.x, c.y) * f(nx, ny) < 0) { const a = c.vx, s = ch === '/' ? -1 : 1; c.vx = s * c.vy; c.vy = s * a; return true; } }
  if (c.st === 'roll' && cell(w, nx, ny) === 'k') { c.st = 'under'; c.wait = 3; return false; }
  const sx = stops(w, nx, c.y), sy = stops(w, c.x, ny); if (sx) { c.vx = -c.vx; hit = true; } if (sy) { c.vy = -c.vy; hit = true; } if (!sx && !sy && stops(w, nx, ny)) { c.vx = -c.vx; c.vy = -c.vy; hit = true; }
  if (hit) knock(w, nx, ny); else { c.x = nx; c.y = ny; } return hit;
}
const put = (w: World, i: number, j: number, c: string): void => { w.grid[j] = w.grid[j].slice(0, i) + c + w.grid[j].slice(i + 1); };
/** Hat forms fall over when a cork hits them, and somebody sets them up elsewhere. */
function knock(w: World, x: number, y: number): void {
  const i = Math.floor(x), j = Math.floor(y); if (w.grid[j]?.[i] !== 'M') return; let a = 0, b = 0, n = 0;
  do { a = 2 + Math.floor(random(w) * 12); b = 1 + Math.floor(random(w) * 8); } while (n++ < 60 && (w.grid[b][a] !== '.' || hyp(a + 0.5 - w.me.x, b + 0.5 - w.me.y) < 2 || w.men.some((m) => hyp(a + 0.5 - m.x, b + 0.5 - m.y) < 1.2) || w.corks.some((c) => hyp(a + 0.5 - c.x, b + 0.5 - c.y) < 0.9)));
  put(w, i, j, '.'); put(w, a, b, 'M'); w.version++; w.events.push({ what: 'fall', x: i, y: j, tx: a, ty: b });
}
/** Moves a cork through the air or over the ground. True when it touched something. */
function fly(w: World, c: Cork, dt: number): boolean {
  let hit = false; const n = Math.max(1, Math.ceil((hyp(c.vx, c.vy) * dt) / 0.12)), slow = (to: number): void => { const s = to / (hyp(c.vx, c.vy) || 1); c.st = 'roll'; c.by = -1; c.vx *= s; c.vy *= s; };
  for (let i = 0; i < n; i++) if (glide(w, c, dt / n)) { hit = c.turned = true; if (c.st === 'fly') { const glass = cell(w, c.x - Math.sign(c.vx) * 0.6, c.y) === 'm' || cell(w, c.x, c.y - Math.sign(c.vy) * 0.6) === 'm'; if (!glass && c.left-- <= 0) slow(5); } }
  if (c.st === 'fly') { c.far += hyp(c.vx, c.vy) * dt; if (c.far > 11) slow(5.5); }
  else if (c.st === 'roll') { const s = hyp(c.vx, c.vy), wet = w.rain && cell(w, c.x, c.y) !== ',', q = Math.max(0, s - (wet ? 2.4 : 5) * dt); if (q < 0.15) { c.st = 'rest'; c.by = -1; c.vx = c.vy = c.wait = 0; } else { c.vx *= q / s; c.vy *= q / s; } }
  return hit;
}
/** Where a shot of the player's would go: the corners of its way and the place where it comes to lie. Stops at the first person. */
export function preview(w: World, ang: number): { path: [number, number][]; hit: Man | null } {
  const c = launch(fresh(w), w.me.x, w.me.y, ang, FAST, 'fly', 0, 1 + w.gear.ricochet), path: [number, number][] = [[c.x, c.y]], old = { grid: [...w.grid], version: w.version, seed: w.seed, n: w.events.length }; let hit: Man | null = null;
  for (let i = 0; i < 260 && !hit && c.st !== 'rest' && c.st !== 'under'; i++) { const was = c.st; if (fly(w, c, 0.02) || was !== c.st) path.push([c.x, c.y]); hit = (c.st === 'fly' && w.men.find((o) => o.born <= 0 && hyp(o.x - c.x, o.y - c.y) < BODY)) || null; }
  path.push([c.x, c.y]); w.grid = old.grid; w.version = old.version; w.seed = old.seed; w.events.length = old.n; return { path, hit };
}

function hurt(w: World, m: Man, c: Cork | null, ang: number): void {
  m.hats--; m.lost++; w.hats[m.kind] = (w.hats[m.kind] ?? 0) + 1; w.down++; m.aim = m.full = 0; m.locked = false; m.stun = m.kind === 'stout' ? 0.7 : isStar(m.kind) ? 0.35 : 0.45; if (c) launch(c, m.x, m.y, ang + (random(w) - 0.5) * 2, 3 + random(w) * 2, 'roll');
  w.events.push({ what: 'hat', who: m.id, kind: m.kind, x: m.x, y: m.y, ang, left: m.hats }); if (m.held) w.events.push({ what: 'spill', x: m.x, y: m.y, n: m.held }); while (m.held > 0) { m.held--; drop(w, m.x, m.y); }
  // The mayor keeps two in his hats: every third hat gives one back, the last one all.
  if (m.stow && (m.lost % 3 === 0 || m.hats <= 0)) do { m.stow--; drop(w, m.x, m.y); } while (m.hats <= 0 && m.stow > 0);
  if (m.kind === 'hatter' && m.hats > 0) { const a = Math.atan2(w.me.y - m.y, w.me.x - m.x); w.blocks.push({ x: m.x + Math.cos(a) * 0.8, y: m.y + Math.sin(a) * 0.8, vx: Math.cos(a) * 4, vy: Math.sin(a) * 4, t: 1.3 }); }
  if (m.hats <= 0) { w.men.splice(w.men.indexOf(m), 1); w.events.push({ what: 'out', who: m.id, kind: m.kind, x: m.x, y: m.y, ang }); }
}
function lose(w: World, c: Cork | null, ang: number): void {
  const me = w.me; me.hats--; w.lostHats++; me.safe = SAFE; if (c) launch(c, me.x, me.y, ang + (random(w) - 0.5) * 2, 3 + random(w) * 3, 'roll'); w.events.push({ what: 'hat', who: 0, kind: null, x: me.x, y: me.y, ang, left: me.hats }); if (me.hats <= 0) { w.over = 'lost'; w.events.push({ what: 'lost' }); }
}
const take = (w: World, c: Cork): void => { w.me.held++; w.corks.splice(w.corks.indexOf(c), 1); w.events.push({ what: 'pick', who: 0, x: c.x, y: c.y }); };
function middle(w: World): [number, number] { for (const [x, y] of [[8, 5], [7, 5], [8, 6], [7, 3], [8, 7], [5, 5], [8, 2]]) if (!shut(w, x, y)) return [x + 0.5, y + 0.5]; return [8, 8.5]; }

/** What moves a cork that lies: slopes and gutters; after six seconds it finds its own way to the middle of the street. */
function lie(w: World, c: Cork, dt: number): void {
  c.wait += dt; const ch = cell(w, c.x, c.y);
  // Beside a post or behind a slanted board no hand reaches it: it rolls out by itself.
  if (ch === '/' || ch === '\\') { const u = c.x % 1, v = c.y % 1, k = (ch === '/' ? u + v - 1 : u - v) < 0 ? -1 : 1; if (ch === '/' ? u > v === k > 0 : u > 1 - v === k > 0) c.vx = 1.6 * k; else c.vy = 1.6 * (ch === '/' ? k : -k); }
  else if (shut(w, Math.floor(c.x), Math.floor(c.y))) { let least = 9; for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = Math.floor(c.x) + u, y = Math.floor(c.y) + v, d = hyp(x + 0.5 - c.x, y + 0.5 - c.y); if (!shut(w, x, y) && d < least && clear(w, c.x, c.y, x + 0.5, y + 0.5)) { least = d; c.vx = ((x + 0.5 - c.x) / d) * 1.6; c.vy = ((y + 0.5 - c.y) / d) * 1.6; } } }
  else if (ch === 'l' && w.rain) c.vx = -0.7;
  else if (ch === '~') { const side = c.x < 1 || c.x > WIDE - 1; if (side) { if (Math.abs(c.y - 5) < 0.4) c.vx = c.x < 8 ? 1.2 : -1.2; else c.vy = c.y < 5 ? 1.1 : -1.1; } else if (Math.abs(c.x - 8) < 0.4) c.vy = c.y < 5 ? 1.2 : -1.2; else c.vx = c.x < 8 ? 1.1 : -1.1; }
  else if (c.wait > 6 && hyp(c.x - 8, c.y - 5) > 1.6) { const [a, b] = lead(w, c.x, c.y, ...middle(w)); c.vx = a * 0.8; c.vy = b * 0.8; }
  if (c.vx || c.vy) glide(w, c, dt); c.vx = c.vy = 0;
}
function cork(w: World, c: Cork, dt: number): void {
  const me = w.me;
  if (c.st === 'train') return;
  if (c.st === 'well') { c.wait -= dt; if (c.wait <= 0) { let x = 8, y = 5.5; w.grid.forEach((r, j) => { const i = r.indexOf('W'); if (i >= 0) { x = i + 1; y = j + 0.5; } }); const a = random(w) * 6.283; launch(c, x + Math.cos(a) * 1.4, y + Math.sin(a) * 1.1, a, 3 + random(w) * 3, 'roll'); } return; }
  if (c.st === 'under') { c.wait -= dt; if (c.wait <= 0) { let n = 0, a = Math.atan2(c.vy, c.vx); while (n++ < 24 && stops(w, c.x + Math.cos(a) * 1.3, c.y + Math.sin(a) * 1.3)) a += 0.7; launch(c, c.x + Math.cos(a) * 1.3, c.y + Math.sin(a) * 1.3, a, 3, 'roll'); } return; }
  if (c.st === 'rest') lie(w, c, dt);
  else {
    if (fly(w, c, dt)) w.events.push({ what: 'tock', x: c.x, y: c.y });
    if (c.st === 'fly') for (const b of w.blocks) if (hyp(b.x - c.x, b.y - c.y) < 0.6 && (b.x - c.x) * c.vx + (b.y - c.y) * c.vy > 0) { c.vx *= -0.35; c.vy *= -0.35; c.st = 'roll'; w.events.push({ what: 'tock', x: c.x, y: c.y }); break; }
    if (c.st === 'crowd') { c.far += 5 * dt; if (c.far > 16) c.st = 'roll'; }
    if ((c.st === 'fly' || c.st === 'crowd') && meets(w, c)) return;
  }
  // Whoever is there first has it.
  if ((c.st !== 'rest' && c.st !== 'roll') || w.over) return;
  if (me.held < pocketOf(w) && hyp(me.x - c.x, me.y - c.y) < 0.62 && (!w.noPick || me.roll > 0)) { take(w, c); return; }
  for (const m of w.men) if (m.born <= 0 && m.stun <= 0 && m.held < SPEC[m.kind].hold && m.id !== c.by && hyp(m.x - c.x, m.y - c.y) < 0.5) { m.held++; m.aim = 0; w.corks.splice(w.corks.indexOf(c), 1); w.events.push({ what: 'pick', who: m.id, x: c.x, y: c.y }); return; }
}
/** A flying cork and a head on its way. */
function meets(w: World, c: Cork): boolean {
  const me = w.me, ang = Math.atan2(c.vy, c.vx);
  for (const m of w.men) {
    if (m.born > 0 || (c.st === 'crowd' ? c.by !== m.id : c.by !== 0) || hyp(m.x - c.x, m.y - c.y) > BODY) continue;
    if (m.kind === 'parasol' && c.st === 'fly' && m.stun <= 0 && m.aim <= 0 && Math.cos(norm(ang + Math.PI - m.face)) > 0.3) { const x = m.x + Math.cos(m.face) * 0.7, y = m.y + Math.sin(m.face) * 0.7; if (!stops(w, x, y)) { c.x = x; c.y = y; } c.vx *= -0.45; c.vy *= -0.45; c.st = 'roll'; w.events.push({ what: 'shield', x: c.x, y: c.y }); return true; }
    hurt(w, m, c, ang); return true;
  }
  if ((c.by === 0 && !c.turned) || hyp(me.x - c.x, me.y - c.y) > BODY || w.over) return false; const room = me.held < pocketOf(w);
  // One's own cork that comes back, and one met in a roll, are caught.
  if (c.by === 0 || me.roll > 0) { if (!room) return false; if (c.by !== 0) { w.caught++; w.events.push({ what: 'catch' }); } take(w, c); return true; }
  if (me.safe > 0 || (c.st === 'crowd' && c.by !== -2)) return false; lose(w, c, ang); return true;
}

// ───────── What the player can do ─────────

export function shoot(w: World, ang: number): boolean {
  const me = w.me; if (me.held <= 0 || me.wait > 0 || me.roll > 0 || w.over) return false; me.held--; me.wait = GAP; me.full = 0; me.face = ang; w.shots++;
  w.corks.push(launch(fresh(w), me.x, me.y, ang, FAST, 'fly', 0, 1 + w.gear.ricochet)); w.events.push({ what: 'pop', who: 0, x: me.x, y: me.y, ang }); return true;
}
export function roll(w: World, dx: number, dy: number): boolean {
  const me = w.me; if (me.roll > 0 || me.rest > 0 || w.over) return false; const d = hyp(dx, dy); if (d < 0.2) { dx = Math.cos(me.face); dy = Math.sin(me.face); } else { dx /= d; dy /= d; }
  me.roll = ROLL; me.rest = REST - 0.1 * w.gear.roll + ROLL; me.rx = dx; me.ry = dy; w.events.push({ what: 'roll' }); return true;
}
/** The one a quick tap shoots at: near, in plain sight, sooner one who holds a cork. */
export function target(w: World): Man | null {
  let best: Man | null = null, least = 1e9; for (const m of w.men) { if (m.born > 0 || !clear(w, w.me.x, w.me.y, m.x, m.y)) continue; const d = hyp(m.x - w.me.x, m.y - w.me.y) - (m.held ? 2.5 : 0) - (m.aim > 0 ? 1 : 0) + (guarded(w, m) ? 7 : 0); if (d < least) { least = d; best = m; } } return best;
}
/** Her parasol is in the way. To shoot she has to fold it: that is the moment. */
export const guarded = (w: World, m: Man): boolean => m.kind === 'parasol' && m.stun <= 0 && m.aim <= 0 && Math.cos(Math.atan2(w.me.y - m.y, w.me.x - m.x) - m.face) > 0.3;

// ───────── The others ─────────

/** The nearest cork that not already two others run for. Thieves keep away from the player's side. */
function wanted(w: World, m: Man): { c: Cork | null; d: number } {
  let c: Cork | null = null, d = 1e9; const tracks = w.rails.length > 0 && w.train < 0.8 && w.train > -2;
  for (const o of w.corks) {
    if ((o.st !== 'rest' && o.st !== 'roll') || (tracks && w.rails.includes(Math.floor(o.y)))) continue; let q = hyp(o.x - m.x, o.y - m.y) + (m.kind === 'thief' ? Math.max(0, 3.5 - hyp(o.x - w.me.x, o.y - w.me.y)) * 2 : 0); if (q > d) continue;
    let n = 0; for (const p of w.men) if (p !== m && p.want === o.id && hyp(p.x - o.x, p.y - o.y) < q) n++; if (n >= 2) q += 6; if (q < d) { d = q; c = o; }
  }
  return { c, d };
}
function aimAt(w: World, m: Man, dt: number, to: number, d: number): void {
  const s = SPEC[m.kind], time = s.aim * (1 - 0.02 * Math.max(0, w.town)); if (m.aim <= 0) w.events.push({ what: 'brim', who: m.id, kind: m.kind }); m.aim += dt; if (m.kind !== 'parasol') m.face = m.locked ? m.ang : to;
  // The last moment is fixed: whoever moves then is missed. The later the town, the more they shoot where one will be.
  if (!m.locked && m.aim > time - 0.16) { m.locked = true; const t = (d / FAST) * (0.35 + 0.45 * w.keen), v = w.me.walks ? speedOf(w) * t : 0; m.ang = Math.atan2(w.me.y + Math.sin(w.me.face) * v - m.y, w.me.x + Math.cos(w.me.face) * v - m.x) + gauss(w) * ((s.spread * Math.PI) / 180) * (1 - 0.3 * w.keen); }
  if (m.aim < time) return;
  m.held--; m.full = m.idle = 0; m.locked = false; const again = m.kind === 'twogun' && m.held > 0; m.aim = again ? Math.max(0.01, time - 0.4) : 0; m.next = again ? 0 : 0.6; w.corks.push(launch(fresh(w), m.x, m.y, m.ang, FAST, 'fly', m.id)); w.events.push({ what: 'pop', who: m.id, x: m.x, y: m.y, ang: m.ang });
}
function think(w: World, m: Man, dt: number): void {
  const s = SPEC[m.kind], me = w.me, d = hyp(me.x - m.x, me.y - m.y), to = Math.atan2(me.y - m.y, me.x - m.x); m.walks = false; if (m.born > 0) { m.born -= dt; return; } if (m.stun > 0) { m.stun -= dt; return; }
  const go = (x: number, y: number, k = 1): void => { const [u, v] = lead(w, m.x, m.y, x, y), q = s.walk * k * dt; m.walks = true; walk(w, m, u * q, v * q); if (m.kind !== 'parasol') m.face = Math.atan2(v, u); };
  if (m.kind === 'parasol') m.face += Math.max(-1.9 * dt, Math.min(1.9 * dt, norm(to - m.face)));
  m.idle -= dt; m.next -= dt; const near = m.held < s.hold && m.aim <= 0 ? wanted(w, m) : { c: null, d: 1e9 };
  if (m.kind === 'mayor' && m.held > 1 && m.stow < 2 && m.hats > 3) { m.held--; m.stow++; }
  if (m.held > 0 && m.kind !== 'thief' && (m.held >= s.hold || m.aim > 0 || (m.kind === 'twogun' ? m.idle < -6 : near.d > 3))) {
    m.want = -1; const sees = d < 9 && clear(w, m.x, m.y, me.x, me.y, false, true); if (!sees && m.aim < s.aim * 0.6) { m.aim = 0; m.locked = false; go(me.x, me.y); return; }
    if (m.next > 0) { if (d < 3) go(m.x - Math.cos(to), m.y - Math.sin(to), 0.6); return; } aimAt(w, m, dt, to, d); return;
  }
  if (near.c) { m.want = near.c.id; go(near.c.x, near.c.y); return; } m.want = -1;
  // Twins throw each other a cork; it can be caught half way.
  if (m.kind === 'twin' && m.held > 1 && m.next <= 0) { const o = w.men.find((q) => q !== m && q.kind === 'twin' && q.held === 0); if (o && clear(w, m.x, m.y, o.x, o.y)) { m.held--; m.next = 1.5; w.corks.push(launch(fresh(w), m.x, m.y, Math.atan2(o.y - m.y, o.x - m.x), 7, 'roll', m.id)); return; } }
  // Nothing to do: the thief keeps away, the others stroll about.
  if (m.idle <= 0) { m.idle = 1.4 + random(w) * 1.2; let n = 0; do { m.px = 0.5 + Math.floor(random(w) * WIDE); m.py = 0.5 + Math.floor(random(w) * HIGH); } while (n++ < 20 && (shut(w, Math.floor(m.px), Math.floor(m.py)) || hyp(m.px - me.x, m.py - me.y) < (m.kind === 'thief' ? 6 : 3))); }
  if (hyp(m.px - m.x, m.py - m.y) > 0.4) go(m.px, m.py, m.kind === 'thief' ? 1 : 0.55);
}

/** Holding everything for too long bores the crowd: the donkey names the one, and somebody throws a cork. */
function donkey(w: World, p: { full: number; x: number; y: number }, id: number, isFull: boolean, dt: number): void {
  if (!isFull) { p.full = 0; return; } const was = p.full; p.full += dt; if (was < SOON && p.full >= SOON) w.events.push({ what: 'look', who: id }); if (p.full < LATE) return;
  const c = w.corks.filter((o) => o.st === 'rest').sort((a, b) => hyp(b.x - p.x, b.y - p.y) - hyp(a.x - p.x, a.y - p.y))[0]; if (!c) { p.full = LATE - 1; return; }
  p.full = LATE - 5; w.events.push({ what: 'bray', who: id }); launch(c, c.x, c.y, Math.atan2(p.y - c.y, p.x - c.x), 5, 'crowd', id === 0 ? -2 : id);
}

export const RULES = ['', 'rain', 'train', 'night'] as const;
const FAIR: Kind[] = ['folk', 'folk', 'quick', 'stout', 'quick', 'thief', 'twogun', 'parasol', 'twogun', 'quick'];
/** Hat day: more and better people the longer it lasts, another rule after every forty hats. */
function fair(w: World): void {
  const k = Math.floor(w.down / 40); if (k !== w.rule) { w.rule = k; const r = RULES[k % 4]; w.rain = r === 'rain'; w.night = r === 'night'; w.rails = r === 'train' ? [6] : []; w.train = r === 'train' ? 8 : -1; w.belled = false; for (const c of w.corks) if (c.st === 'train') c.st = 'rest'; w.events.push({ what: 'rule', rule: k % 4 }); }
  w.alive = Math.min(8, 3 + Math.floor(w.down / 25)); w.keen = Math.min(1.1, w.down / 160);
  if (w.queue.length < 3) w.queue.push(w.down % 60 > 55 && !w.men.some((m) => isStar(m.kind)) && !w.queue.includes('hatter') ? 'hatter' : FAIR[Math.floor(random(w) * Math.min(FAIR.length, 3 + Math.floor(w.down / 14)))]);
}
/** People come in from the sides, and now and then from above, never near the player. */
function arrive(w: World): void {
  let x = 0, y = 0, n = 0; do { x = random(w) < 0.5 ? 0 : WIDE - 1; y = Math.floor(random(w) * HIGH); if (random(w) < 0.3) { x = Math.floor(random(w) * WIDE); y = 0; } } while (n++ < 60 && (shut(w, x, y) || hyp(x + 0.5 - w.me.x, y + 0.5 - w.me.y) < 5 || w.men.some((m) => hyp(m.x - x - 0.5, m.y - y - 0.5) < 1)));
  const kind = w.queue.shift()!, id = w.ids++; w.men.push({ id, kind, x: x + 0.5, y: y + 0.5, hats: SPEC[kind].hats, held: 0, face: x < 8 ? 0 : Math.PI, walks: false, aim: 0, stun: 0, born: 0.7, full: 0, next: 0, idle: 0, want: -1, px: 8, py: 5, ang: 0, locked: false, stow: 0, lost: 0 }); w.spawn = isStar(kind) ? 0.1 : 1.1; w.events.push({ what: 'come', who: id, kind });
}

export function step(w: World, dt: number, dx = 0, dy = 0): void {
  if (w.over) return; w.t += dt; const me = w.me, l = hyp(dx, dy); if (w.endless) fair(w);
  me.wait -= dt; me.rest -= dt; me.safe -= dt; me.shoved -= dt; me.walks = false;
  if (me.roll > 0) { const v = ((2.5 + 0.5 * w.gear.roll) / ROLL) * Math.min(dt, me.roll) * 0.25; me.roll -= dt; for (let i = 0; i < 4; i++) walk(w, me, me.rx * v, me.ry * v); if (me.roll <= 0) me.safe = Math.max(me.safe, 0.06); }
  else if (l > 0.2 && me.shoved <= 0) { const v = speedOf(w) * Math.min(1, l) * dt; walk(w, me, (dx / l) * v, (dy / l) * v); me.walks = true; if (me.wait <= 0.2) me.face = Math.atan2(dy, dx); }
  donkey(w, me, 0, me.held >= pocketOf(w), dt); w.spawn -= dt; if (w.queue.length && w.men.length < w.alive && w.spawn <= 0) arrive(w);
  for (const m of [...w.men]) { think(w, m, dt); if (m.kind === 'twogun' || m.kind === 'twin') donkey(w, m, m.id, m.held >= SPEC[m.kind].hold, dt); }
  for (const m of w.men) for (const o of w.men) { if (o.id <= m.id) continue; const d = hyp(o.x - m.x, o.y - m.y); if (d < 0.75 && d > 0.01) { const q = ((0.75 - d) / d) * 0.5 * Math.min(1, dt * 12), u = (o.x - m.x) * q, v = (o.y - m.y) * q; walk(w, o, u, v); walk(w, m, -u, -v); } }
  for (const b of w.blocks) { b.t -= dt; b.x += b.vx * dt; b.y += b.vy * dt; const k = 1 - Math.min(1, dt * 3); b.vx *= k; b.vy *= k; } w.blocks = w.blocks.filter((b) => b.t > 0);
  if (w.rails.length) rails(w, dt);
  for (const c of [...w.corks]) if (w.corks.includes(c)) cork(w, c, dt);
  if (!w.over && !w.endless && !w.queue.length && !w.men.length) { w.over = 'won'; w.events.push({ what: 'won' }); }
}

// ───────── The little train ─────────

/** Rows of rails: beside each other they carry one train, apart two trains against each other. */
export const trainDir = (w: World, k: number): 1 | -1 => (w.rails.length === 2 && w.rails[1] - w.rails[0] > 1 && k ? -1 : 1);
export const trainAt = (w: World): number => (w.train <= 0 ? -3 - w.train * 11 : -99);
/** It rings, crosses the street, takes along whatever lies on the rails and brings it back from the other side. */
function rails(w: World, dt: number): void {
  const was = w.train; w.train -= dt; if (w.train < BELL && !w.belled) { w.belled = true; w.events.push({ what: 'bell' }); }
  if (w.train <= 0) {
    if (was > 0) w.events.push({ what: 'train' }); const x = trainAt(w);
    if (x < 21) w.rails.forEach((j, k) => {
      const dir = trainDir(w, k), at = dir > 0 ? x : WIDE - x, on = (p: { x: number; y: number }): boolean => Math.floor(p.y) === j && Math.abs(p.x - at) < 1.6, ang = dir > 0 ? 0 : Math.PI;
      for (const c of w.corks) if ((c.st === 'rest' || c.st === 'roll' || c.st === 'crowd') && on(c)) { c.st = 'train'; c.by = dir * (j + 1); }
      for (const m of [...w.men]) if (m.born <= 0 && m.stun <= 0 && on(m)) { hurt(w, m, null, ang); aside(w, m); } if (on(w.me) && w.me.safe <= 0 && !w.over) { lose(w, null, ang); aside(w, w.me); w.me.shoved = 0.3; }
    });
  }
  if (w.train < -4) { w.train = TRAIN - 4; w.belled = false; for (const c of w.corks) if (c.st === 'train') { const dir = Math.sign(c.by); launch(c, dir > 0 ? 0.5 : WIDE - 0.5, Math.abs(c.by) - 0.5, (dir > 0 ? 0 : Math.PI) + (random(w) - 0.5) * 1.2, 5 + random(w) * 4, 'roll'); } }
}
function aside(w: World, p: { x: number; y: number }): void { const up = p.y < 5 ? -1 : 1; let i = Math.floor(p.x), j = Math.floor(p.y); while (w.rails.includes(j)) j += up; while (shut(w, i, j) && i < WIDE - 1) i++; p.x = i + 0.5; p.y = j + 0.5; }

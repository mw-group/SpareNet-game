// A sheet with four corners, without a screen. Places on the sheet run from -1 to 1; corner 0 near left, 1 near right, 2 far right, 3 far left.
export const CORNER: [number, number][] = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
export type Thing = 'sock' | 'yarn' | 'cat' | 'pillow' | 'soap' | 'pot';
/** `drag`: how fast it slows down by itself; `heavy`: how slowly it gets going. */
export const THINGS: Record<Thing, { drag: number; heavy: number }> = { sock: { drag: 1.0, heavy: 1 }, yarn: { drag: 0.85, heavy: 1 }, cat: { drag: 0.45, heavy: 1 }, pillow: { drag: 0.9, heavy: 1.18 }, soap: { drag: 0.35, heavy: 1 }, pot: { drag: 0.9, heavy: 1 } };
export type Who = 'dad' | 'mate' | 'gran' | 'boy' | 'good' | 'plain' | 'raw';
/** How often one looks, how badly one judges, how often one looks at the right thing. */
export const SKILL: Record<Who, [number, number, number]> = { dad: [0.34, 0.12, 0.8], mate: [0.34, 0.12, 0.8], gran: [0.75, 0.1, 0.9], boy: [0.3, 0.45, 0.5], good: [0.18, 0.03, 0.97], plain: [0.34, 0.08, 0.85], raw: [0.55, 0.16, 0.68] };

export interface Day { every: number; family: [Who, Who, Who]; need: number; hole?: number; wet?: boolean; slow?: number; wind?: number; things: Thing[]; mood: 0 | 1 | 2 }
const HOME: [Who, Who, Who] = ['dad', 'gran', 'boy'];
export const DAYS: Day[] = [
  { every: 9, family: ['dad', 'mate', 'gran'], need: 4, things: ['sock'], mood: 0 },
  { every: 8, family: HOME, need: 5, things: ['sock', 'sock', 'yarn'], mood: 0 },
  { every: 7, family: HOME, need: 7, hole: 0.14, things: ['sock', 'yarn', 'yarn'], mood: 0 },
  { every: 5.6, family: HOME, need: 8, wet: true, things: ['sock', 'yarn', 'pillow'], mood: 1 },
  { every: 5.2, family: HOME, need: 8, things: ['soap', 'soap', 'sock'], mood: 0 },
  { every: 4.8, family: ['gran', 'boy', 'boy'], need: 9, hole: 0.15, things: ['sock', 'yarn', 'pillow'], mood: 0 },
  { every: 4.5, family: HOME, need: 10, wind: 1, things: ['sock', 'yarn', 'pillow', 'yarn'], mood: 1 },
  { every: 4.2, family: HOME, need: 11, hole: 0.15, things: ['cat', 'yarn', 'cat', 'soap'], mood: 0 },
  { every: 3.6, family: HOME, need: 15, things: ['sock', 'yarn', 'pillow', 'pot'], mood: 1 },
  { every: 3.3, family: HOME, need: 15, wind: 1, things: ['sock', 'yarn', 'pot', 'pillow'], mood: 1 },
  { every: 2.9, family: HOME, need: 18, slow: 0.85, things: ['sock', 'yarn', 'pillow', 'pot'], mood: 0 },
  { every: 2.6, family: HOME, need: 18, hole: 0.17, wind: 1, things: ['sock', 'cat', 'yarn', 'soap', 'pillow', 'cat', 'pot'], mood: 2 },
];
export const GOLD = 2, TIME = 60, TAIL = 12, HAND = 3, RIM = 0.9, MOUTH = 0.21;
export interface Gear { basket: number; peg: number; patch: number }
export const NO_GEAR: Gear = { basket: 0, peg: 0, patch: 0 };
export const SHOP: { id: keyof Gear; prices: number[]; from: number }[] = [{ id: 'basket', prices: [30, 70, 130], from: 0 }, { id: 'peg', prices: [40, 90], from: 1 }, { id: 'patch', prices: [50, 110], from: 2 }];
export const dayPay = (day: number): number => 8 + 3 * day;

export type Mode = 'day' | 'own' | 'team' | 'line' | 'shout';
export interface Ball { id: number; thing: Thing; color: number; x: number; y: number; vx: number; vy: number; age: number; sits: boolean; way: number; tilt: number }
export type Event = { what: 'come' | 'sit' | 'rise'; id: number } | { what: 'in'; id: number; thing: Thing; color: number; at: number; right: boolean; x: number; y: number; helped: number[] } | { what: 'lost'; id: number; thing: Thing; color: number; x: number; y: number; hole: boolean } | { what: 'end' };
export interface Yard {
  mode: Mode; day: number; seed: number; t: number; ids: number; over: boolean; time: number;
  h: [number, number, number, number]; hold: boolean[]; up: number[]; human: boolean[]; who: Who[]; think: number[]; eye: number[];
  balls: Ball[]; next: number; every: number; speed: number; hole: number; mouth: number; wind: number; things: Thing[];
  score: number[]; right: number; wrong: number; lost: number; combo: number; events: Event[];
}
export function random(y: Yard): number { y.seed = (Math.imul(y.seed, 1664525) + 1013904223) >>> 0; return (y.seed >>> 8) / 2 ** 24; }
const gauss = (y: Yard): number => (random(y) + random(y) + random(y) + random(y) - 2) * 1.73;

export function open(mode: Mode, day: number, gear: Gear, who: Who[], human: boolean[], seed: number): Yard {
  const d = DAYS[day];
  return {
    mode, day, seed: seed >>> 0, t: 0, ids: 1, over: false, time: mode === 'line' ? 1e9 : TIME, h: [0, 0, 0, 0], hold: [false, false, false, false], up: [0, 0, 0, 0], human, who, think: [0, 0.1, 0.2, 0.3], eye: [-1, -1, -1, -1],
    balls: [], next: 0.4, every: mode === 'line' ? 6 : mode === 'shout' ? 6 : mode === 'day' ? d.every : 5, speed: HAND * (d.wet ? 0.52 : 1) * (d.slow ?? 1) * (1 + 0.18 * gear.peg), hole: (d.hole ?? 0) * 0.55 ** gear.patch, mouth: MOUTH * (1 + 0.13 * gear.basket), wind: d.wind ?? 0, things: mode === 'line' ? ['sock', 'yarn', 'pillow', 'pot', 'soap', 'cat'] : d.things,
    score: [0, 0, 0, 0], right: 0, wrong: 0, lost: 0, combo: 0, events: [],
  };
}
/** Height of the sheet and how it slopes there. */
export const height = (h: number[], x: number, y: number): number => (h[0] * (1 - x) * (1 - y) + h[1] * (1 + x) * (1 - y) + h[2] * (1 + x) * (1 + y) + h[3] * (1 - x) * (1 + y)) / 4;
export const slope = (h: number[], x: number, y: number): [number, number] => [((h[1] - h[0]) * (1 - y) + (h[2] - h[3]) * (1 + y)) / 4, ((h[3] - h[0]) * (1 - x) + (h[2] - h[1]) * (1 + x)) / 4];
export const gust = (y: Yard): number => y.wind * Math.sin(y.t * 0.8);
export const isTeam = (a: number, b: number): boolean => a % 2 === b % 2;

/** What somebody at this corner would do now: lift or let go. */
export function decide(y: Yard, i: number, who: Who): boolean {
  const [, bad, eye] = SKILL[who]; if (!y.balls.length) return false; const far = (b: Ball): number => Math.max(Math.abs(b.x), Math.abs(b.y));
  const b = random(y) < eye ? y.balls.reduce((p, q) => (far(q) > far(p) ? q : p)) : y.balls[Math.floor(random(y) * y.balls.length)]; y.eye[i] = b.id;
  // In the game of two sides one works for one's own two baskets.
  let goal = b.color; if (y.mode === 'team' && !isTeam(goal, i)) goal = Math.hypot(b.x - CORNER[i][0], b.y - CORNER[i][1]) < Math.hypot(b.x - CORNER[(i + 2) % 4][0], b.y - CORNER[(i + 2) % 4][1]) ? i : (i + 2) % 4;
  const [tx, ty] = CORNER[goal], nx = tx / Math.SQRT2, ny = ty / Math.SQRT2, px = b.x + b.vx * 0.35, py = b.y + b.vy * 0.35, vs = b.vy * nx - b.vx * ny, ps = py * nx - px * ny, ux = -CORNER[i][0] / Math.SQRT2, uy = -CORNER[i][1] / Math.SQRT2, along = ux * nx + uy * ny, side = uy * nx - ux * ny;
  return along - side * (ps * 2.2 + vs * 1.3) + gauss(y) * bad > 0.25;
}
/** One small step. The hands of people are set from outside in y.hold. */
export function step(y: Yard, dt: number): void {
  if (y.over) return; y.t += dt;
  if (y.t >= y.next && y.t < y.time) { const n = y.ids++; if (y.mode === 'line') y.every = Math.max(1.5, 6 - y.t / 40); y.next = y.t + y.every; const first = y.mode === 'day' && y.day === 0 && n < 3; y.balls.push({ id: n, thing: y.things[Math.floor(random(y) * y.things.length)], color: first ? (n === 1 ? -1 : -2) : Math.floor(random(y) * 4), x: (random(y) - 0.5) * 0.7, y: (random(y) - 0.5) * 0.7, vx: 0, vy: 0, age: 0, sits: false, way: 0, tilt: 0 }); y.events.push({ what: 'come', id: n }); }
  // On the very first day the first thing belongs to the corner opposite, the second to the player.
  const me = Math.max(0, y.human.indexOf(true)); for (const b of y.balls) if (b.color < 0) b.color = b.color === -1 ? (me + 2) % 4 : me;
  for (let i = 0; i < 4; i++) { if (!y.human[i]) { y.think[i] -= dt; if (y.think[i] <= 0) { y.think[i] = SKILL[y.who[i]][0]; y.hold[i] = decide(y, i, y.who[i]); } } y.h[i] = Math.max(0, Math.min(1, y.h[i] + (y.hold[i] ? y.speed : -y.speed) * dt)); y.up[i] = y.up[i] * 0.96 ** (dt / 0.05) + (y.hold[i] ? dt : 0); }
  const blow = gust(y);
  for (const b of [...y.balls]) {
    b.age += dt; if (b.age < 0.35) continue; const k = THINGS[b.thing], [gx, gy] = slope(y.h, b.x, b.y), steep = Math.hypot(gx, gy);
    if (b.thing === 'cat') { if (b.sits) { if (steep <= 0.1) continue; b.sits = false; y.events.push({ what: 'rise', id: b.id }); } else if (b.age > 1 && steep <= 0.1 && Math.hypot(b.vx, b.vy) < 0.08) { b.sits = true; b.vx = b.vy = 0; y.events.push({ what: 'sit', id: b.id }); continue; } }
    b.tilt = b.thing === 'pot' ? Math.sin(b.age * 5) * 0.25 : 0; const g = 6 / k.heavy; b.vx += (-g * gx + blow + (b.thing === 'pot' ? Math.cos(b.age * 5) * 0.5 : 0)) * dt; b.vy += -g * gy * dt; const f = 1 - k.drag * dt; b.vx *= f; b.vy *= f; b.x += b.vx * dt; b.y += b.vy * dt; b.way += Math.hypot(b.vx, b.vy) * dt;
    if (y.hole && Math.hypot(b.x, b.y) < y.hole && b.age > 1.2) { gone(y, b, true); continue; }
    // Two sides pull against each other: then the hem is folded up and nothing falls off, it runs along the edge.
    if (y.mode === 'team') { if (Math.abs(b.x) > 0.97) { b.x = 0.97 * Math.sign(b.x); b.vx *= -0.3; } if (Math.abs(b.y) > 0.97) { b.y = 0.97 * Math.sign(b.y); b.vy *= -0.3; } }
    const at = CORNER.findIndex(([x, z]) => Math.hypot(b.x - x * RIM, b.y - z * RIM) < y.mouth); if (at >= 0) home(y, b, at); else if (Math.abs(b.x) > 1 || Math.abs(b.y) > 1) gone(y, b, false);
  }
  if ((y.t > y.time && !y.balls.length) || y.t > y.time + TAIL || (y.mode === 'line' && y.lost >= 3)) { y.over = true; for (const b of [...y.balls]) if (y.mode !== 'line') gone(y, b, false); y.events.push({ what: 'end' }); }
}
function gone(y: Yard, b: Ball, hole: boolean): void { y.balls.splice(y.balls.indexOf(b), 1); y.lost++; y.combo = 0; y.events.push({ what: 'lost', id: b.id, thing: b.thing, color: b.color, x: b.x, y: b.y, hole }); }
function home(y: Yard, b: Ball, at: number): void {
  y.balls.splice(y.balls.indexOf(b), 1); const right = at === b.color, helped: number[] = []; if (right) { y.right++; y.combo++; y.score[at] += 3; for (let q = 0; q < 4; q++) if (q !== at && y.up[q] > 0.12) { y.score[q]++; helped.push(q); } } else { y.wrong++; y.combo = 0; y.score[at] += 2; }
  y.events.push({ what: 'in', id: b.id, thing: b.thing, color: b.color, at, right, x: b.x, y: b.y, helped });
}
export const teamScore = (y: Yard, t: number): number => y.score[t] + y.score[t + 2];

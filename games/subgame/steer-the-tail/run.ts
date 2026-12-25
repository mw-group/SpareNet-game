// One ride with everything that counts in it: the clock, touches, both tracks, whether the place is reached; and the thirty
// errands of the neighbours after the twelfth call.
import { blocks, corners, fences, HW, HY, open, plan, START, VW, VX, yardBox, type Call, type Node, type Part } from './city';
import { drive, tailEnd, type Box, type Bump, type Input, type Skill, type Truck } from './drive';
import type { Lines } from './pilot';

export type Task = 'bride' | 'stage' | 'salt' | 'ice' | 'swap' | 'band';
const S = 'salt', I = 'ice', B = 'bride', W = 'swap', G = 'stage', P = 'band';
/** Which wish waits at which crossing, from the south west, row by row. */
export const WISH: Task[] = [S, I, I, I, I, I, B, W, P, B, P, S, G, W, G, B, W, P, S, B, S, P, W, B, P, G, S, G, W, G];
const NARROW: Part[] = [0, 1, 2, 3, 4].flatMap((k) => [...(k < 5 ? [`v1:${k}`, `v3:${k}`] : []), ...(k < 4 ? [`h1:${k}`, `h3:${k}`, `h4:${k}`] : [])]);
const SHUT: Part[] = ['h0:0', 'v0:2', 'h2:2', 'v2:3', 'h3:1', 'v4:3', 'h1:1', 'v1:3', 'h4:2'];
export function wish(k: number): { task: Task; call: Call; snow: number } {
  const task = WISH[k], to: Node = [k % 5, Math.floor(k / 5)]; let shut: Part[] = task === 'stage' ? NARROW : task === 'ice' ? [] : [SHUT[(k * 5 + 2) % 9], ...(k % 3 ? [SHUT[(k * 7 + 4) % 9]] : [])]; const base = { to, limit: 0 }, there = (): boolean => { const r = plan({ ...base, shut }, 0), e = r[r.length - 1]; return e[0] === to[0] && e[1] === to[1]; }; if (task !== 'salt' && !there()) shut = []; if (task === 'salt') shut = shut.slice(0, 1); return { task, call: { ...base, shut }, snow: task === 'salt' ? 0.3 : 0 };
}
export const SWINGS = 10, BAND = 2.8, SALT = 45;
export class Run {
  t: Truck; time = 0; hits = 0; over = false; lost = false; walls: Box[]; track: number[] = []; salt: number[] = HY.map(() => 0); swings = 0; band = 26; private side = 0; private sore = 0; private far = 0;
  call: Call; route: Node[]; skill: Skill; snow: number; task: Task | null;
  constructor(call: Call, route: Node[], skill: Skill, snow = 0, task: Task | null = null) {
    this.call = call; this.route = route; this.skill = skill; this.snow = snow; this.task = task; this.walls = [...blocks(call, snow), ...fences(call.shut)]; const back = task === 'ice', up = back && call.to[0] === 0; this.t = { x: back && !up ? 3 : START.x, y: back ? (up ? 3 : 0) : START.y, a: back ? (up ? -Math.PI / 2 : Math.PI) : Math.PI / 2, b: 0, v: 0, d: 0, e: 0 }; this.t.b = this.t.a;
  }
  /** How far the last wheels are from the wish. */
  far2(): number { const [u, v] = tailEnd(this.t); return Math.hypot(u - VX[this.call.to[0]], v - HY[this.call.to[1]]); }
  /** True when the truck stands where it is wanted. */
  there(): boolean {
    const { t, call } = this, x = VX[call.to[0]], y = HY[call.to[1]], [u, v] = tailEnd(t); if (Math.abs(t.v) > 0.5) return false; if (this.task === 'salt') return this.salt.every((s) => s >= SALT); if (this.task === 'ice') return Math.hypot(u - x, v - y) < 7; if (this.task === 'band' && this.swings < SWINGS) return false;
    if (!call.yard) return Math.hypot(t.x - x, t.y - y) < 10; const b = yardBox(call.yard), h = (p: number, q: number): boolean => p > b.x1 && p < b.x2 && q > b.y1 && q < b.y2; return h(t.x, t.y) && h(u, v);
  }
  step(i: Input, dt: number, line: Lines | null = null): Bump {
    const { t } = this; if (this.over) return ''; if (this.time > 0 || Math.abs(this.t.v) > 0.05 || i.gas) this.time += dt; this.sore -= dt; if (this.task === 'band' && line) { const l = line.head, ux = Math.min(l.length - 1, Math.floor(this.band / 0.8)), d = Math.hypot(l[ux][0] - t.x, l[ux][1] - t.y); if (d < 34 && ux < l.length - 1) this.band += dt * BAND; if (d < 11 && ux < l.length - 1 && i.gas > 0) i = { ...i, gas: Math.min(i.gas, Math.max(0, (d - 9) / 6)) }; }
    const x = t.x, y = t.y, bump = drive(t, i, this.skill, this.walls, dt); if (bump === 'wall') { if (this.sore <= 0) { this.hits++; if (this.task === 'bride') { this.over = this.lost = true; } } this.sore = 0.8; }
    this.far += Math.hypot(t.x - x, t.y - y); if (this.far > 0.7) { this.far = 0; const [u, v] = tailEnd(t); this.track.push(Math.round(t.x * 10) / 10, Math.round(t.y * 10) / 10, Math.round(u * 10) / 10, Math.round(v * 10) / 10); }
    if (this.task === 'salt') HY.forEach((h, j) => { if (Math.abs(t.y - h) < HW[j] / 2 && Math.abs(Math.cos(t.b)) > 0.7) this.salt[j] += Math.abs(t.x - x); }); if (this.task === 'band' && Math.abs(t.e) > 0.2 && Math.sign(t.e) !== this.side) { this.side = Math.sign(t.e); this.swings++; }
    if (this.time > 2 && this.there()) this.over = true; return bump;
  }
}
/** How much of the bends the last wheels rolled in the track of the hinge: 0 to 1. */
export function gold(track: number[], route: Node[]): number {
  const c = corners(route), n = track.length / 4; let all = 0, good = 0; for (let k = 0; k < n; k++) { const x = track[k * 4 + 2], y = track[k * 4 + 3]; if (c.length && !c.some((q) => Math.hypot(VX[q.at[0]] - x, HY[q.at[1]] - y) < 18)) continue; if (!c.length && y < -20) continue; all++; let m = 9; for (let i = Math.max(0, k - 34); i <= k; i++) m = Math.min(m, Math.hypot(track[i * 4] - x, track[i * 4 + 1] - y)); if (m < 0.9) good++; } return all ? good / all : 0;
}
/** A way of the salt cart: every eastward street once along. */
export const saltDone = (r: Node[]): boolean => HY.every((_, j) => r.some((n, k) => k > 0 && n[1] === j && r[k - 1][1] === j));
export const joined = (call: Call, a: Node, b: Node): boolean => open(call)(a, b);
void VW;

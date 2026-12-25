// Last One Lays the Road: the ring of twelve blocks on the floor, the cars on it.
import type { Actor } from '../../../engine/api/core';
import { TILE } from './art';
import { easeInOut, L, type Stage } from './kit';
import { Race, RING, type Block, type Car, type Kind } from './race';

const COL = [0, 1, 2, 2, 2, 1, 0, -1, -2, -2, -2, -1], ROW = [1, 1, 1, 0, -1, -1, -1, -1, -1, 0, 1, 1], TURN = [0, 0, 0, -90, -90, 180, 180, 180, 180, 90, 90, 0];
export const COLORS = ['#ffffff', '#2f7fc4', '#ee6f8e', '#8660bd'];
export class Track {
  readonly base: Actor[] = []; readonly top: Actor[] = []; readonly tapes: (Actor | null)[] = []; readonly line: Actor; readonly x: number; readonly y: number; readonly k: number; private s: Stage; private lay: number;
  constructor(s: Stage, road: Block[], x = 0, y = -12, k = 1, layer = -20) {
    this.s = s; this.x = x; this.y = y; this.k = k; this.lay = layer; for (let i = 0; i < RING; i++) { const [a, b] = this.centre(i); this.base.push(s.pic('block-plain', a, b, layer + 1 - ROW[i], k)); this.top.push(s.pic('s-plain', a, b + 6 * k, layer + 3, k)); this.tapes.push(null); this.top[i].angle = TURN[i]; this.show(i, road[i]); }
    const [a, b] = this.at(0, 0); this.line = s.pic('line', a, b, layer + 4, k * 0.96);
  }
  centre(i: number): [number, number] { return [this.x + COL[i] * TILE * this.k, this.y + ROW[i] * TILE * this.k]; }
  /** Where on the screen a place on the road is. */
  at(u: number, x: number): [number, number] { const n = Math.floor(u), i = ((n % RING) + RING) % RING, f = u - n; let a = -TILE / 2 + TILE * f, b = -x; if (Race.corner(i)) { const w = (1 - f) * Math.PI / 2, r = TILE / 2 - x; a = -TILE / 2 + r * Math.cos(w); b = -TILE / 2 + r * Math.sin(w); } const t = TURN[i] * Math.PI / 180, c = Math.cos(t), s = Math.sin(t), [cx, cy] = this.centre(i); return [cx + (a * c - b * s) * this.k, cy + (a * s + b * c) * this.k + 6 * this.k]; }
  heading(u: number): number { const n = Math.floor(u), i = ((n % RING) + RING) % RING; return TURN[i] - (Race.corner(i) ? 90 * (u - n) : 0); }
  /** The block under a place on the screen, or -1. */
  hit(x: number, y: number): number { for (let i = 0; i < RING; i++) { const [a, b] = this.centre(i), h = TILE * this.k / 2; if (Math.abs(x - a) < h && Math.abs(y - b) < h) return i; } return -1; }
  private name(i: number, b: Pick<Block, 'kind' | 'line' | 'back'>): string { return (Race.corner(i) ? 'c-' : 's-') + b.kind + (b.kind === 'mud' ? b.line < 0 ? '-0' : '-1' : b.kind === 'belt' && b.back ? '-back' : ''); }
  show(i: number, b: Pick<Block, 'kind' | 'line' | 'back' | 'seal'>): void { const { art } = this.s; this.base[i].setImage(art.need('block-' + b.kind)); this.top[i].setImage(art.need(this.name(i, b))); const t = this.tapes[i]; if (b.seal && !t) { const [x, y] = this.centre(i); this.tapes[i] = this.s.pic('tape', x, y, this.lay + 5, this.k * 0.8); } if (!b.seal && t) { t.kill(); this.tapes[i] = null; } }
  /** The block is lifted, turned over and put down as another. */
  flip(i: number, b: Block, wait = 0, span = 0.5): Promise<void> { let turned = false; const [, y] = this.centre(i), base = this.base[i], top = this.top[i]; return this.s.run(span, (q) => { const e = easeInOut(q), w = Math.max(0.03, Math.abs(Math.cos(e * Math.PI))), up = Math.sin(e * Math.PI) * 34 * this.k; if (e >= 0.5 && !turned) { turned = true; this.show(i, b); } base.scaleX = this.k * w; if (TURN[i] % 180) { top.scaleY = this.k * w; top.scaleX = this.k; } else { top.scaleX = this.k * w; top.scaleY = this.k; } base.y = y + up; top.y = y + up + 6 * this.k; const lift = q < 1 ? 6 : 0; base.layer = this.lay + 1 - ROW[i] + lift; top.layer = this.lay + 3 + lift; }, wait); }
}
export const blocks = (kinds: Kind[]): Block[] => kinds.map((k, i) => ({ kind: k, by: -1, line: i % 2 ? -26 : 26, back: false, seal: 0, left: 0, lap: 0 }));

/** A car from above with its driver, who always looks at you. */
export class CarView {
  readonly body: Actor; readonly face: Actor; readonly shade: Actor; readonly ring: Actor | null; readonly hat: Actor; private tilt = 0; private k: number; private glad = false; private s: Stage; private who: number;
  constructor(s: Stage, who: number, make: number, paint: number, ring = -1, k = 1) { this.s = s; this.k = k; this.who = who; this.shade = s.pic('car-shade', 0, 0, 0, k); this.ring = ring < 0 ? null : s.ctx.world.spawn({ x: 0, y: 0, image: s.art.need('ring-p' + (ring + 1)), layer: 1 }); if (this.ring) this.ring.scaleX = this.ring.scaleY = k * 1.16; this.body = s.pic(`car-${make}-${paint}`, 0, 0, 2, k); this.face = s.pic('face-' + who, 0, 0, 3, k * 0.34); this.hat = s.pic('helmet', 0, 0, 4, k * 0.66); this.hat.visible = false; }
  put(x: number, y: number, angle: number, up = 0, seen = true): void {
    const z = 1 + up * 0.0022, k = this.k; for (const a of [this.body, this.face, this.shade]) a.visible = seen; if (this.ring) { this.ring.visible = seen; this.ring.x = x; this.ring.y = y; } this.shade.x = x + 5 + up * 0.2; this.shade.y = y - 7; this.shade.angle = angle; this.shade.alpha = 1 - up * 0.006; this.body.x = x; this.body.y = y + up; this.body.angle = angle; this.body.scaleX = this.body.scaleY = k * z; const r = angle / 57.2958; this.face.x = x - Math.cos(r) * 14 * k; this.face.y = y + up - Math.sin(r) * 14 * k + 7 * k; this.face.scaleX = this.face.scaleY = k * 0.34 * z; this.hat.x = this.face.x; this.hat.y = this.face.y + 22 * k; if (!seen) this.hat.visible = false;
    // Whoever is lower on the screen stands in front.
    const q = 2 - y / 1000; this.body.layer = q; this.face.layer = q + 0.5; this.hat.layer = q + 0.6;
  }
  follow(t: Track, c: Car, dt: number): void { const [x, y] = t.at(c.u, c.x), h = t.heading(c.u), up = c.air > 0 ? Math.sin(Math.PI * (1 - c.air / c.airT)) * (c.flying ? 58 : 30) : 0; this.tilt += (Math.max(-24, Math.min(24, -c.vx * 0.14)) - this.tilt) * Math.min(1, dt * 12); this.put(x, y, h + this.tilt, up, c.under <= 0); }
  smile(on: boolean): void { if (on === this.glad) return; this.glad = on; this.face.setImage(this.s.art.need(`face-${this.who}${on ? '-glad' : ''}`)); }
}
export { L };

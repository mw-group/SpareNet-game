// The mountain at night, terrace above terrace, with everybody who is on the road. What happens is decided in lane.ts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ART, CARS, PAL, prepare, scenery, TH, UPTO, type Sky } from './art';
import { hash } from './brush';
import { LEN, TOP, type Kind, type Lane } from './lane';
import { CAVES, PITCH, TERRACE, inCave, place } from './path';

const FLOORS = Math.ceil((TOP + 60) / TERRACE), base = (floor: number): number => -floor * 4, FOG = 230;
interface Rig { body: Actor; beam: Actor; glow: Actor; up: number }
interface Fixed { a: Actor; x: number; y: number }
export class View {
  /** Height of the picture's middle in the mountain. */
  cam = 0;
  private ctx: Ctx;
  private lane: Lane | null;
  private fixed: Fixed[] = [];
  private bays: Fixed[] = [];
  private rigs = new Map<number, Rig>();
  private van: Rig | null = null;
  private low = 0;
  private valley: Actor;
  private mist: Actor[] = [];
  private fog: boolean;
  private flashes: { a: Actor; x: number; y: number; t: number }[] = [];
  private t = 0;
  constructor(ctx: Ctx, sky: Sky, lane: Lane | null, opts: { fog?: boolean; own?: number[]; person?: number; end?: number; driver?: boolean } = {}) {
    this.ctx = ctx; this.lane = lane; this.fog = !!opts.fog; const w = ctx.world; prepare(ctx, [...scenery(sky), 'bay', 'bay-own', 'sign', 'sign-own', 'beam', 'glow', 'van', 'house', 'temple', 'thanks', ...CARS.map((_, i) => `car${i}`), 'bus', 'timber', 'sheep', 'bike', 'mist']);
    w.spawn({ x: 0, y: 0, image: `sky${sky}`, layer: -90 }); this.valley = w.spawn({ x: 0, y: -400, image: `valley${sky}`, layer: -80 });
    const put = (image: string, x: number, y: number, layer: number, flip = false, k = 1): Actor => { const a = w.spawn({ x, y, image, layer }); a.scaleX = flip ? -k : k; a.scaleY = k; this.fixed.push({ a, x, y }); return a; };
    for (let f = 0; f < FLOORS; f++) { put(`terrace${sky}-${f % 3 === 1 ? 1 : 0}`, 0, f * PITCH + UPTO - TH / 2, base(f), f % 2 === 1); for (let i = 0; i < 7; i++) { const m = f * TERRACE + 6 + i * 16 + hash(f, i) * 9; if (inCave(m, 7) || hash(f, i, 2) > 0.75) continue; const p = place(m), k = 0.72 + hash(f, i, 3) * 0.34, fir = hash(f, i, 4) > 0.5, n = fir ? `fir${sky}` : `leafy${sky}`; put(n, p.x, p.y + 12 + (ART[n].h * k) / 2, base(f) - 0.8 - i * 0.01, hash(f, i, 5) > 0.5, k); } }
    for (const c of CAVES) { const p = place(c), a = put(`cave${sky}`, p.x, p.y + 34, base(p.floor) + 2); a.angle = (Math.asin(p.dy) * 180 * Math.sign(p.dx)) / Math.PI; }
    if (opts.end) { const p = place(opts.end), top = opts.end >= TOP, side = Math.sign(p.dx) || 1; if (opts.person !== undefined) prepare(ctx, [`person${opts.person}`]); put(top ? 'temple' : 'house', p.x + side * 112, p.y + 82, base(p.floor) - 0.5); if (opts.person !== undefined) put(`person${opts.person}`, p.x + side * 66, p.y + 58, base(p.floor) - 0.4, side > 0); const g = put('glow', p.x + side * 112, p.y + 60, base(p.floor) - 0.3, false, 2.2); g.alpha = 0.55; }
    if (lane) this.layBays(lane.bays, opts.own ?? []); if (this.fog) for (let i = 0; i < 4; i++) { const a = w.spawn({ x: 0, y: 0, image: 'mist', layer: 20 + i }); a.scaleX = 1.5; this.mist.push(a); }
    if (lane && opts.driver !== false) this.van = this.rig('van', 0.6);
  }
  layBays(bays: number[], own: number[]): void { for (const b of this.bays) b.a.kill(); this.bays = []; const w = this.ctx.world; for (const m of bays) { if (m <= 0) continue; const p = place(m), mine = own.includes(m), s = Math.sign(p.dx) || 1, turn = (Math.asin(Math.max(-0.4, Math.min(0.4, p.dy))) * 180 * s) / Math.PI, add = (image: string, x: number, y: number, layer: number): Actor => { const a = w.spawn({ x, y, image, layer }); this.bays.push({ a, x, y }); return a; }; add(mine ? 'bay-own' : 'bay', p.x, p.y - 34, base(p.floor) + 0.2).angle = turn; add(mine ? 'sign-own' : 'sign', p.x + 58 * s, p.y - 8, base(p.floor) + 2.8); } }
  private rig(image: string, k = 0.6): Rig { const w = this.ctx.world, p = ART[image]; void k; return { body: w.spawn({ x: 0, y: 0, image, layer: 0 }), beam: w.spawn({ x: 0, y: 0, image: 'beam', layer: 0 }), glow: w.spawn({ x: 0, y: 0, image: 'glow', layer: 0 }), up: p.h / 2 - 9 }; }
  /** The picture of somebody at metre m, `dir` 1 up the mountain, `off` points towards the valley. */
  private set(r: Rig, m: number, dir: number, off: number, over: number, seen: number, w: number): void {
    const p = place(m), dx = p.dx * dir, dy = p.dy * dir, k = Math.max(0.45, Math.abs(dx)), s = dx < 0 ? -1 : 1, lean = Math.max(-0.42, Math.min(0.42, Math.asin(dy))), a = lean * s, x = p.x, y = p.y - off - this.cam, L = base(p.floor) + over; r.body.x = x - Math.sin(a) * r.up; r.body.y = y + Math.cos(a) * r.up; r.body.scaleX = s * k; r.body.angle = (a * 180) / Math.PI; r.body.layer = L; r.body.alpha = seen;
    const c = Math.cos(a) * s, q = Math.sin(a) * s, reach = w / 2 + 66; r.beam.x = x + c * reach * k; r.beam.y = y + q * reach * k + 14; r.beam.scaleX = s * k; r.beam.angle = r.body.angle; r.beam.layer = L - 0.05; r.beam.alpha = 0.8 * seen; r.glow.x = x + c * (w / 2) * k; r.glow.y = y + q * (w / 2) * k + 12; r.glow.layer = L + 0.06; r.glow.alpha = 0.75 * seen;
  }
  flash(id: number): void { const r = this.rigs.get(id); if (!r) return; const a = this.ctx.world.spawn({ x: r.glow.x, y: r.glow.y + 40, image: 'thanks', layer: 30 }); this.flashes.push({ a, x: a.x, y: r.glow.y + this.cam + 44, t: 0 }); }
  /** Where a car can be seen; inside the rock or far off in the fog it cannot. */
  seen(m: number): boolean { return !inCave(m) && (!this.fog || !this.lane || Math.abs(m - this.lane.x) < FOG); }
  /** Something at a metre that belongs to the play, not to the mountain. */
  at(m: number, up = 0): [number, number] { const p = place(m); return [p.x, p.y + up - this.cam]; }
  update(dt: number, follow = true): void {
    this.t += dt; const { lane } = this; if (lane && follow) { const to = Math.max(-70, place(Math.max(0, lane.x)).y + 118); this.cam += (to - this.cam) * Math.min(1, dt * 1.6); }
    for (const f of [...this.fixed, ...this.bays]) f.a.y = f.y - this.cam; this.valley.y = -300 - this.cam * 0.55 - 40;
    for (const [i, a] of this.mist.entries()) { a.x = Math.sin(this.t * 0.06 + i * 2) * 240; a.y = 60 + i * 92; a.alpha = 0.95; }
    for (const f of this.flashes) { f.t += dt; f.a.y = f.y - this.cam + f.t * 26; f.a.alpha = Math.max(0, Math.min(1, 2.2 - f.t * 1.4)); } this.flashes = this.flashes.filter((f) => { if (f.t > 1.6) f.a.kill(); return f.t <= 1.6; });
    if (!lane) return; if (this.van) { this.low += ((lane.inBay && lane.x > 1 && Math.abs(lane.v) < 3 ? 22 : 0) - this.low) * Math.min(1, dt * 5); this.set(this.van, lane.x, 1, this.low - 3, 2.4, 1, 84); this.van.beam.alpha = this.low > 12 ? 0 : 0.85; }
    for (const c of lane.cars) { let r = this.rigs.get(c.id); if (!r) { const n = c.kind === 'car' ? `car${c.id % CARS.length}` : c.kind; r = this.rig(n); this.rigs.set(c.id, r); r.body.alpha = 0; } const want = this.seen(c.x) && c.x > -30 ? 1 : 0, now = r.body.alpha + (want - r.body.alpha) * Math.min(1, dt * 9), w = ({ car: 84, bus: 128, timber: 166, sheep: 118, bike: 40 } as Record<Kind, number>)[c.kind], y = place(Math.max(0, c.x)).y - this.cam, near = c.state === 'wait' ? 20 : c.kind === 'bike' ? 14 : -4; const on = Math.abs(y) < 460; if (on) this.set(r, c.x, -1, near, 1 + (c.kind === 'bike' ? 0.2 : 0) + (1 - (c.id % 50) / 60) * 0.3, now, w); r.body.visible = r.beam.visible = r.glow.visible = on; if (c.kind === 'sheep' || c.kind === 'bike') r.beam.alpha *= 0.3; if (c.state === 'back') r.beam.alpha *= 0.4; }
    for (const [id, r] of this.rigs) if (!lane.cars.some((c) => c.id === id)) { r.body.kill(); r.beam.kill(); r.glow.kill(); this.rigs.delete(id); } void LEN; void PAL;
  }
}

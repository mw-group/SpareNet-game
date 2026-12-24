// The house as it is seen: cars, cable, needle and people follow lift.ts; nothing here decides anything.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { ART, HOUSE, PAL, prepare, type Face } from './art';
import { seatsOf, type Lift, type News, type Rider } from './lift';
import { hear } from './sounds';
import { write } from './ui';

const GROUND = -344, SLAB = 20, SHAFT = 88, WHEEL = 536, rad = Math.PI / 180;
interface Body { rider: Rider; body: Actor; plate: Actor; num: Actor; kg: Actor | null; x: number; y: number; tx: number; ty: number; car: number; slot: number; face: Face; walk: number; gone: number }
export class View {
  readonly fx: Fx;
  readonly lift: Lift;
  private ctx: Ctx;
  private blind: boolean;
  private size: (typeof HOUSE)[number];
  private storey: number;
  private cars: { back: Actor; base: Actor; water: Actor; cable: Actor; kg: Actor; w: number }[] = [];
  private needle: Actor;
  private lean = 0;
  private people = new Map<number, Body>();
  private slide = 0;
  private drip = 0;
  private glad = 0;
  constructor(ctx: Ctx, lift: Lift, blind = false) {
    this.ctx = ctx; this.lift = lift; this.blind = blind; this.fx = fx(ctx, { layer: 34 }); const z = (this.size = HOUSE[lift.n]); this.storey = z.storey * 4;
    prepare(ctx, ['sky', 'roof', 'wheel', 'needle', 'coin', ...[0, 1, 2, 3, 4].map((k) => `floor${k}-${z.storey}`), `car-a-${z.car}`, `car-b-${z.car}`, `base-a-${z.car}`, `base-b-${z.car}`, ...Array.from({ length: lift.n }, (_, k) => `plate${k}`)]);
    ctx.world.spawn({ x: 0, y: 0, image: 'sky', size: { width: 720, height: 1280 }, layer: -20 });
    for (let k = 0; k < lift.n; k++) { const y = GROUND + k * this.storey + this.storey / 2; ctx.world.spawn({ x: 0, y, image: `floor${k % 5}-${z.storey}`, layer: -10 }); const top = GROUND + (k + 1) * this.storey; for (const s of [-1, 1]) { const py = Math.min(top - 26, GROUND + k * this.storey + 58); ctx.world.spawn({ x: s * 338, y: py, image: `plate${k}`, size: { width: 40, height: 40 }, layer: -9 }); ctx.world.spawn({ x: s * 338, y: py, text: { text: String(k + 1), size: k > 8 ? 17 : 23, font: 'num', color: '#ffffff' }, layer: -8.9 }); } }
    ctx.world.spawn({ x: 0, y: GROUND + lift.n * this.storey + 64, image: 'roof', layer: -11 });
    ctx.world.spawn({ x: 0, y: WHEEL, image: 'wheel', size: { width: 178, height: 178 }, layer: -4 }); this.needle = ctx.world.spawn({ x: 0, y: WHEEL, image: 'needle', size: { width: 38, height: 92 }, layer: -3 });
    ['a', 'b'].forEach((n, c) => { const x = c ? SHAFT : -SHAFT, h = z.car * 4; this.cars.push({ cable: ctx.world.spawn({ x, y: 0, shape: { kind: 'rect', width: 6, height: 100, color: PAL.ink }, layer: -6 }), back: ctx.world.spawn({ x, y: 0, image: `car-${n}-${z.car}`, layer: -5 }), water: ctx.world.spawn({ x, y: 0, shape: { kind: 'rect', width: 136, height: 100, color: '#4fb8f0' }, layer: -4.5 }), base: ctx.world.spawn({ x, y: 0, image: `base-${n}-${z.car}`, layer: 4 }), kg: ctx.world.spawn({ x, y: 0, text: { text: '', size: 25, font: 'text', color: PAL.cream }, layer: 5 }), w: 0 }); void h; });
    for (const r of lift.waiting) this.add(r, false); lift.cars.forEach((c, i) => c.riders.forEach((r) => { this.add(r, false); this.board(r, i); const b = this.people.get(r.id)!; this.aim(b); b.x = b.tx; b.y = b.ty; }));
    this.update(0);
  }
  /** The height on which feet stand. */
  ground(f: number): number { return GROUND + SLAB + f * this.storey; }
  carAt(c: number): { x: number; y: number } { return { x: c ? SHAFT : -SHAFT, y: this.ground(this.lift.at(c)) }; }
  private add(r: Rider, walk = true): void {
    const { ctx } = this, s = this.size.man, wide = r.kind === 'piano', used = new Set([...this.people.values()].filter((b) => b.car < 0 && !b.gone && b.rider.from === r.from).flatMap((b) => (b.rider.kind === 'piano' ? [b.slot, b.slot ^ 1] : [b.slot]))), order = r.from % 2 ? [2, 3, 0, 1, 4, 5] : [1, 0, 2, 3, 4, 5];
    let slot = order.find((q) => !used.has(q) && (!wide || (q < 4 && !used.has(q ^ 1)))) ?? 4 + (r.id % 2); if (wide && slot < 4) slot &= ~1; const x = slot > 3 ? (slot === 4 ? -252 : 252) : wide ? (slot < 2 ? -250 : 250) : [-284, -214, 214, 284][slot], y = this.ground(r.from) + 40 * s;
    prepare(ctx, ['calm', 'step', 'glad', 'cross'].map((f) => `${r.kind}-${f}`)); const p = ART[`${r.kind}-calm`], side = x < 0 ? -1 : 1, from = walk ? side * 420 : x;
    const b: Body = { rider: r, body: ctx.world.spawn({ x: from, y, image: `${r.kind}-calm`, size: { width: p.w * 4 * s, height: p.h * 4 * s }, layer: slot > 3 ? 0.5 : 1 }), plate: ctx.world.spawn({ x: from, y, image: `plate${r.to}`, size: { width: 40, height: 40 }, layer: 2 }), num: ctx.world.spawn({ x: from, y, text: { text: String(r.to + 1), size: r.to > 8 ? 17 : 23, font: 'num', color: '#ffffff' }, layer: 2.1 }), kg: null, x: from, y, tx: x, ty: y, car: -1, slot, face: 'calm', walk: 0, gone: 0 };
    if (!this.blind) b.kg = ctx.world.spawn({ x, y: this.ground(r.from) - 11, text: { text: r.kind === 'traveler' ? '?' : String(r.kg), size: 24, font: 'text', color: r.kg < 0 ? '#7ae0ff' : r.kg >= 150 ? PAL.honey : PAL.cream }, layer: 1.5 }); this.people.set(r.id, b);
  }
  private board(r: Rider, c: number): void { const b = this.people.get(r.id); if (!b) return; b.car = c; b.kg?.kill(); b.kg = null; b.body.layer = 1 + (r.id % 7) * 0.05; b.plate.layer = 3; b.num.layer = 3.1; }
  /** Where somebody stands now: in a car side by side. */
  private aim(b: Body): void {
    if (b.car < 0 || b.gone) return; const list = this.lift.cars[b.car].riders, seats = list.map((r) => seatsOf(r.kind)), all = seats.reduce((p, q) => p + q, 0), i = list.indexOf(b.rider), at = seats.slice(0, i).reduce((p, q) => p + q, 0) + seats[i] / 2 - all / 2, gap = Math.min(44, 116 / Math.max(1, all)), c = this.carAt(b.car); b.tx = c.x + at * gap; b.ty = c.y + 40 * this.size.man;
  }
  tell(n: News): void {
    const { ctx } = this;
    if (n.what === 'come') { this.add(n.rider); hear(ctx, 'come', { volume: 0.35 }); }
    if (n.what === 'in') { this.board(n.rider, n.car); hear(ctx, 'in', { volume: 0.45, rate: 0.95 + Math.random() * 0.12 }); }
    if (n.what === 'out') { const b = this.people.get(n.rider.id); if (b) { b.gone = 0.01; b.face = 'glad'; b.tx = (n.car ? 1 : -1) * 420; b.plate.visible = b.num.visible = false; } this.glad++; hear(ctx, 'out', { volume: 0.5, rate: 1 + Math.min(4, this.glad) * 0.06 }); const at = this.carAt(n.car); for (let k = 0; k < (n.tip ?? 0); k++) { const q = ctx.world.spawn({ x: at.x + (k - 1) * 26, y: at.y + 70, image: 'coin', size: { width: 36, height: 36 }, layer: 30 }); void q.tween({ y: at.y + 140, alpha: 0.2 }, 0.7, 'out').then(() => q.kill()); } }
    if (n.what === 'walk') { const b = this.people.get(n.rider.id); if (b) { b.gone = 0.01; b.face = 'cross'; b.tx = (b.x < 0 ? -1 : 1) * 430; b.plate.visible = b.num.visible = false; b.kg?.kill(); b.kg = null; } hear(ctx, 'walk', { volume: 0.5 }); }
    if (n.what === 'stop') hear(ctx, n.grade === 2 ? 'stop' : 'off', { volume: 0.6 }); if (n.what === 'open') { this.glad = 0; hear(ctx, 'open', { volume: 0.45 }); } if (n.what === 'close') hear(ctx, 'close', { volume: 0.35 }); if (n.what === 'bump') hear(ctx, 'off', { volume: 0.5, rate: 0.8 }); if (n.what === 'still') hear(ctx, 'still', { volume: 0.5 });
    if (n.what === 'spill') { hear(ctx, 'spill', { volume: 0.6 }); [0, 1].forEach((c) => { if (this.lift.cars[c].riders.some((r) => r.spilled)) { const p = this.carAt(c); this.fx.burst({ look: 'dot', count: 14, life: [0.4, 0.8], speed: [80, 220], angle: 90, spread: 140, gravity: 600, size: [12, 8], color: '#ffffff' }, p.x, p.y + 50); } }); }
    if (n.what === 'drain') { const p = this.carAt(1 - this.lift.high); this.fx.burst({ look: 'dot', count: 14, life: [0.4, 0.7], speed: [40, 120], angle: 270, spread: 80, gravity: 500, size: [10, 8], color: '#8fd8f7' }, p.x, p.y - 34); }
  }
  update(dt: number): void {
    const { lift: l, ctx } = this, h = this.size.car * 4;
    this.cars.forEach((q, c) => {
      const p = this.carAt(c), bottom = p.y - 32; q.back.x = q.base.x = p.x; q.back.y = bottom + h / 2; q.base.y = bottom + h / 2; const top = bottom + h; q.cable.scaleY = Math.max(0.01, (WHEEL - top) / 100); q.cable.y = (WHEEL + top) / 2;
      const water = l.cars[c].water; q.w += (water - q.w) * Math.min(1, dt * 12); const f = (q.w / l.tank) * (h - 50); q.water.visible = f > 2; q.water.scaleY = Math.max(0.01, f / 100); q.water.x = p.x; q.water.y = p.y + f / 2; q.water.alpha = 0.72;
      const kg = Math.round(l.weight(c)), show = this.blind || l.cars[c].riders.some((r) => r.kind === 'traveler') ? '?' : String(kg); write(q.kg, show); q.kg.x = p.x; q.kg.y = p.y - 16;
    });
    const to = -Math.max(-1, Math.min(1, l.pull / 200)) * 72; this.lean += (to - this.lean) * Math.min(1, dt * 9); this.needle.angle = this.lean; this.needle.x = -Math.sin(this.lean * rad) * 25; this.needle.y = WHEEL + Math.cos(this.lean * rad) * 25;
    if (Math.abs(l.v) > 0.25 && (this.slide -= dt) < 0) { this.slide = 0.15; hear(ctx, 'slide', { volume: 0.12 + Math.abs(l.v) * 0.09, rate: 0.7 + Math.abs(l.v) * 0.32 }); }
    if (l.pour && l.cars[l.high].water < l.tank - 1) { const p = this.carAt(l.high), top = p.y - 32 + h; if ((this.drip -= dt) < 0) { this.drip = 0.2; hear(ctx, 'water', { volume: 0.4 }); this.fx.burst({ look: 'dot', count: 5, life: [0.25, 0.4], speed: [160, 240], angle: 270, spread: 14, gravity: 500, size: [12, 10], color: '#4fb8f0' }, p.x + 40, top - 16); } }
    const high = this.storey > 110; for (const [id, b] of this.people) {
      this.aim(b); const riding = b.car >= 0 && !b.gone, far = Math.abs(b.tx - b.x); if (riding && far < 2) b.x = b.tx; else { const v = (b.gone ? 260 : 420) * dt; b.x += Math.sign(b.tx - b.x) * Math.min(far, v); } if (riding) b.y = b.ty; else if (b.gone) b.gone += dt;
      const moving = far > 3; b.walk += dt; const f: Face = moving && Math.floor(b.walk * 7) % 2 ? (b.gone ? b.face : 'step') : b.gone ? b.face : b.rider.left < 10 && b.car < 0 ? 'cross' : 'calm'; b.body.setImage(`${b.rider.kind}-${f}`); b.body.x = b.x; b.body.y = b.y + (b.gone && b.face === 'glad' ? Math.abs(Math.sin(b.walk * 9)) * 8 : 0);
      const up = b.car < 0 && high, s = this.size.man; b.plate.x = b.num.x = b.x + (b.rider.kind === 'piano' && !up ? 22 : 0); b.plate.y = b.num.y = up ? b.y + 40 * s + 24 : b.y - 40 * s + 26;
      if (b.gone && far < 2) { b.body.kill(); b.plate.kill(); b.num.kill(); this.people.delete(id); }
    }
  }
}

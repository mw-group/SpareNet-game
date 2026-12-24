// The tower as it is seen: bells, rope, Tao and doves follow bells.ts; nothing here decides anything.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { ART, METAL, PAL, Q, REACH, SWING, TOWER, prepare } from './art';
import { TOGETHER, type Tower } from './bells';
import type { Day } from './days';
import { hear } from './sounds';
import { memory } from './store';

const TOP = 575, rad = Math.PI / 180;
/** Where each bell hangs. */
export const HANG = [[165, 211], [395, 211], [152, 403], [378, 403], [280, 618]].map(([x, y]) => ({ x: x - 280, y: TOP - y }));
export const FLOOR = TOP - 966;
/** One hanging bell; also used on the first page. */
export class BellLook {
  private n: number;
  private at: { x: number; y: number };
  private k: number;
  private body: Actor;
  private dim: Actor;
  private sing: Actor;
  want = true;
  private bright = 1;
  constructor(ctx: Ctx, n: number, at: { x: number; y: number }, k = 1, layer = -6) {
    this.n = n; this.at = at; this.k = k; prepare(ctx, [`bell${n}`, `bell${n}-sing`, `bell${n}-dim`]);
    const mk = (image: string, up: number): Actor => ctx.world.spawn({ ...at, image, size: { width: Q(n) * k, height: Q(n) * k }, layer: layer + n * 0.01 + up });
    this.body = mk(`bell${n}`, 0); this.sing = mk(`bell${n}-sing`, 0.002); this.dim = mk(`bell${n}-dim`, 0.004);
  }
  /** `x` is the place in the law, 1 at the star. `loud`: rings just now. */
  show(x: number, loud: boolean, dt: number): void {
    const a = x * SWING * rad, r = (Q(this.n) * this.k) / 2; this.bright += ((this.want ? 1 : 0) - this.bright) * Math.min(1, dt * 7);
    for (const q of [this.body, this.sing, this.dim]) { q.x = this.at.x + Math.sin(a) * r; q.y = this.at.y - Math.cos(a) * r; q.angle = x * SWING; }
    this.sing.alpha = loud ? 1 : 0; this.dim.alpha = loud ? 0 : 1 - this.bright;
  }
}
export class View {
  readonly fx: Fx;
  readonly tower: Tower;
  bells: BellLook[];
  /** The bells that are wanted now; the others stand back. */
  set: readonly number[] = [];
  /** Shines at the right moment, on the first two days. */
  shine: Actor;
  masters: Actor[] = [];
  private ctx: Ctx;
  private marks: { star: Actor[]; dot: Actor[]; arc: Actor }[] = [];
  private rope: Actor;
  private tao: Actor;
  private tug = 0;
  private glad = 0;
  private doves = new Map<number, Actor>();
  private soon: boolean[] = [];
  constructor(ctx: Ctx, tower: Tower, look: Day['look']) {
    this.ctx = ctx; this.tower = tower; this.fx = fx(ctx, { layer: 30 }); const snow = look === 'snow', t = snow ? 'tower-snow' : 'tower', s = snow ? 'street-snow' : 'street';
    prepare(ctx, [`sky-${look}`, t, s, 'rope', 'star', 'dot', 'tao-stand', 'tao-pull', 'tao-hold', 'tao-glad', 'dove-sleep', 'dove-fly', 'wave', ...METAL.map((_, i) => `arc${i}`), ...[0, 1, 2].flatMap((n) => [`master${n}`, `master${n}-glad`])]);
    ctx.world.spawn({ x: 0, y: 0, image: `sky-${look}`, size: { width: 720, height: 1280 }, layer: -20 }); ctx.world.spawn({ x: 0, y: TOP - TOWER.h / 2, image: t, layer: -10 }); ctx.world.spawn({ x: 0, y: -525, image: s, layer: -2 });
    this.shine = ctx.world.spawn({ x: 0, y: 82, shape: { kind: 'rect', width: 40, height: 690, color: '#fff2a8' }, layer: -7.5 }); this.shine.alpha = 0;
    this.rope = ctx.world.spawn({ x: 0, y: 78, image: 'rope', size: { width: 18, height: 686 }, layer: -7 });
    this.tao = ctx.world.spawn({ x: -2, y: FLOOR + 79, image: 'tao-stand', size: { width: 148, height: 167 }, layer: -3 });
    [-186, -110, 110].forEach((x, i) => this.masters.push(ctx.world.spawn({ x, y: FLOOR + 84, image: `master${i}`, size: { width: 74, height: 86 }, layer: -9 })));
    HANG.forEach((h, i) => {
      const r = REACH[i], p = ART[`arc${i}`], mk = (image: string, size: number, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, image, size: { width: size, height: size }, layer });
      const m = { arc: ctx.world.spawn({ x: h.x, y: h.y - r + p.h / 2 - 12, image: `arc${i}`, layer: -8 }), star: [-1, 1].map((s) => { const a = mk('star', 36, -5); a.x = h.x + Math.sin(s * SWING * rad) * r; a.y = h.y - Math.cos(SWING * rad) * r; return a; }), dot: [mk('dot', 22, -4.9), mk('dot', 22, -4.9)] }; this.marks.push(m);
    });
    this.bells = HANG.map((h, i) => new BellLook(ctx, i, h)); if (snow) this.fx.emitter({ look: 'dot', life: [6, 8], speed: [60, 100], angle: 262, spread: 14, size: [9, 9], color: '#ffffff', alpha: [0, 1, 1, 0], area: 420 }, { x: 0, y: 640, rate: 9, layer: 1 });
  }
  pull(): void { this.tug = 0.32; this.glad = 0; hear(this.ctx, 'pull', { volume: 0.35 }); }
  cheer(seconds = 1.6): void { this.glad = seconds; }
  dove(i: number | null): void {
    for (const [k, a] of this.doves) if (k !== i) { this.doves.delete(k); void a.tween({ x: a.x + 420, y: a.y + 260 }, 1.4, 'in').then(() => a.kill()); a.setImage('dove-fly'); }
    if (i !== null && !this.doves.has(i)) { const h = HANG[i], a = this.ctx.world.spawn({ x: h.x + 330, y: h.y + 320, image: 'dove-fly', size: { width: 84, height: 67 }, layer: -4 }); this.doves.set(i, a); void a.tween({ x: h.x + 52, y: h.y + 46 }, 1.1, 'out').then(() => { if (a.alive && this.doves.get(i) === a) a.setImage(this.tower.doves.has(i) ? 'dove-sleep' : 'dove-fly'); }); }
  }
  settle(i: number): void { this.doves.get(i)?.setImage('dove-sleep'); }
  /** Ticks and rings since the last frame. */
  news(): void {
    const { ctx, tower: t } = this, late = memory(ctx).delay, tick = (i: number): void => hear(ctx, `tick${i + 1}`, { volume: this.set.includes(i) ? 0.75 : 0.14 });
    t.bells.forEach((b, i) => { if (!late) return; const s = b.tick <= late; if (s && !this.soon[i] && b.high > 0.06) tick(i); this.soon[i] = s; });
    for (const n of t.news) {
      if (n.what === 'tick' && !late) tick(n.bell);
      if (n.what === 'ring') {
        const h = HANG[n.bell], want = this.set.includes(n.bell); hear(ctx, `ring${n.bell + 1}`, { volume: want ? 0.75 : 0.32 });
        const w = ctx.world.spawn({ x: h.x + REACH[n.bell] * 0.4, y: h.y - REACH[n.bell] * 0.7, image: 'wave', layer: -4 }); w.scaleX = w.scaleY = 0.5; w.alpha = want ? 1 : 0.35; void w.tween({ scaleX: 1.7, scaleY: 1.7, alpha: 0 }, 0.8, 'out').then(() => w.kill());
      }
      if (n.what === 'dove') { hear(ctx, 'dove', { volume: 0.6 }); const a = this.doves.get(n.bell), h = HANG[n.bell]; if (a) { a.setImage('dove-fly'); void a.tween({ x: h.x + 120, y: h.y + 150 }, 0.9, 'out').then(() => a.tween({ x: h.x + 52, y: h.y + 46 }, 2.6, 'in-out')).then(() => { if (a.alive) a.setImage('dove-sleep'); }); } }
    }
    t.news.length = 0;
  }
  update(dt: number): void {
    const { tower: t } = this; this.tug = Math.max(0, this.tug - dt); this.glad = Math.max(0, this.glad - dt);
    const k = Math.sin((this.tug / 0.32) * Math.PI); this.rope.y = 78 - k * 20; this.tao.y = FLOOR + 79 - k * 14 + (this.tug > 0 ? 8 : 0); this.tao.setImage(this.glad ? 'tao-glad' : t.held ? 'tao-hold' : this.tug > 0 ? 'tao-pull' : 'tao-stand');
    t.bells.forEach((b, i) => {
      const want = this.set.includes(i), since = t.time - b.rang, loud = since < 0.45, m = this.marks[i], r = REACH[i], h = HANG[i]; this.bells[i].want = want; this.bells[i].show(b.x, loud, dt); m.arc.alpha = want ? 1 : 0.35;
      m.star.forEach((a) => { a.alpha = want ? (since < TOGETHER ? 1 : 0.6) : 0.18; const s = since < TOGETHER && want ? 1.45 - (since / TOGETHER) * 0.45 : 1; a.scaleX = a.scaleY = s; });
      const at = Math.min(1, b.high) * SWING * rad; m.dot.forEach((a, s) => { const q = s ? at : -at; a.x = h.x + Math.sin(q) * r; a.y = h.y - Math.cos(q) * r; a.alpha = want ? 1 : 0.3; });
    });
  }
  confetti(x: number, y: number): void { this.fx.burst({ look: 'paper', count: 26, life: [0.9, 1.6], speed: [160, 420], angle: 90, spread: 70, size: [16, 14], gravity: 420, pickColor: true, color: [PAL.gold, PAL.red, PAL.cream, '#3fa08d'] }, x, y); }
}

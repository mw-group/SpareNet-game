// Walked by Five Dogs: a tangle on the grass, no clock. Pick a dog, pick its new place, over or under.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, need } from './art';
import { knot, order, path, run, type Cross } from './leash';
import { DOGY, HAND, LAYERS, Tangle } from './tangle';
import { LAYER, Notes, sk, write } from './ui';
import { T, langOf, say, type Lang } from './words';

export type Task = { kind: 'knot'; n: number } | { kind: 'bai'; w: Cross[] };

export class Untie {
  readonly task: Task; private ctx: Ctx; private lang: Lang; private on: { pause: () => void; end: () => void }; private w: Cross[]; private left: number; private past: { w: Cross[]; left: number }[] = [];
  private tangle: Tangle; private notes: Notes; private dog = -1; private to = -1; private marks: Actor[] = []; private count: Actor | null = null; private t = 0; private over = false; private held = false; private grab: { id: number; y: number; done: boolean } | null = null; private runs: number;
  constructor(ctx: Ctx, task: Task, on: Untie['on']) {
    this.ctx = ctx; this.task = task; this.on = on; const l = (this.lang = langOf(ctx)), k = task.kind === 'knot' ? knot(task.n) : null; this.w = k ? k.w : task.kind === 'bai' ? task.w.map((c) => ({ ...c })) : []; this.runs = k ? k.runs : 99; this.left = this.runs;
    need(ctx, ['ground', 'who-bai', 'spot', 'spot-on', 'down', 'b-back', 'b-over', 'b-under', 'glow', 'arrow']); ctx.world.spawn({ x: 0, y: 0, image: 'ground', size: { width: 700, height: 962 }, layer: LAYER.back }); this.tangle = new Tangle(ctx); this.tangle.set(this.w, true); this.tangle.stand(this.w, 0); this.tangle.sit(true); this.notes = new Notes(ctx, HAND); ctx.world.spawn({ x: 0, y: HAND - 44, image: 'who-bai', size: { width: 96, height: 128 }, layer: LAYERS.dog });
    this.tangle.dogs.forEach((a, d) => a.onTap(() => this.take(d))); sk.panel({ x: 0, y: 441, width: 524, height: 66, style: 'plate', layer: LAYER.hud }); const b = ctx.world.spawn({ x: -226, y: 441, image: 'b-back', size: { width: 60, height: 60 }, layer: LAYER.hud + 2 }); b.onTap(() => this.on.pause());
    write(ctx, -20, 441, say(task.kind === 'knot' ? T.knot : T.bai, l, task.kind === 'knot' ? task.n + 1 : 0), 27, C.cream, LAYER.hud + 2, { room: 270 }); if (k) this.count = write(ctx, 188, 442, '', 40, C.sun, LAYER.hud + 2, { font: 'num' });
    ([['over', true, -134, T.over], ['under', false, 134, T.beneath]] as const).forEach(([n, up, x, text]) => { const a = sk.panel({ x, y: -430, width: 254, height: 82, style: up ? 'main' : 'side', layer: LAYER.hud }); ctx.world.spawn({ x: x - 74, y: -429, image: 'b-' + n, size: { width: 82, height: 60 }, layer: LAYER.hud + 1 }); write(ctx, x + 40, -429, say(text, l), 27, C.night, LAYER.hud + 1, { room: 150 }); a.onTap(() => this.go(up)); });
    ([[-182, T.undo, () => this.undo()], [182, T.reset, () => this.reset()]] as const).forEach(([x, text, fn]) => { const a = sk.panel({ x, y: -336, width: 158, height: 58, style: 'side', layer: LAYER.hud }); write(ctx, x, -335, say(text, l), 22, C.night, LAYER.hud + 1, { room: 140 }); a.onTap(fn); });
    this.notes.say(say(k ? T.knotHow : T.baiHow, l, this.runs), 6); this.show();
  }
  private show(): void {
    for (const a of this.marks) a.kill(); this.marks = []; this.count?.setText(String(this.left)); if (this.over) return; const o = order(this.w), put = (n: string, x: number, y: number, w: number, h: number, layer: number): Actor => { const a = this.ctx.world.spawn({ x, y, image: n, size: { width: w, height: h }, layer }); this.marks.push(a); return a; };
    if (this.dog < 0) { o.forEach((d, i) => put('down', this.tangle.x(i), 326, 34, 34, LAYERS.sign).onTap(() => this.take(d))); return; } const from = o.indexOf(this.dog); put('glow', this.tangle.x(from), DOGY, 170, 190, LAYERS.dog - 1);
    for (let i = 0; i < 5; i++) if (i !== from) { const on = i === this.to, a = put(on ? 'spot-on' : 'spot', this.tangle.x(i), 340, on ? 88 : 66, on ? 88 : 66, LAYERS.sign); a.onTap(() => this.aim(i)); const b = put('arrow', this.tangle.x(i), 340, 32, 32, LAYERS.sign + 1); b.scaleX = i > from ? 1 : -1; b.onTap(() => this.aim(i)); }
    if (this.to >= 0) for (const i of path(from, this.to)) put('glow', this.tangle.x(i) + 44, 160, 90, 70, LAYERS.ring);
  }
  private aim(i: number): void { this.to = i; this.ctx.audio.play('tap', { volume: 0.5 }); this.show(); }
  take(d: number): void { if (this.over) return; const o = order(this.w), at = o.indexOf(d); if (this.dog >= 0 && this.dog !== d && this.to < 0) { this.aim(at); return; } this.dog = this.dog === d ? -1 : d; this.to = -1; this.ctx.audio.play('want', { volume: 0.4, rate: [1.25, 1.1, 0.8, 1, 0.65][d] }); this.show(); }
  go(up: boolean): void {
    if (this.over) return; if (this.dog < 0 || this.to < 0) { this.notes.say(say(T.knotHow, this.lang, this.left), 4); return; } if (this.left < 1) { this.notes.say(say(T.stuck, this.lang), 3); this.ctx.audio.play('no', { volume: 0.4 }); return; } this.past.push({ w: this.w.slice(), left: this.left }); const was = this.w.map((c) => ({ c, p: this.tangle.where(c) })), u = run(this.w, this.dog, this.to, [up, up, up, up]); this.left--; this.tangle.stand(this.w, 0.35); this.tangle.set(this.w); for (const q of was) if (!this.w.includes(q.c)) this.tangle.pop(q.p); this.dog = this.to = -1;
    if (u) for (let i = 0; i < u; i++) this.ctx.time.after(i * 0.13, () => this.ctx.audio.play('loose', { volume: 0.6, rate: 1 + i * 0.19 })); else this.ctx.audio.play('cross', { volume: 0.5 }); if (!this.w.length) { this.over = true; this.tangle.sit(true, true); this.notes.say(say(T.untied, this.lang), 3); this.ctx.audio.play('won', { volume: 0.5 }); this.ctx.time.after(1.5, () => this.on.end()); } else if (!this.left) this.notes.say(say(T.stuck, this.lang), 4); this.show();
  }
  undo(): void { const p = this.past.pop(); if (!p || this.over) return; this.w = p.w; this.left = p.left; this.back(); }
  reset(): void { if (!this.past.length || this.over) return; this.w = this.past[0].w; this.left = this.past[0].left; this.past = []; this.back(); }
  private back(): void { this.dog = this.to = -1; this.tangle.stand(this.w, 0.25); this.tangle.set(this.w); this.ctx.audio.play('tap', { volume: 0.5 }); this.show(); }
  update(dt: number, open: boolean): void {
    if (!open) return; const { input } = this.ctx; this.t += dt; this.notes.update(dt); if (this.over) return; if (input.pressed('pause')) { this.on.pause(); return; } if (input.pressed('dive') || input.pressed('sit')) { this.undo(); return; }
    for (const f of input.pointers) { if (f.pressed) this.grab = { id: f.id, y: f.y, done: false }; else if (this.grab && f.id === this.grab.id && f.down && !this.grab.done && Math.abs(f.y - this.grab.y) > 46) { this.grab.done = true; if (this.dog >= 0 && this.to >= 0) this.go(f.y > this.grab.y); } }
    // Keys: 1 to 5 or left and right pick, first the dog, then its place.
    [1, 2, 3, 4, 5].forEach((k) => { if (input.pressed('p' + k)) { const o = order(this.w); if (this.dog < 0) this.take(o[k - 1]); else if (o.indexOf(this.dog) === k - 1) this.take(this.dog); else this.aim(k - 1); } }); const s = input.stick('move'); if (Math.hypot(s.x, s.y) < 0.4) { this.held = false; } else if (!this.held) { this.held = true; const o = order(this.w); if (Math.abs(s.y) > Math.abs(s.x)) { this.go(s.y > 0); return; } const d = s.x > 0 ? 1 : -1; if (this.dog < 0) this.take(o[2]); else if (!this.lock) { const n = (o.indexOf(this.dog) + d + 5) % 5; this.dog = o[n]; this.to = -1; this.show(); } else { let n = this.to < 0 ? o.indexOf(this.dog) : this.to; do n = (n + d + 5) % 5; while (n === o.indexOf(this.dog)); this.aim(n); } }
    if (input.pressed('ok') && this.dog >= 0) { this.lock = !this.lock; if (this.lock) { const at = order(this.w).indexOf(this.dog); this.aim(at < 4 ? at + 1 : at - 1); } else { this.to = -1; this.show(); } } if (this.dog < 0) this.lock = false;
  }
  private lock = false;
}

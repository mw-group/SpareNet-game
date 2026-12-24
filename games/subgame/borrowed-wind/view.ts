// The sky seen from the side: ground, everything that shows the wind, balloons. What happens is decided in play.ts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clueSize, level, PAL, prepare, PX, type Clue } from './art';
import { hash } from './brush';
import { lengthOf, windOf, zoneAt, type Flight, type Sky } from './wind';

export const HERO = -230, FLOOR = -140;
const HAZE = 100;
interface Mark { a: Actor; x: number; zone: number; layer: number; clue: Clue; seed: number; pole: Actor | null; now: string }
interface Other { who: string; f: Flight; a: Actor; tag: Actor }
export class View {
  at = 0;
  readonly step: number;
  private ctx: Ctx;
  private sky: Sky;
  private fixed: { a: Actor; x: number; dx: number }[] = [];
  private hills: Actor[] = [];
  private marks: Mark[] = [];
  private others: Other[] = [];
  private me: Actor;
  private flame: Actor;
  private line: Actor;
  private bags: Actor[] = [];
  private streaks: Actor[] = [];
  private arrows: { a: Actor; x: number; until: number }[] = [];
  private night: Actor | null = null;
  private falling: { a: Actor; vx: number; vy: number }[] = [];
  private odd = false;
  private lean = 0;
  constructor(ctx: Ctx, sky: Sky, region: number, skin: number, fog: boolean) {
    this.ctx = ctx; this.sky = sky; const w = ctx.world, n = sky.layers, name = ['lake', 'field', 'valley', 'sea'][region]; this.step = n === 5 ? 88 : n === 3 ? 172 : 250; prepare(ctx, [`sky-${name}`, `far-${name}`, `balloon-me${skin}`, 'flame', 'gate', 'land', 'streak', 'bag', ...new Set(sky.zones.map((z) => `ground-${z.ground}`))]);
    w.spawn({ x: 0, y: 0, image: `sky-${name}`, layer: -30 }); if (sky.flip === 'swap') { prepare(ctx, ['sky-dusk']); this.night = w.spawn({ x: 0, y: 0, image: 'sky-dusk', layer: -29 }); this.night.alpha = 0; } for (let i = 0; i < 3; i++) this.hills.push(w.spawn({ x: 0, y: -160, image: `far-${name}`, layer: -28 }));
    let from = 0; sky.zones.forEach((z, i) => { const L = z.len * PX, g = w.spawn({ x: 0, y: FLOOR - 60 + 74 - 125, image: `ground-${z.ground}`, size: { width: L + 2, height: 250 }, layer: -20 }); this.fixed.push({ a: g, x: from + z.len / 2, dx: 0 }); if (i) this.fixed.push({ a: w.spawn({ x: 0, y: FLOOR - 60 + 270, shape: { kind: 'rect', width: 4, height: 540, color: '#ffffff80' }, layer: -21 }), x: from, dx: 0 }); this.clues(i, from); from += z.len; });
    // Beyond both ends the land goes on.
    for (const [x, g] of [[-100, sky.zones[0].ground], [from + 100, sky.zones[sky.zones.length - 1].ground]] as [number, string][]) this.fixed.push({ a: w.spawn({ x: 0, y: FLOOR - 60 + 74 - 125, image: `ground-${g}`, layer: -20.5 }), x, dx: 0 });
    this.fixed.push({ a: w.spawn({ x: 0, y: FLOOR - 60 + 176, image: 'gate', layer: -3 }), x: from, dx: 0 }); for (const s of sky.stations) this.fixed.push({ a: w.spawn({ x: 0, y: FLOOR - 60 + 70, image: 'land', size: { width: 150, height: 150 }, layer: -4 }), x: s, dx: 40 });
    this.me = w.spawn({ x: HERO, y: 0, image: `balloon-me${skin}`, layer: 12 }); this.flame = w.spawn({ x: HERO, y: 0, image: 'flame', layer: 11.9 }); this.flame.alpha = 0; this.line = w.spawn({ x: HERO, y: 0, shape: { kind: 'rect', width: 5, height: 100, color: '#fff1c4' }, layer: 11 }); this.line.alpha = 0; for (let i = 0; i < 14; i++) { const s = w.spawn({ x: 0, y: 0, image: 'streak', layer: 8 }); s.alpha = 0; this.streaks.push(s); } if (fog) for (let i = 0; i < 24; i++) w.spawn({ x: 330 + i * 12 + 300, y: 0, shape: { kind: 'rect', width: 600, height: 760, color: '#f4fbf61e' }, layer: 14 });
  }
  y(h: number): number { return FLOOR + h * this.step; }
  x(m: number): number { return HERO + (m - this.at) * PX; }
  heightAt(y: number): number { return Math.max(0, Math.min(this.sky.layers - 1, (y - FLOOR) / this.step)); }
  private clues(i: number, from: number): void {
    const { sky } = this, n = sky.layers, kinds: Clue[] = n === 5 ? ['smoke', 'sock', 'birds', 'puff', 'curl'] : n === 3 ? ['smoke', 'sock', 'puff'] : ['smoke', 'puff'], z = sky.zones[i], many = z.len > 180 ? 2 : 1, slots = n;
    for (let k = 0; k < many; k++) for (let l = 0; l < n; l++) { const u = many === 1 ? 0.1 + (0.8 * ((l * 2 + i) % slots)) / slots : k * 0.5 + 0.06 + (0.42 * ((l * 2 + i + k) % slots)) / slots, a = this.ctx.world.spawn({ x: 0, y: 0, image: 'streak', layer: kinds[l] === 'smoke' || kinds[l] === 'sock' ? -5 : -8 }); this.marks.push({ a, x: from + u * z.len + (hash(i, l, k) - 0.5) * 8, zone: i, layer: l, clue: kinds[l], seed: hash(l, i, k + 3), now: '', pole: kinds[l] === 'sock' ? this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 6, height: 400, color: PAL.ink }, layer: -5.1 }) : null }); }
  }
  add(who: string, f: Flight, label: string): void { prepare(this.ctx, [`balloon-${who}`]); const a = this.ctx.world.spawn({ x: 0, y: 0, image: `balloon-${who}`, layer: 9 - this.others.length * 0.1 }), tag = this.ctx.world.spawn({ x: 0, y: 0, text: { text: label, size: 26, font: 'text', color: PAL.ink }, layer: 9.5 }); this.others.push({ who, f, a, tag }); }
  /** The winds of some layers of a stretch, drawn as arrows for a while. */
  reveal(zone: number, layers: number[], t: number, seconds: number): void { let from = 0; for (let i = 0; i < zone; i++) from += this.sky.zones[i].len; const z = this.sky.zones[zone]; if (!z) return; for (const l of layers) { const v = windOf(this.sky, zone, l, t), n = level(v); prepare(this.ctx, [`arrow${n}`]); for (let k = 0; k < 4; k++) { const a = this.ctx.world.spawn({ x: 0, y: this.y(l) + 6, image: `arrow${n}`, layer: 7 }); a.scaleX = v < 0 ? -1 : 1; a.alpha = 0; void a.tween({ alpha: 1 }, 0.3); this.arrows.push({ a, x: from + z.len * (0.13 + k * 0.25), until: t + seconds }); } } }
  drop(image: string): void { prepare(this.ctx, [image]); this.falling.push({ a: this.ctx.world.spawn({ x: this.me.x, y: this.me.y - 70, image, layer: 10 }), vx: -30, vy: -20 }); }
  get spot(): { x: number; y: number } { return { x: this.me.x, y: this.me.y }; }
  placeOf(who: string): { x: number; y: number } | null { const o = this.others.find((q) => q.who === who); return o ? { x: o.a.x, y: o.a.y } : null; }
  update(dt: number, f: Flight, bags: number, over = 0): void {
    const { sky } = this; this.at = f.x + over; const t = f.t; for (const q of this.fixed) q.a.x = this.x(q.x) + q.dx; this.hills.forEach((a, i) => { a.x = ((((i * 1400 - this.at * PX * 0.18) % 4200) + 4200 + 1400) % 4200) - 1400; }); const odd = sky.bells.filter((b) => t >= b).length % 2 === 1; if (odd !== this.odd) { this.odd = odd; if (this.night) void this.night.tween({ alpha: odd ? 1 : 0 }, 5); }
    for (const m of this.marks) { const far = Math.abs(this.x(m.x)) > 1000; m.a.visible = !far; if (m.pole) m.pole.visible = !far; if (far) continue; const v = windOf(sky, m.zone, m.layer, t), n = level(v), name = `${m.clue}${n}`, [w, h] = clueSize(m.clue, n), s = v < 0 ? -1 : 1; if (name !== m.now) { prepare(this.ctx, [name]); m.a.setImage(name); m.now = name; } let x = this.x(m.x), y = this.y(m.layer); m.a.scaleX = s; if (m.clue === 'smoke') { y = FLOOR - 60 + 68; x += s * (w / 2 - 37); } else if (m.clue === 'sock') { y -= h / 2 - 30; const top = this.y(m.layer) + 14, low = FLOOR - 60; m.pole!.x = x; m.pole!.y = (top + low) / 2; m.pole!.scaleY = (top - low) / 400; x += s * (w / 2 - 20); } else { const p = (((t * v * 1.1) / 240 + m.seed) % 1 + 1) % 1; x += (p - 0.5) * 240; m.a.alpha = Math.min(1, p * 5, (1 - p) * 5); y += 10; } m.a.x = x; m.a.y = y; }
    this.lean += ((f.done || f.rest > 0 ? 0 : -Math.min(9, f.speed * 0.42)) - this.lean) * Math.min(1, dt * 2); this.me.x = HERO; this.me.y = this.y(f.h) + 6; this.me.angle = this.lean; this.flame.x = HERO + this.lean * 0.6; this.flame.y = this.me.y - 34; this.flame.alpha = f.burning ? 0.95 : 0; this.flame.scaleY = this.flame.scaleX = 1; if (f.rope > 0) { const top = this.me.y - 68, low = FLOOR - 70; this.line.alpha = 1; this.line.y = (top + low) / 2; this.line.scaleY = (top - low) / 100; this.line.x = HERO - 14; } else this.line.alpha = 0;
    while (this.bags.length > bags) this.bags.pop()!.kill(); while (this.bags.length < bags) this.bags.push(this.ctx.world.spawn({ x: 0, y: 0, image: 'bag', size: { width: 24, height: 24 }, layer: 12.5 })); this.bags.forEach((a, i) => { a.x = HERO - 18 + i * 18; a.y = this.me.y - 72; });
    for (const o of this.others) { const x = this.x(o.f.x) + (o.f.done ? 90 + (t - o.f.done) * 14 : 0), gone = x > 560; o.a.x = gone ? 600 : x; o.a.y = this.y(o.f.h) + 6; const s = gone ? 0.36 : 0.78; o.a.scaleX = o.a.scaleY = s; o.a.visible = x > -760 && !(o.f.done && gone); o.a.angle = gone ? 0 : -Math.min(8, o.f.speed * 0.4); o.tag.visible = o.a.visible && !gone && o.f.x > 0; o.tag.x = o.a.x; o.tag.y = o.a.y + 77; }
    for (let i = this.arrows.length - 1; i >= 0; i--) { const q = this.arrows[i]; q.a.x = this.x(q.x); if (t > q.until) { q.a.kill(); this.arrows.splice(i, 1); } } for (let i = this.falling.length - 1; i >= 0; i--) { const q = this.falling[i]; q.vy -= 260 * dt; q.a.x += (q.vx - f.speed * PX) * dt; q.a.y += q.vy * dt; if (q.a.y < FLOOR - 90) { q.a.kill(); this.falling.splice(i, 1); } }
    const fast = Math.max(0, Math.min(1, (Math.abs(f.speed) - 12) / 6)); this.streaks.forEach((s, i) => { s.alpha = fast * 0.75; s.x -= f.speed * PX * 0.5 * dt * (0.8 + (i % 5) * 0.12); if (s.x < -700 || !fast) { s.x = fast ? 700 : -640 + hash(i, 3) * 1300; s.y = this.me.y + (hash(i, Math.floor(t)) - 0.5) * 210; } });
  }
}
void HAZE; void lengthOf; void zoneAt;

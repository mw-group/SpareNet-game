// The sea as it is seen: tower, light, boats and rocks follow sea.ts; nothing here decides anything.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { ART, FAR, TOWER, prepare } from './art';
import { WAKE, type Boat, type News, type Rock, type Sea } from './sea';
import { hear } from './sounds';

/** Where the lamp stands on the screen. */
export const LAMP = { x: 0, y: 30 };
const S = 0.72, rad = Math.PI / 180;
const near = (a: number): number => { const s = Math.sin(a * rad); return 96 + (s < 0 ? 100 : -26) * s * s; };
const rim = (a: number): number => { const c = Math.cos(a * rad), s = Math.sin(a * rad); return 1 / Math.sqrt((c / 316) ** 2 + (s / (s > 0 ? 400 : 440)) ** 2); };
export function spot(a: number, f: number): { x: number; y: number } { const r = near(a) + (rim(a) - near(a)) * f; return { x: LAMP.x + Math.cos(a * rad) * r, y: LAMP.y + Math.sin(a * rad) * r }; }

interface BoatLook { dark: Actor; lit: Actor; ring: Actor; f: number; glow: number; step: number; name: string; gone: number; shown: number; home: number }
interface RockLook { dark: Actor; lit: Actor; glow: number; face: string; z: number; bang: Actor | null; sink: number }
/** Everything that a night needs, so that nothing is painted in the middle of it. */
export function ready(ctx: Ctx): void { prepare(ctx, ['sea-night', 'sea-day', 'tower', 'glow', 'zed', 'bang', 'gull', 'moon', 'sun', 'mirror', 'mirror-dark', 'horn', 'wind', 'hand', 'pause', 'oar', 'mai-calm', 'mai-glad', 'beam12', ...Object.keys(ART).filter((n) => /^(row|dinghy|ferry|ship|stone|twin|shy|ring)/.test(n))]); }

export class View {
  readonly fx: Fx;
  readonly sea: Sea;
  day: Actor;
  private ctx: Ctx;
  private boats = new Map<number, BoatLook>();
  private rocks = new Map<number, RockLook>();
  private beams: Actor[] = [];
  private mirrors: { dark: Actor; lit: Actor; was: boolean }[] = [];
  private docked = 0;
  private oars = 0;
  private snores = 1.5;
  private snow: boolean;
  dawn = false;
  constructor(ctx: Ctx, sea: Sea, snow = false) {
    this.ctx = ctx; this.sea = sea; this.snow = snow; this.fx = fx(ctx, { layer: 30 });
    ctx.world.spawn({ x: 0, y: 0, image: 'sea-night', layer: -20 });
    this.day = ctx.world.spawn({ x: 0, y: 0, image: 'sea-day', layer: -19 }); this.day.alpha = 0;
    ctx.world.spawn({ x: LAMP.x, y: LAMP.y - (TOWER.h / 2 - TOWER.lamp) * S, image: 'tower', size: { width: TOWER.w * S, height: TOWER.h * S }, layer: 5 });
    const g = ctx.world.spawn({ ...LAMP, image: 'glow', size: { width: 150, height: 150 }, layer: 6 }); g.alpha = 0.8;
    for (const m of sea.mirrors) { const p = spot(m.a, m.f), size = { width: 74, height: 84 }; this.mirrors.push({ dark: ctx.world.spawn({ ...p, image: 'mirror-dark', size, layer: 3 }), lit: ctx.world.spawn({ ...p, image: 'mirror', size, layer: 3.001 }), was: false }); }
    if (snow) this.fx.emitter({ look: 'soft', life: [5, 7], speed: [50, 90], angle: 262, spread: 16, size: [9, 7], color: '#e6f0fa', alpha: [0, 0.75, 0.75, 0], area: 420 }, { x: 0, y: 420, rate: 16, layer: 29 });
    this.update(0);
  }
  /** Which picture shows a beam of that half width. */
  private beamName(half: number, moon?: boolean): string { return moon ? 'beam10' : half > 11 ? 'beam12' : half === 7 ? 'beam7' : half > 7 ? 'beam8' : 'beam6'; }
  private light(): void {
    const list = this.sea.beams();
    list.forEach((l, i) => {
      const name = this.beamName(l.half, l.moon); let a = this.beams[i]; prepare(this.ctx, [name]);
      if (!a) this.beams.push((a = this.ctx.world.spawn({ x: 0, y: 0, image: name, layer: 1 }))); else a.setImage(name);
      a.visible = true; a.angle = l.a; a.x = LAMP.x + Math.cos(l.a * rad) * (FAR / 2); a.y = LAMP.y + Math.sin(l.a * rad) * (FAR / 2);
    });
    for (let i = list.length; i < this.beams.length; i++) this.beams[i].visible = false;
  }
  private boat(b: Boat): BoatLook {
    const { ctx } = this, name = b.kind === 'row' ? `row${b.id % 3}` : b.kind === 'dinghy' ? `dinghy${b.id % 3}` : b.kind, k = { row: 1.08, dinghy: 1, ferry: 0.98, ship: 0.86 }[b.kind], pic = ART[b.kind === 'row' ? 'row0a' : b.kind === 'dinghy' ? 'dinghy0' : b.kind], size = { width: pic.w * k, height: pic.h * k };
    const mk = (image: string): Actor => { const a = ctx.world.spawn({ x: 0, y: 0, image, size, layer: 8 }); a.alpha = 0; return a; };
    const v: BoatLook = { dark: mk(`${b.kind}-dark`), lit: mk(b.kind === 'row' ? `${name}a` : name), ring: ctx.world.spawn({ x: 0, y: 0, image: 'ring0', layer: 20 }), f: 1.06, glow: 0, step: b.id * 0.37, name, gone: 0, shown: 0, home: -1 };
    v.ring.alpha = 0; this.boats.set(b.id, v); return v;
  }
  private rock(r: Rock): RockLook {
    const { ctx } = this, size = { width: 114, height: 98 }, mk = (image: string): Actor => ctx.world.spawn({ x: 0, y: 0, image, size, layer: 8 });
    const v: RockLook = { dark: mk(`${r.kind}-dark`), lit: mk(`${r.kind}-0`), glow: 0, face: '0', z: 1 + (r.id % 5) * 0.7, bang: null, sink: 1 }; v.lit.alpha = 0; this.rocks.set(r.id, v); return v;
  }
  /** What has just happened, as something to see and hear. */
  tell(n: News): void {
    const { ctx } = this;
    if (n.what === 'home') { const p = spot(n.boat.a, 0); hear(ctx, 'home', { volume: 0.7, rate: 1 + Math.min(6, (n.chain ?? 1) - 1) * 0.12 }); this.fx.burst([{ look: 'star', count: 9, life: [0.5, 1], speed: [40, 170], size: [20, 0], color: ['#fff6d0', '#ffcf6a'], glow: true, spin: [20, 80] }, { look: 'ring', count: 1, life: 0.6, size: [30, 150], grow: 'out', color: '#ffe9a8', alpha: [0.7, 0], sizeVary: 0 }], p.x, p.y); }
    if (n.what === 'gone') { const p = spot(n.boat.a, 1); this.fx.burst({ look: 'smoke', count: 4, life: [0.8, 1.2], speed: [10, 40], size: [20, 60], color: '#cfe0f0', alpha: [0, 0.4, 0] }, p.x, p.y); }
    if (n.what === 'wake') {
      hear(ctx, 'wake', { volume: 0.6, rate: n.rock.kind === 'twin' ? 1.25 : 0.9 }); const p = spot(n.rock.a, n.rock.f), a = ctx.world.spawn({ x: p.x, y: p.y + 66, image: 'bang', layer: 22 }); a.scaleX = a.scaleY = 0.4; void a.tween({ scaleX: 1.1, scaleY: 1.1 }, 0.2, 'back'); ctx.time.after(0.9, () => a.kill());
      // A faint row of ripples from its eyes to the boat it has chosen: half a second to do something.
      if (n.boat) { const v = this.boats.get(n.boat.id), q = spot(n.boat.a, v?.f ?? 1); for (let i = 1; i < 6; i++) { const c = ctx.world.spawn({ x: p.x + ((q.x - p.x) * i) / 6, y: p.y + ((q.y - p.y) * i) / 6, image: 'glow', size: { width: 26, height: 14 }, layer: 7 }); c.alpha = 0; ctx.time.after(i * 0.05, () => { void c.tween({ alpha: 0.9 }, 0.12).then(() => c.tween({ alpha: 0 }, 0.7)).then(() => c.kill()); }); } }
    }
    if (n.what === 'bump') { hear(ctx, 'bump', { volume: 0.7 }); hear(ctx, 'splash', { volume: 0.5 }); const p = spot(n.boat!.a, this.boats.get(n.boat!.id)?.f ?? 1); this.fx.burst([{ look: 'drop', count: 16, life: [0.4, 0.8], speed: [120, 300], angle: 90, spread: 140, gravity: 600, size: [16, 8], color: ['#e6f4ff', '#8fc3ea'], face: 'flight' }, { look: 'ring', count: 1, life: 0.5, size: [30, 170], grow: 'out', color: '#cfe6f8', alpha: [0.8, 0], sizeVary: 0 }], p.x, p.y - 20); }
    if (n.what === 'hide') { const p = spot(n.rock.a, n.rock.f); hear(ctx, 'splash', { volume: 0.35, rate: 0.8 }); this.fx.burst({ look: 'ring', count: 2, life: [0.6, 1], size: [30, 130], grow: 'out', color: '#a9cbe6', alpha: [0.7, 0] }, p.x, p.y - 26); }
    if (n.what === 'hush') { const p = spot(n.rock.a, n.rock.f), a = ctx.world.spawn({ x: LAMP.x, y: LAMP.y, image: 'wind', layer: 22 }); hear(ctx, 'horn', { volume: 0.7 }); a.angle = Math.atan2(p.y - LAMP.y, p.x - LAMP.x) / rad; void a.tween({ x: p.x, y: p.y, scaleX: 1.5, scaleY: 1.5, alpha: 0.2 }, 0.45, 'out').then(() => a.kill()); }
  }
  update(dt: number): void {
    const { sea, ctx } = this, t = ctx.time.now, day = this.dawn;
    this.light(); if (day) for (const b of this.beams) b.visible = false;
    let rowing = 0;
    for (const b of sea.boats) {
      if (b.state === 'later') continue;
      const v = this.boats.get(b.id) ?? this.boat(b); v.step += dt;
      if (b.state === 'home' && v.home < 0) v.home = this.docked++;
      if (v.home >= 0) { // Moored in rows below the island.
        const n = v.home % 12, row = Math.floor(v.home / 12), x = day ? -270 + (n % 8) * 77 : -286 + n * 52, y = day ? 150 + (Math.floor(n / 8) + row * 2) * 86 + (n % 2) * 22 : LAMP.y - 236 - row * 56 - (n % 2) * 14, k = day ? 0.85 : 0.62; v.ring.alpha = Math.max(0, v.ring.alpha - dt * 2);
        for (const a of [v.lit, v.dark]) { a.x += (x - a.x) * Math.min(1, dt * 2.2); a.y += (y - a.y) * Math.min(1, dt * 2.2); a.scaleX += (k - a.scaleX) * Math.min(1, dt * 2); a.scaleY = a.scaleX; a.layer = 7 - a.y / 1000; }
        v.lit.alpha += (1 - v.lit.alpha) * Math.min(1, dt * 4); v.dark.alpha = 0; continue;
      }
      if (b.state === 'gone') { v.gone += dt; v.f += dt * 0.12; }
      const want = 1 - b.got / b.need, moves = b.lit && !b.scared && !b.blocked && b.state === 'coming'; if (b.state === 'coming') v.f += (want - v.f) * Math.min(1, dt * (want > v.f + 0.1 ? 5 : 9));
      v.shown = Math.min(1, v.shown + dt * 2); v.glow += ((day || (b.lit && b.state === 'coming') ? 1 : 0) - v.glow) * Math.min(1, dt * 12);
      const p = spot(b.a, v.f), bob = Math.sin(t * 1.6 + b.id) * 2, there = v.shown * Math.max(0, 1 - v.gone), side = Math.cos(b.a * rad) > 0.2 ? -1 : 1;
      for (const a of [v.dark, v.lit]) { a.x = p.x; a.y = p.y + bob; a.layer = 8 - p.y / 1000; a.scaleX = side * (b.scared ? 0.94 : 1); a.scaleY = b.scared ? 0.94 : 1; a.angle = Math.sin(t * 1.3 + b.id * 2) * 2; }
      v.lit.layer += 0.0004; v.lit.alpha = v.glow * there; v.dark.alpha = (this.snow ? 0.16 : 1) * there * (1 - v.glow * 0.999);
      if (b.kind === 'row') v.lit.setImage(`${v.name}${moves && v.step % 0.7 < 0.35 ? 'b' : 'a'}`);
      if (moves) rowing++;
      v.ring.setImage(`ring${Math.min(12, Math.round((b.got / b.need) * 12))}`); v.ring.x = p.x; v.ring.y = p.y + v.lit.height / 2 + 12; v.ring.alpha = day ? 0 : there * (b.got > 0.05 || b.lit ? (b.lit ? 1 : this.snow ? 0.25 : 0.65) : 0);
    }
    for (const r of sea.rocks) {
      const v = this.rocks.get(r.id) ?? this.rock(r), p = spot(r.a, r.f), awake = r.mood === 'look' || r.mood === 'swim', open = r.count / WAKE;
      const face = day ? 'belly' : awake ? 'cross' : r.mood === 'horn' ? 'yawn' : r.kind === 'shy' ? (r.lit ? '3' : '1') : open < 0.3 ? (r.lit && t % 5 < 1.2 ? 'yawn' : '0') : open < 0.55 ? '1' : open < 0.8 ? '2' : '3';
      if (face !== v.face) { v.face = face; v.lit.setImage(`${r.kind}-${face}`); if (face === '2' || (face === '3' && r.kind !== 'shy')) hear(ctx, 'snore', { volume: 0.3, rate: face === '3' ? 1.9 : 1.5 }); }
      v.sink += ((r.mood === 'hide' && !day ? 0 : 1) - v.sink) * Math.min(1, dt * 6);
      v.glow += ((day || awake || r.lit ? 1 : open > 0.4 ? 0.5 : 0) - v.glow) * Math.min(1, dt * 12);
      const breath = 1 + Math.sin(t * 1.5 + r.id * 1.7) * 0.02;
      if (v.sink > 0.12 || r.mood !== 'hide') for (const a of [v.dark, v.lit]) { a.x = p.x; a.y = p.y + 8 - (1 - v.sink) * 34; a.layer = 8 - p.y / 1000; a.scaleX = 1; a.scaleY = breath * (0.4 + 0.6 * v.sink); }
      v.lit.layer += 0.0004; v.lit.alpha = v.glow * v.sink; v.dark.alpha = (this.snow ? 0.2 : 1) * v.sink * (1 - v.glow * 0.999);
      v.z -= dt; if (v.z < 0 && !day) { v.z = 3.4; if (r.mood === 'sleep' && r.kind !== 'shy' && !r.lit) for (let i = 0; i < 2; i++) { const z = ctx.world.spawn({ x: p.x + 26, y: p.y + 34, image: 'zed', layer: 21 }); z.scaleX = z.scaleY = 0.5 + i * 0.25; z.alpha = 0; ctx.time.after(i * 0.5, () => { z.alpha = this.snow ? 0.2 : 0.75; void z.tween({ x: z.x + 22 + i * 8, y: z.y + 46, alpha: 0 }, 2.2, 'out').then(() => z.kill()); }); } }
    }
    this.mirrors.forEach((m, i) => { const on = sea.mirrors[i].lit; if (on && !m.was) hear(ctx, 'mirror', { volume: 0.35 }); m.was = on; m.lit.alpha += ((on || day ? 1 : 0) - m.lit.alpha) * Math.min(1, dt * 12); });
    this.oars -= dt; if (rowing && this.oars <= 0 && !day) { this.oars = 0.7; hear(ctx, 'row', { volume: Math.min(0.5, 0.25 + rowing * 0.08) }); }
    this.snores -= dt; if (this.snores <= 0 && !day) { this.snores = 5; if (sea.rocks.some((r) => r.mood === 'sleep' && r.kind !== 'shy')) hear(ctx, 'snore', { volume: 0.13 }); }
  }
}

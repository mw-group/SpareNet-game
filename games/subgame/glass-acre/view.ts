// Shows a box: the room, the glass, the ground and everything that lives in it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { BEASTS, HOMES, PLANTS } from './beings';
import type { Box, Guest, Home, Plant } from './box';
import { AIR, H, W, WATER } from './ground';
import { Light } from './light';
import { CELL, FLOOR, LEFT, TOP, px, py } from './look';
import { paint, PH, PW } from './paint';
import { plate, still } from './panel';

/** Layers. What swims lies over the water, a little see-through. */
const GROUND = 10, FISH = 12, HOUSE = 14, TREE = 16, FLOWER = 18, BEAST = 20, DROP = 34, GLOW = 44, GLASS = 46;
/** Animals are drawn larger than life beside the houses, or nobody would see them on a phone. */
const LARGE = 1.55;

interface Shown { a: Actor; pose: number }
export class View {
  private ground: Pixels; private light: Light; /** Grey over the sky while it rains or snows. */ private veil: Actor;
  private plants = new Map<number, { a: Actor; g: number; x: number; y: number }>(); private homes = new Map<number, { a: Actor; sails?: Actor; y: number }>(); private guests = new Map<number, Shown & { hole?: Actor }>();
  private drops: { a: Actor; y: number; end: number }[] = []; private seeds: Actor[] = []; private time = 0;
  constructor(private ctx: Ctx, private box: Box) {
    const mid = (TOP + FLOOR) / 2, high = TOP - FLOOR, wide = W * CELL;
    ctx.world.spawn({ x: 0, y: 0, image: 'room', size: { width: 1280, height: 720 }, layer: -70 });
    ctx.world.spawn({ x: 0, y: mid, image: 'sky', size: { width: wide, height: high }, layer: 0 });
    this.veil = ctx.world.spawn({ x: 0, y: mid, shape: { kind: 'rect', width: wide, height: high, color: '#7890a6' }, layer: 2 }); this.veil.alpha = 0;
    this.ground = pixels(ctx, { x: 0, y: mid, width: wide, height: high, cols: PW, rows: PH, layer: GROUND, smooth: true });
    plate(0, mid, wide + 6, high + 6, 'glass', GLASS);
    for (const s of [-1, 1]) plate(s * (wide / 2 + 6), mid, 12, high + 16, 'post', GLASS + 1);
    plate(0, TOP + 10, wide + 44, 26, 'lid', GLASS + 2); plate(0, FLOOR - 20, wide + 56, 44, 'base', GLASS + 2);
    this.light = new Light(ctx, box); box.ground.dirty.fill(1);
  }
  update(dt: number): void {
    const { box } = this; this.time += dt;
    if (paint(box.ground, this.ground.data)) this.ground.paint();
    this.light.update(dt); this.showPlants(dt); this.showHomes(dt); this.showGuests(); this.showSeeds(); this.rain(dt);
    this.veil.alpha += ((box.sky === 'clear' ? 0 : box.sky === 'rain' ? 0.5 : 0.62) - this.veil.alpha) * Math.min(1, dt * 1.2);
  }
  private showPlants(dt: number): void {
    const { plants, box, ctx } = this, live = new Set<number>();
    for (const q of box.plants) {
      live.add(q.id); const k = PLANTS[q.k], tree = k.sheet === 'trees', full = k.high * CELL * q.size * (tree ? 1.12 : 1.4); let s = plants.get(q.id);
      if (!s) {
        const h = tree ? full * 1.15 : full, w = tree ? (h * 200) / 230 : (h * 72) / 96;
        const a = still(ctx, 0, 0, k.sheet, k.frame, w, h, k.id === 'weed' ? FISH - 1 : tree ? TREE : FLOWER);
        plants.set(q.id, (s = { a, g: q.g, x: q.x, y: q.y }));
      }
      // Grows and moves without jumps.
      s.g += (q.g - s.g) * Math.min(1, dt * 3); s.y += (q.y - s.y) * Math.min(1, dt * 9);
      let g = 0.12 + 0.88 * Math.sqrt(Math.max(0, s.g)); const line = k.id === 'lily' ? box.surface(q.x) : -1, foot = line >= 0 ? line + 1 : s.y + (tree ? 2 : 1);
      if (tree) g = Math.min(g, (foot * CELL + 6) / s.a.height); // the lid keeps the crowns down
      s.a.scaleX = g * (q.flip ? -1 : 1); s.a.scaleY = g; const side = tree ? Math.max(0, (W * CELL) / 2 - s.a.width * g * 0.46) : 1e9; s.a.x = Math.max(-side, Math.min(side, px(q.x + 0.5))); // crowns stay behind the glass
      s.a.y = py(foot) + (s.a.height * g) / 2;
      if (k.id === 'weed') s.a.angle = Math.sin(this.time * 0.6 + q.x) * 2.5;
      s.a.alpha = (q.bad > 6 ? Math.min(1, q.g * 2) : 1) * (k.id === 'weed' ? 0.75 : 1);
    }
    for (const [id, s] of plants) if (!live.has(id)) { void s.a.tween({ alpha: 0 }, 0.4).then(() => s.a.kill()); plants.delete(id); }
  }
  private showHomes(dt: number): void {
    const { homes, box, ctx } = this, live = new Set<number>();
    for (const h of box.homes) {
      live.add(h.id); let s = homes.get(h.id); const k = HOMES[h.k];
      if (!s) { homes.set(h.id, (s = { ...this.homePicture(h, HOUSE), y: h.y })); const a = s.a, sx = a.scaleX; a.scaleX = sx * 0.8; a.scaleY = 0.8; void a.tween({ scaleX: sx, scaleY: 1 }, 0.3, 'out'); }
      s.y += (h.y - s.y) * Math.min(1, dt * 9); this.placeHome(s, h, s.y);
      if (s.sails) s.sails.angle -= dt * 16;
      void k;
    }
    for (const [id, s] of homes) if (!live.has(id)) { s.a.kill(); s.sails?.kill(); homes.delete(id); }
    void ctx;
  }
  /** The picture of something built, also for the one under the finger before it is set down. */
  homePicture(h: Home, layer: number): { a: Actor; sails?: Actor } {
    const k = HOMES[h.k], { ctx } = this;
    if (k.group === 'bridge') return { a: ctx.world.spawn({ x: 0, y: 0, image: 'bridge', size: { width: h.long * CELL * 1.06, height: k.size * CELL }, layer: layer + 1 }) };
    const a = still(ctx, 0, 0, 'builds', k.frame, k.size * CELL, k.size * CELL, k.id === 'lantern' || k.group === 'house' ? layer : layer + 1);
    return k.id === 'mill' ? { a, sails: ctx.world.spawn({ x: 0, y: 0, image: 'sails', size: { width: 118, height: 118 }, layer: layer + 1 }) } : { a };
  }
  placeHome(s: { a: Actor; sails?: Actor }, h: Home, y = h.y): void {
    const k = HOMES[h.k]; s.a.x = px(h.x); s.a.y = k.group === 'bridge' ? py(y) + 12 : py(y + 1) + (k.size * CELL) / 2;
    if (s.sails) { s.sails.x = px(h.x); s.sails.y = py(y - k.size * 0.68); }
  }
  private showGuests(): void {
    const { guests, box, ctx } = this, live = new Set<number>();
    for (const g of box.guests) {
      live.add(g.id); const b = BEASTS[g.s]; let s = guests.get(g.id);
      const high = b.high * CELL * LARGE;
      if (!s) {
        if (b.way === 'glow') s = { a: ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 3.4, color: '#f6ff9c' }, layer: GLOW }), pose: 0 };
        else s = { a: still(ctx, 0, 0, b.sheet, b.row * 4, (high * 84) / 68, high, b.way === 'swim' ? FISH : b.way === 'dig' ? GROUND + 2 : BEAST), pose: 0 };
        if (b.way === 'dig') s.hole = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: b.id === 'mole' ? 25 : 11, color: '#3a2417' }, layer: GROUND + 1 });
        guests.set(g.id, s);
      }
      if (b.way === 'glow') { s.a.x = px(g.x); s.a.y = py(g.y); s.a.alpha = g.here * (0.45 + 0.45 * Math.sin(this.time * 1.3 + g.id * 2)); continue; }
      if (s.pose !== g.pose) { s.pose = g.pose; s.a.play('f' + (b.row * 4 + g.pose)); }
      s.a.x = px(g.x); s.a.scaleX = g.face; s.a.alpha = g.here * (b.way === 'swim' ? 0.86 : 1);
      const mid = b.way === 'swim' || b.way === 'dig' || (b.way === 'insect' && g.mode === 1);
      s.a.y = py(g.y) + (mid ? 0 : high / 2 - (b.way === 'float' ? 8 : b.way === 'bird' || b.way === 'insect' ? 2 : 4));
      if (s.hole) { s.hole.x = s.a.x; s.hole.y = s.a.y - high * (b.id === 'mole' ? 0.24 : 0.38); s.hole.scaleX = b.id === 'mole' ? 1.35 : 2.3; s.hole.alpha = g.here * 0.85; }
    }
    for (const [id, s] of guests) if (!live.has(id)) { s.a.kill(); s.hole?.kill(); guests.delete(id); }
  }
  private showSeeds(): void {
    const { seeds, box, ctx } = this;
    while (seeds.length < box.seeds.length) seeds.push(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 3, color: '#6b4a22' }, layer: DROP }));
    seeds.forEach((a, i) => { const s = box.seeds[i]; a.visible = !!s; if (s) { a.x = px(s.x); a.y = py(s.y); a.scaleX = a.scaleY = s.tree ? 1.7 : 1; } });
  }
  private rain(dt: number): void {
    const { box, drops, ctx } = this, want = box.sky === 'rain' ? 84 : 0;
    if (drops.length < want) drops.push({ a: ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3, height: 18, color: '#6a9fb8', radius: 1.5 }, layer: DROP }), y: H, end: 0 });
    for (const d of drops) {
      if (d.y >= d.end) { if (!want) { d.a.visible = false; continue; } const x = (Math.random() * W) | 0; let y = 0; while (y < H && box.ground.mat[y * W + x] === AIR) y++; d.a.x = px(x); d.y = -Math.random() * 60; d.end = y; }
      d.y += dt * 170; d.a.visible = d.y > 2 && d.y < d.end; d.a.alpha = 0.75; d.a.y = py(d.y);
    }
  }
  /** The animal nearest to a point of the screen, within a finger's width. */
  guestAt(x: number, y: number): Guest | null { let best: Guest | null = null, far = 34; for (const g of this.box.guests) { const s = this.guests.get(g.id); if (!s || g.here < 0.4 || BEASTS[g.s].way === 'glow') continue; const d = Math.hypot(s.a.x - x, s.a.y - y); if (d < far) { far = d; best = g; } } return best; }
  spot(q: Plant | Guest): { x: number; y: number } { return { x: px(q.x), y: py(q.y) }; }
}
export { LEFT, WATER };

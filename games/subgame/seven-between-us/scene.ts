// What a street looks like: ground, things that stand about, people with stacks of hats, corks, train, rain, evening.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INK, PICTURES, ready } from './art';
import { pic } from './kit';
import { type Block, type Cork, type Kind, type Man, ROLL, SPEC, trainAt, trainDir, type World } from './rules';

export const CELL = 64, X0 = -512, Y0 = 292;
export const sx = (x: number): number => X0 + x * CELL, sy = (y: number): number => Y0 - y * CELL;
/** Whoever stands lower on the screen stands in front. */
const depth = (y: number): number => 10 + y * 0.8;
const deg = 180 / Math.PI;

const PROPS: Record<string, string> = { o: 'barrel', t: 'trough', p: 'post', c: 'crate', s: 'linen', w: 'fence', m: 'mirror', M: 'forms', k: 'stall', b: 'bench', '/': 'slant', '\\': 'slant' }, FLAT: Record<string, string> = { '=': 'rail', '~': 'gutter', ',': 'porch', l: 'slope' };

export class Town {
  private forms = new Map<string, Actor>(); private extra: Actor[] = []; private drops: Actor[] = []; private rain = false; private night = false; private rails = 0; private cars: Actor[][] = [];
  private ctx: Ctx; private w: World;
  constructor(ctx: Ctx, w: World, look: number) {
    this.ctx = ctx; this.w = w; pic(ctx, 'ground' + look, 0, 0, 0);
    w.grid.forEach((row, j) => [...row].forEach((c, i) => {
      if (c === '#') { const side = Math.floor(i / 4) % 2 ? 'b' : 'a', low = w.grid[j + 1]?.[i] !== '#'; pic(ctx, `${low ? 'front' : 'roof'}_${side}${look}`, sx(i + 0.5), sy(j + 0.5), depth(j + 0.9)); return; }
      if (FLAT[c]) { if (c !== '=') { const a = pic(ctx, FLAT[c], sx(i + 0.5), sy(j + 0.5), 1); if (c === 'l' && !w.rain) a.alpha = 0.5; } return; }
      if (c === 'W') { if (w.grid[j][i - 1] === 'W' || w.grid[j - 1]?.[i] === 'W') return; const deep = w.grid[j + 1]?.[i] === 'W', name = deep ? 'well_big' : 'well'; this.stand(name, i + 1, j + (deep ? 2 : 1)); return; }
      const name = PROPS[c]; if (!name) return; const a = this.stand(name, i + 0.5, j + 1); if (c === '\\') a.scaleX = -1; if (c === 'M') this.forms.set(i + ',' + j, a);
    }));
    this.weather();
  }
  private stand(name: string, x: number, bottom: number): Actor { return pic(this.ctx, name, sx(x), sy(bottom) + PICTURES[name].h / 2, depth(bottom - 0.1)); }
  /** Rain, evening and rails come and go on hat day. */
  weather(): void {
    const { ctx, w } = this;
    if (w.rails.length !== this.rails) { for (const a of this.extra) a.kill(); this.extra = []; for (const c of this.cars) for (const a of c) a.kill(); this.cars = []; this.rails = w.rails.length; for (const j of w.rails) for (let i = 0; i < 16; i++) this.extra.push(pic(ctx, 'rail', sx(i + 0.5), sy(j + 0.5), 1)); const pair = w.rails.length === 2 && w.rails[1] - w.rails[0] === 1; w.rails.forEach((j, k) => { if (pair && k) return; const y = pair ? j + 1.4 : j + 0.9, cars = [pic(ctx, 'engine', -2000, sy(y) + 40, depth(y)), pic(ctx, 'wagon', -2000, sy(y) + 28, depth(y)), pic(ctx, 'wagon', -2000, sy(y) + 28, depth(y))]; for (const a of cars) a.scaleX = -trainDir(w, k); this.cars.push(cars); }); }
    if (w.night !== this.night) {
      this.night = w.night; for (const a of this.dark) a.kill(); this.dark = [];
      if (w.night) { this.dark.push(ctx.world.spawn({ x: 0, y: -34, layer: 19, shape: { kind: 'rect', width: 1024, height: 652, color: INK + '6e' } })); const at: [number, number][] = [[2, 1], [13, 1], [8, 4], [3, 8], [12, 8]]; for (const [x, y] of at) this.dark.push(pic(ctx, 'light', sx(x + 0.5), sy(y + 0.5), 19.1, { width: 288, height: 288 }), pic(ctx, 'lantern', sx(x + 0.5), sy(y + 0.5) + 24, 19.2)); }
    }
    if (w.rain !== this.rain) { this.rain = w.rain; for (const a of this.drops) a.kill(); this.drops = []; if (w.rain) for (let i = 0; i < 44; i++) { const a = ctx.world.spawn({ x: Math.random() * 1100 - 550, y: Math.random() * 640 - 340, layer: 20, shape: { kind: 'rect', width: 4, height: 28, color: '#dff5f8aa' } }); a.angle = -14; this.drops.push(a); } }
  }
  private dark: Actor[] = [];
  /** Hat forms that fall over stand up somewhere else. */
  moved(x: number, y: number, tx: number, ty: number): void { const a = this.forms.get(x + ',' + y); if (!a) return; this.forms.delete(x + ',' + y); this.forms.set(tx + ',' + ty, a); void a.tween({ angle: 90, alpha: 0 }, 0.25).then(() => { a.x = sx(tx + 0.5); a.y = sy(ty + 1) + PICTURES.forms.h / 2 + 60; a.angle = 0; a.layer = depth(ty + 0.9); return a.tween({ y: a.y - 60, alpha: 1 }, 0.25, 'out'); }); }
  step(dt: number): void {
    for (const a of this.drops) { a.y -= 760 * dt; a.x -= 190 * dt; if (a.y < -340) { a.y += 630; a.x = Math.random() * 1100 - 500; } a.visible = Math.abs(a.x) < 505; }
    const x = trainAt(this.w); this.cars.forEach((cars, k) => { const dir = trainDir(this.w, k); cars.forEach((a, i) => { const at = x - (i ? 1.0 + i * 2.2 : 0), p = dir > 0 ? at : 16 - at; a.visible = x > -50 && p > -2 && p < 18; a.x = sx(p); }); });
  }
}

/** A person: body, hats, gun, parasol, and one red dot over the hats for each cork in the pocket. */
export class Person {
  private body: Actor; private shade: Actor; private hats: Actor[] = []; private gun: Actor | null = null; private cover: Actor | null = null; private dots: Actor[] = []; private bang: Actor; private name = ''; private walked = 0; private lift = 0; private seen = '';
  private ctx: Ctx; readonly kind: string; private hat: string;
  constructor(ctx: Ctx, kind: Kind | 'me', hat: string = kind) {
    this.ctx = ctx; this.kind = kind; this.hat = hat; const names: string[] = []; for (const d of ['d', 's', 'u']) names.push(`${kind}_${d}0`, `${kind}_${d}1`); ready(ctx, names); this.shade = pic(ctx, 'shadow', 0, 0, 3); this.body = pic(ctx, kind + '_d0', 0, 0, 10); this.bang = pic(ctx, 'brim', 0, 0, 22); this.bang.visible = false;
    if (kind !== 'thief') this.gun = pic(ctx, 'gun', 0, 0, 10); if (kind === 'parasol') { ready(ctx, ['parasol_shut']); this.cover = pic(ctx, 'parasol', 0, 0, 10); }
  }
  get all(): Actor[] { return [this.body, this.shade, ...this.hats, ...this.dots, this.bang, ...(this.gun ? [this.gun] : []), ...(this.cover ? [this.cover] : [])]; }
  /** `spin`: how far through a roll, 0 to 1. `up`: the brim. */
  place(p: { x: number; y: number; face: number; hats: number; held: number; walks: boolean; aim: number; stun: number; pale: number; spin: number; rx: number }, dt: number): void {
    this.walked = p.walks ? this.walked + dt * 7 : 0; const leg = Math.floor(this.walked) % 2, c = Math.cos(p.face), s = Math.sin(p.face), way = Math.abs(c) > 0.6 ? 's' : s > 0 ? 'd' : 'u', name = `${this.kind}_${way}${p.stun > 0 ? 1 : leg}`; if (name !== this.name) { this.name = name; this.body.setImage(name); }
    const x = Math.round(sx(p.x) / 4) * 4, y = Math.round((sy(p.y) + 22) / 4) * 4, layer = depth(p.y), left = way === 's' && c < 0, turn = p.spin * 360 * (p.rx < 0 ? 1 : -1), a = turn / deg, cos = Math.cos(a), sin = Math.sin(a);
    this.body.x = x; this.body.y = y; this.body.scaleX = left ? -1 : 1; this.body.angle = turn; this.body.layer = layer; this.shade.x = x; this.shade.y = y - 36;
    while (this.hats.length > p.hats) this.hats.pop()!.kill(); while (this.hats.length < p.hats) this.hats.push(pic(this.ctx, 'hat_' + this.hat, 0, 0, layer));
    this.lift += ((p.aim > 0 ? 1 : 0) - this.lift) * Math.min(1, dt * 18);
    // The stack leans a little against the way it walks; rolling, it turns with the body.
    const h0 = 38, close = p.hats > 5 ? 13 : 18; this.hats.forEach((h, i) => { const u = (i % 2 ? 2 : -2) - (p.walks ? c * i * 1.5 : 0), v = h0 + i * close + (i === 0 ? 0 : this.lift * 5); h.x = x + u * cos - v * sin; h.y = y + u * sin + v * cos; h.angle = turn + this.lift * (left ? -1 : 1) * 12; h.scaleX = left ? -1 : 1; h.layer = layer + 0.01 * (i + 1); });
    const top = y + 62 + p.hats * close; this.bang.visible = p.aim > 0; this.bang.x = x; this.bang.y = top + 26;
    if (this.gun) { const g = p.held > 0 ? 'gun_full' : 'gun'; if (g !== this.seen) { this.seen = g; this.gun.setImage(g); } this.gun.visible = p.spin === 0 && (p.held > 0 || this.kind === 'me'); this.gun.x = x + c * 30; this.gun.y = y - 10 - s * 22; this.gun.angle = -p.face * deg; this.gun.scaleY = c < 0 ? -1 : 1; this.gun.layer = layer + (s < -0.3 ? -0.05 : 0.2); }
    if (this.cover) { const shut = p.aim > 0 || p.stun > 0; this.cover.setImage(shut ? 'parasol_shut' : 'parasol'); this.cover.x = x + c * (shut ? 30 : 34) - (shut ? s * 16 : 0); this.cover.y = y - s * 30 - (shut ? 14 : 0); this.cover.angle = shut ? -60 : -p.face * deg; this.cover.layer = layer + (s < 0 ? -0.1 : 0.3); }
    while (this.dots.length > p.held) this.dots.pop()!.kill(); while (this.dots.length < p.held) this.dots.push(pic(this.ctx, 'dot_red', 0, 0, 21.5)); this.dots.forEach((d, i) => { d.x = x + (i - (p.held - 1) / 2) * 24; d.y = top + (p.aim > 0 ? 62 : 8); });
    for (const q of this.all) q.alpha = p.pale;
  }
  man(m: Man, dt: number): void { this.place({ x: m.x, y: m.y, face: m.face, hats: m.hats, held: m.held, walks: m.walks, aim: m.aim, stun: m.stun, pale: m.born > 0 ? 1 - m.born : 1, spin: 0, rx: 1 }, dt); }
  hero(w: World, dt: number): void { const m = w.me; this.place({ x: m.x, y: m.y, face: m.face, hats: m.hats, held: m.held, walks: m.walks, aim: 0, stun: 0, pale: m.safe > 0.1 ? 0.6 : 1, spin: m.roll > 0 ? 1 - m.roll / ROLL : 0, rx: m.rx }, dt); }
  /** Without a hat there is nothing left but to walk home, hands over the head. */
  home(x: number): void { const to = x < 8 ? -1 : 17, l = [this.body, this.shade]; for (const a of this.all) if (!l.includes(a)) a.kill(); this.hats = []; const s = Math.abs(to - x) / 6; this.body.setImage(`${this.kind}_s1`); this.body.scaleX = to < 0 ? -1 : 1; for (const a of l) void a.tween({ x: sx(to), alpha: 0.2 }, s, 'in').then(() => a.kill()); }
  gone(): void { for (const a of this.all) a.kill(); }
}
export const aimTime = (m: Man): number => SPEC[m.kind].aim;

/** All corks one can see, and the shine that goes round those that lie. */
export class Corks {
  private list = new Map<Cork, { a: Actor; ring: Actor; t: number }>(); private kicked = new Map<Block, Actor>(); private ctx: Ctx; private clock = 0;
  constructor(ctx: Ctx) { this.ctx = ctx; ready(ctx, ['cork', 'shine', 'dot_red']); }
  step(w: World, dt: number): void {
    this.clock += dt; for (const [c, v] of this.list) if (!w.corks.includes(c)) { v.a.kill(); v.ring.kill(); this.list.delete(c); }
    for (const c of w.corks) {
      let v = this.list.get(c); if (!v) { v = { a: pic(this.ctx, 'cork', 0, 0, 21), ring: pic(this.ctx, 'shine', 0, 0, 20.9), t: c.id * 0.3 }; this.list.set(c, v); } v.t += dt; const seen = c.st !== 'under' && c.st !== 'well' && c.st !== 'train', x = sx(c.x), y = sy(c.y), s = Math.hypot(c.vx, c.vy); v.a.visible = seen; v.a.x = x; v.a.y = y; v.a.angle -= (c.vx >= 0 ? 1 : -1) * s * 60 * dt; v.a.scaleX = v.a.scaleY = c.st === 'fly' || c.st === 'crowd' ? 1.15 : 1;
      const f = (v.t % 2) / 0.9; v.ring.visible = seen && c.st === 'rest' && f < 1; v.ring.x = x; v.ring.y = y; v.ring.scaleX = v.ring.scaleY = 0.7 + f * 0.5; v.ring.alpha = 0.8 * (1 - f);
    }
    for (const [b, a] of this.kicked) if (!w.blocks.includes(b)) { a.kill(); this.kicked.delete(b); } for (const b of w.blocks) { let a = this.kicked.get(b); if (!a) { a = pic(this.ctx, 'hat_hatter', 0, 0, 12, { width: 90, height: 50 }); this.kicked.set(b, a); } a.x = sx(b.x); a.y = sy(b.y); a.angle = Math.sin(b.t * 9) * 10; }
  }
}

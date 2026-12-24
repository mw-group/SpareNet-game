// What is saved, and the room on the screen: floor, rugs in strips, people at their places in depth. The rules live in
// rules.ts; this only looks at a Night and shows it.
import type { Actor } from '../../../engine/api/core';
import { ART, METRE, rugStrips } from './art';
import { look, type Stage } from './kit';
import { BARE, DOORS, GUESTS, RUGS, W, type Gear, type Guest, type Night, type Room, type Rug, type RugId } from './rules';

export interface Save { done: number; bells: number[]; best: number[]; coins: number; gear: Gear; kit: RugId[]; late: number[]; ended: boolean; long: number; longBest: number; seen: string[]; at: number }
const FRESH: Save = { done: 0, bells: [], best: [], coins: 0, gear: BARE, kit: ['runner', 'square', 'mat'], late: [], ended: false, long: 0, longBest: 0, seen: [], at: 0 };
export const load = (s: Stage): Save => { const v = s.ctx.save.get<Save>('house', FRESH); return { ...FRESH, ...v, gear: { ...BARE, ...v.gear }, bells: [...v.bells], best: [...v.best], late: [...v.late], seen: [...v.seen], kit: [...v.kit] }; };
export const store = (s: Stage, v: Save): void => s.ctx.save.set('house', v);

/** Room to screen. The floor is 864 by 648 and its upper edge lies at 288. */
export const TOP = 288;
export const X = (x: number): number => (x - W / 2) * METRE, Y = (y: number): number => TOP - y * METRE;
const DEG = 180 / Math.PI, clamp = (v: number): number => Math.max(0, Math.min(1, v)), FOOT = 54;
/** Depth: whoever stands lower on the screen is in front. */
const deep = (y: number): number => 2 + y * 3;

interface Body { g: Guest; a: Actor; shade: Actor; ring: Actor | null; stars: Actor[]; bar: [Actor, Actor] | null; zzz: Actor | null; pose: string; step: number; flip: number; hop: number }
interface Cloth { rug: Rug; strips: Actor[]; roll: Actor | null }

export class Hall {
  readonly s: Stage; readonly room: Room; readonly night: Night;
  butler: Actor; private halo: Actor; private shade: Actor; private bodies: Body[] = []; private cloths: Cloth[] = []; private step = 0; private flip = 1; private yank = 0;
  private spot: Record<string, Actor> = {}; private ways: Actor[] = []; private count: Actor; private tag: Actor; private shown = 0;
  /** No help on the floor (while something else speaks). */
  still = false;

  constructor(s: Stage, room: Room, night: Night, look0: number) {
    this.s = s; this.room = room; this.night = night;
    s.pic('back', 0, 0, -60); for (const q of [-1, 1]) { const a = s.pic('side', q * 540, 0, -45); if (q > 0) a.scaleX = -1; }
    s.pic('floor-' + look0, 0, TOP - 324, -50); s.pic('wall-' + look0, 0, TOP + 36, -48);
    for (const d of room.doors) { const [x, y] = DOORS[d], a = d === 'T' ? s.pic('door-T', X(x), TOP + 26, -47) : d === 'B' ? s.pic('door-B', X(x), Y(9) + 8, -47) : s.pic('door-L', X(d === 'L' ? 0 : 12) + (d === 'L' ? 6 : -6), Y(y) + 8, -47); if (d === 'R') a.scaleX = -1; }
    for (const [x, y] of room.posts) s.pic('post', X(x), Y(y) + 46, deep(y));
    this.shade = s.pic('shade', 0, 0, -9); this.halo = s.pic('halo', 0, 0, -8); this.butler = s.pic('butler-a', 0, 0, 20);
    this.tag = s.face('tag', 0, 0, 62, 48, 38); this.count = s.text('0', 0, 0, 34, { font: 'sign', color: '#ffffff', layer: 39 }); this.tag.visible = this.count.visible = false;
    for (let i = 0; i < 3; i++) { const a = s.pic('way', 0, 0, -11); a.visible = false; this.ways.push(a); }
  }
  /** A rug has been pulled: it bunches up at the butler's hand and is gone. */
  pulled(rug: Rug, way: 1 | -1, n: number): void {
    const c = this.cloths.find((q) => q.rug === rug); if (!c) return; this.cloths.splice(this.cloths.indexOf(c), 1); c.roll?.kill();
    this.yank = 0.4; const L = rug.long, end = -way * (L / 2 + 0.35), ux = Math.cos(rug.a), uy = Math.sin(rug.a), from = c.strips.map((a) => a.state['u'] as number);
    void this.s.run(0.3 + (n > 3 ? 0.06 : 0), (k) => c.strips.forEach((a, i) => { if (!a.alive) return; const u = from[i] + (end - from[i]) * k * 0.94, q = Math.sin(Math.min(1, k * 1.4) * Math.PI) * (i % 2 ? 9 : -9); a.x = X(rug.x + ux * u) - uy * q; a.y = Y(rug.y + uy * u) - ux * q; a.scaleX = (a.state['w'] as number) * (1 - 0.72 * k); a.alpha = k > 0.75 ? (1 - k) * 4 : 1; }), (t) => t * t * (2 - t)).then(() => c.strips.forEach((a) => a.kill()));
  }
  private cloth(rug: Rug): Cloth {
    const n = Math.ceil((rug.long - 0.02) / 0.5), strips: Actor[] = [], ang = -rug.a * DEG;
    for (let i = 0; i < Math.min(n, rugStrips(rug.kind.id)); i++) { const a = this.s.pic(`rug-${rug.kind.id}-${i}`, 0, 0, -30 + rug.slot * 3, { angle: ang }); a.visible = false; strips.push(a); }
    const c = { rug, strips, roll: this.s.pic('roll-' + rug.kind.id, 0, 0, -29 + rug.slot * 3, { angle: ang }) }; this.cloths.push(c); return c;
  }
  private rugs(): void {
    for (const r of this.night.rugs) {
      if (!r) continue; const c = this.cloths.find((q) => q.rug === r) ?? this.cloth(r), far = r.long * r.k, ux = Math.cos(r.a), uy = Math.sin(r.a);
      c.strips.forEach((a, i) => { const from = i * 0.5, w = Math.min(0.5, far - from); a.visible = w > 0.01; if (!a.visible) return; const u = -r.long / 2 + from + w / 2; a.state['u'] = u; a.state['w'] = a.scaleX = w / 0.5; a.x = X(r.x + ux * u); a.y = Y(r.y + uy * u); });
      if (c.roll) { const u = -r.long / 2 + far; c.roll.x = X(r.x + ux * u); c.roll.y = Y(r.y + uy * u); const full = r.kind.long; c.roll.scaleX = 0.35 + 0.85 * clamp((full - far) / full); if (r.k >= 1 && r.long > full - 0.05) { c.roll.kill(); c.roll = null; } }
    }
  }
  private body(g: Guest): Body { const a = this.s.pic(`${this.name(g)}-a`, 0, 0, 5), shade = this.s.pic('shade', 0, 0, -9, { scale: GUESTS[g.kind].r / 0.36 }); const b: Body = { g, a, shade, ring: null, stars: [], bar: null, zzz: null, pose: '', step: g.wob, flip: 1, hop: 0 }; this.bodies.push(b); return b; }
  name(g: Guest): string { return g.kind === 'plain' ? 'plain-' + g.look : g.kind; }
  private pose(b: Body, p: string): void { if (b.pose === p) return; b.pose = p; b.a.setImage(look(this.s.ctx, ART[p] ? p : p.replace(/-(b|k|h)$/, '-a'))); }
  at(g: Guest): [number, number] { return [X(g.x), Y(g.y)]; }

  draw(dt: number, help = true): void {
    const n = this.night; this.rugs();
    // Guests
    for (const g of n.guests) { const b = this.bodies.find((q) => q.g === g) ?? this.body(g); this.guest(b, dt); }
    for (const b of [...this.bodies]) if (!n.guests.includes(b.g)) { for (const a of [b.a, b.shade, b.ring, b.zzz, ...b.stars, ...(b.bar ?? [])]) a?.kill(); this.bodies.splice(this.bodies.indexOf(b), 1); }
    // The butler
    this.yank = Math.max(0, this.yank - dt); this.step += dt * (n.walking ? 7.5 : 0); const dance = n.doing === 'dance' && n.partner && !n.end, c = Math.cos(n.face), up = Math.sin(n.face) < -0.8 && n.walking;
    if (Math.abs(c) > 0.2) this.flip = c > 0 ? 1 : -1;
    const p = this.yank > 0 ? 'pull' : n.doing === 'lay' ? 'lay' : dance ? 's' : up ? 'k' : n.walking && Math.floor(this.step) % 2 ? 'b' : 'a', name = 'butler-' + (dance ? 'k' : p); this.butler.setImage(look(this.s.ctx, name));
    let bx = X(n.x), by = Y(n.y); const spin = dance ? Math.cos((0.95 - n.busy) * 13) : this.flip; if (dance) by += 5;
    this.butler.x = bx; this.butler.y = by + FOOT + (n.walking ? Math.abs(Math.sin(this.step * Math.PI)) * 4 : 0); this.butler.scaleX = dance ? spin : this.flip * (this.yank > 0 ? 1 : 1); this.butler.layer = deep(n.y) + 0.5; this.butler.angle = this.yank > 0 ? this.flip * 7 * Math.sin(this.yank * 7.8) : 0;
    this.shade.x = this.halo.x = bx; this.shade.y = this.halo.y = by; bx = 0;
    if (dance && n.partner) { const b = this.bodies.find((q) => q.g === n.partner); if (b) { this.pose(b, this.name(n.partner) + '-a'); b.a.x = X(n.x) + spin * 46; b.a.y = Y(n.y) + FOOT; b.a.scaleX = -spin; b.a.layer = this.butler.layer + (Math.sin((0.95 - n.busy) * 13) > 0 ? 0.4 : -0.4); b.a.visible = true; } }
    this.helps(help && !this.still && !n.end && n.doing !== 'dance');
  }
  private helps(on: boolean): void {
    const n = this.night, e = on ? n.edge() : null, plan = on && !e && n.guests.some((g) => g.mood !== 'home') && n.rugs.some((r) => !r) ? n.plan() : null;
    for (const a of Object.values(this.spot)) a.visible = false;
    if (plan) { const id = plan.kind.id, a = (this.spot[id] ??= this.s.face('spot', 0, 0, RUGS[id].long * METRE, RUGS[id].wide * METRE, -12)); a.visible = true; a.x = X(plan.x); a.y = Y(plan.y); a.angle = -plan.a * DEG; a.scaleX = plan.long / plan.kind.long; a.alpha = 0.55; }
    const r = e ? n.riders(e.rug).length : 0;
    this.ways.forEach((a, i) => { a.visible = !!e; if (!e) return; const q = e.rug, u = q.long / 2 + 0.55 + i * 0.75, x = q.x + Math.cos(q.a) * e.way * u, y = q.y + Math.sin(q.a) * e.way * u; if (x < 0.2 || y < 0.2 || x > 11.8 || y > 8.8) { a.visible = false; return; } a.x = X(x); a.y = Y(y); a.angle = -q.a * DEG + (e.way < 0 ? 180 : 0); a.alpha = (r ? 0.95 : 0.4) - i * 0.22; });
    this.tag.visible = this.count.visible = r > 0; if (r > 0) { this.count.setText(String(r)); this.tag.x = this.count.x = X(n.x); this.tag.y = Y(n.y) + 146; this.count.y = this.tag.y + 1; if (r !== this.shown) this.count.scaleX = this.count.scaleY = 1.5; const k = this.count.scaleX + (1 - this.count.scaleX) * 0.16; this.count.scaleX = this.count.scaleY = k; } this.shown = r;
  }
  private guest(b: Body, dt: number): void {
    const { g } = b, id = this.name(g), n = this.night, k = GUESTS[g.kind], x = X(g.x), y = Y(g.y); let hop = 0, angle = 0;
    const walking = g.mood === 'walk' || g.mood === 'reach' || g.mood === 'wait' || (g.mood === 'home' && g.t > 1.5), c = Math.cos(g.face), up = Math.sin(g.face) < -0.82 && g.mood !== 'reach';
    if (g.mood === 'slide') { b.flip = Math.abs(g.dx) > 0.15 ? Math.sign(g.dx) : b.flip; this.pose(b, id + '-s'); hop = 10 * Math.sin(Math.min(1, g.t * 4) * Math.PI); angle = -b.flip * Math.max(-26, Math.min(26, g.dy * 30)); }
    else if (g.mood === 'down') { this.pose(b, id + '-d'); hop = 12 * Math.abs(Math.sin(Math.min(1, g.t * 4) * Math.PI)); }
    else if (g.mood === 'home' && g.t < 1.5) { this.pose(b, g.t < 0.5 ? id + '-d' : id + '-h'); hop = g.t < 0.5 ? 12 * Math.sin(Math.min(1, g.t * 4) * Math.PI) : 9 * Math.max(0, Math.sin(Math.min(1, (g.t - 0.75) * 5) * Math.PI)); }
    else { if (Math.abs(c) > 0.15) b.flip = c > 0 ? 1 : -1; b.step += dt * k.speed * 3.4; const p = up ? 'k' : Math.floor(b.step) % 2 ? 'b' : 'a'; this.pose(b, `${id}-${p}`); if (walking) { hop = g.kind === 'chair' ? 0 : Math.abs(Math.sin(b.step * Math.PI)) * 4; angle = g.kind === 'chair' ? 0 : Math.sin(b.step * 1.57) * 3; } if (up && !ART[`${id}-k`]) b.flip = c > 0 ? 1 : -1; }
    b.a.x = x; b.a.y = y + FOOT + hop; b.a.scaleX = b.flip; b.a.angle = angle; b.a.layer = deep(g.y); b.a.visible = !(n.doing === 'dance' && n.partner === g && !!n.end); b.shade.x = x; b.shade.y = y;
    // Held: a red ring that closes round the butler's guest
    if (g.held > 0.02 && !n.end) { b.ring ??= this.s.pic('grip', 0, 0, -7); b.ring.x = X(n.x); b.ring.y = Y(n.y); const q = 2.2 - 1.2 * clamp(g.held / 0.65); b.ring.scaleX = b.ring.scaleY = q; b.ring.alpha = clamp(g.held * 4); } else if (b.ring) { b.ring.kill(); b.ring = null; }
    const dizzy = g.mood === 'down'; if (dizzy && !b.stars.length) for (let i = 0; i < 3; i++) b.stars.push(this.s.pic('star', 0, 0, 30)); if (!dizzy && b.stars.length) { b.stars.forEach((a) => a.kill()); b.stars = []; }
    b.stars.forEach((a, i) => { const t = g.t * 3.4 + i * 2.09; a.x = x + Math.cos(t) * 30; a.y = y + 84 + Math.sin(t) * 9; a.layer = deep(g.y) + (Math.sin(t) > 0 ? -0.2 : 0.2); });
    if (g.mood === 'home' && g.t > 0.9 && !b.zzz) b.zzz = this.s.pic('zzz', x, y + 120, 30); if (b.zzz) { b.zzz.x = x + b.flip * 26; b.zzz.y = y + 118 + Math.sin(g.t * 3) * 3; }
    // How much is still missing, for those who need more than one fall
    const show = g.mood !== 'home' && g.full > 2 && (g.need < g.full || g.full > 9);
    if (show && !b.bar) { const w = g.full > 9 ? 92 : 60; b.bar = [this.s.keep(this.s.ctx.world.spawn({ x: 0, y: 0, layer: 32, shape: { kind: 'rect', width: w, height: 13, color: '#1b1420', radius: 6 } })), this.s.keep(this.s.ctx.world.spawn({ x: 0, y: 0, layer: 33, shape: { kind: 'rect', width: w - 5, height: 8, color: '#f8dc96', radius: 4 } }))]; }
    if (!show && b.bar) { b.bar.forEach((a) => a.kill()); b.bar = null; }
    if (b.bar) { const w = b.bar[0].width, q = clamp(g.need / g.full), h = g.full > 9 ? 142 : g.mood === 'down' ? 102 : 126; b.bar[0].x = x; b.bar[0].y = b.bar[1].y = y + h; b.bar[1].scaleX = Math.max(0.02, q); b.bar[1].x = x - ((w - 5) * (1 - q)) / 2; }
  }
}

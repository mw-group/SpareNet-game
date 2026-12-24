// How the evening is put together from single pictures: sky, shores, water, somebody on stilts and what is in the way.
// The screen has x to the right and y up; metres become units with `z`, and the water lies at `SEA`.
import type { Actor } from '../../../engine/api/core';
import { BEASTSIZE, POSES, type Pose } from './art';
import { look, type Stage } from './kit';
import { BEASTS, JOINT, type BeastId, type Foe } from './rules';

export const SEA = -150;
const RAD = Math.PI / 180;

/** Four skies that melt into each other, a sun that sinks, two shores and reeds that pass by. */
export class Evening {
  private skies: Actor[]; private shores: [Actor, number, number][] = []; readonly sun: Actor;
  constructor(s: Stage, moon = false) {
    this.skies = [0, 1, 2, 3].map((i) => s.pic('sky-' + i, 0, 0, -30 + i * 0.1)); this.sun = s.pic(moon ? 'moon' : 'sun', 330, 200, -28);
    for (const [n, y, k] of [[0, SEA + 104, 5], [1, SEA + 88, 14], [2, SEA + 74, 30]] as [number, number, number][]) for (const q of [0, 1]) this.shores.push([s.pic('shore-' + n, q * 1400, y, -26 + n), k, q]);
  }
  /** `t` from 0, afternoon, to 3, night; `low` 1 is a sun high up, 0 one at the water. */
  put(t: number, low: number, cam: number): void {
    this.skies.forEach((a, i) => { const v = i === 0 ? 1 : Math.max(0, Math.min(1, t - i + 1)); a.alpha = v; a.visible = v > 0.01 && t < i + 2; }); this.sun.y = SEA - 34 + 390 * low; this.sun.x = 330 + 130 * (1 - low);
    for (const [a, k, q] of this.shores) { let x = (q * 1400 - cam * k) % 2800; if (x < -1400) x += 2800; if (x > 1400) x -= 2800; a.x = x; }
  }
}

export interface Stand { x: number; h: number; z: number; pose: Pose; face: number; phase: number; stride: number; kick?: number; aim?: number; lift?: number; sink?: number; lean?: number; pack?: number; alpha?: number }
/** Somebody on two stilts, with their picture on the water below. */
export class Walker {
  private body: Actor; private shade: Actor; private legs: Actor[] = []; private wet: Actor[] = []; private spare: Actor[] = []; private pose: Pose = 'a'; private readonly s: Stage; private readonly who: BeastId | null;
  /** Where the head is, in units. */
  top = 0; strap = 0;
  constructor(s: Stage, layer = 8, most = 7, who: BeastId | null = null) {
    this.s = s; this.who = who; if (!who) for (const p of POSES) look(s.ctx, 'girl-' + p); for (let i = 0; i < most * 2; i++) { this.legs.push(s.pic('joint-' + ((i >> 1) % 2), 0, 0, layer + (i % 2 ? 0.4 : -0.1))); this.wet.push(s.pic('joint-' + ((i >> 1) % 2), 0, 0, 11, { alpha: 0.2 })); }
    if (!who) for (let i = 0; i < 5; i++) this.spare.push(s.pic('spare', 0, 0, layer + 0.1)); this.body = s.pic(who ? who + '-sit' : 'girl-a', 0, 0, layer + 0.2); this.shade = s.pic(who ? who + '-sit' : 'girl-a', 0, 0, 11, { alpha: 0.2 });
  }
  put(o: Stand): void {
    const k = o.z / 100, foot = SEA - (o.sink ?? 0.25) * o.z + (o.lift ?? 0) * o.z, L = o.h * JOINT, a = o.alpha ?? 1, seen = a > 0.02; if (!this.who && o.pose !== this.pose) { this.pose = o.pose; const id = look(this.s.ctx, 'girl-' + o.pose); this.body.setImage(id); this.shade.setImage(id); }
    const swing = o.h ? Math.min(20, (Math.atan(0.42 / Math.max(0.7, L)) / RAD) * o.stride) : 0, w = Math.sin(o.phase) * swing, lean = (o.lean ?? 0) * -o.face, bob = Math.abs(Math.cos(o.phase)) * 0.05 * o.stride, hip = foot + (L * Math.cos(w * RAD) + bob) * o.z; this.strap = hip; const X = o.x + Math.sin(-lean * RAD) * L * o.z;
    const flip = (act: Actor, x: number, y: number, deg: number, sx: number, sy: number, al: number, on: boolean): void => { act.visible = on && seen; if (!act.visible) return; act.x = x; act.y = y; act.angle = deg; act.scaleX = sx; act.scaleY = sy; act.alpha = al * a; };
    this.legs.forEach((leg, i) => {
      const side = i % 2, n = i >> 1, on = n < o.h; let t = side ? w : -w; if (o.kick !== undefined && side) { const q = o.kick; t = q < 0.25 ? -26 * (q / 0.25) : q < 0.45 ? -26 + ((o.aim ?? 40) + 26) * ((q - 0.25) / 0.2) : (o.aim ?? 40) * (1 - (q - 0.45) / 0.55); t *= o.face; } t += lean;
      const d = (o.h - 1 - n + 0.5) * JOINT * o.z, hx = X + (side ? 0.13 : -0.13) * o.z * o.face, x = hx + Math.sin(t * RAD) * d, y = hip - Math.cos(t * RAD) * d; flip(leg, x, y, t, k, k, side ? 1 : 0.92, on); flip(this.wet[i], x, 2 * SEA - y, -t, k, -k, 0.2, on && y > SEA);
    });
    const up = this.who ? 0.32 : 0.9, by = hip + up * o.z; this.top = by + 1.0 * o.z; flip(this.body, X, by, lean * 0.6, k * o.face * (this.who ? -1 : 1), k, 1, true); flip(this.shade, X, 2 * SEA - by, -lean * 0.6, k * o.face * (this.who ? -1 : 1), -k, 0.2, true);
    this.spare.forEach((b, i) => flip(b, X - (0.42 - i * 0.1) * o.z * o.face, by + 0.42 * o.z, (12 - i * 5) * o.face + lean * 0.6, k, k, 1, i < (o.pack ?? 0)));
  }
}

const TOP: Record<BeastId, number> = { frog: 40, heron: 112, turtle: 40, gnat: 0, croc: 40 };
/** An animal on the water: it keeps some of its size when the view draws back. */
export class Creature {
  private body: Actor; private shade: Actor; private mark: Actor; private lane: Actor; private bang: Actor; private bar: Actor; private life: Actor; private name = ''; private readonly s: Stage; readonly foe: Foe; private high = 3;
  x = 0; y = 0; k = 1;
  constructor(s: Stage, f: Foe) {
    this.s = s; this.foe = f; const first = f.id + '-a'; this.body = s.pic(first, 0, 0, 9); this.shade = s.pic(first, 0, 0, 11, { alpha: 0.2 }); this.mark = s.pic('mark', 0, SEA - 6, 11.5); this.lane = s.pic('lane', 0, SEA - 6, 11.5); this.bang = s.pic('bang', 0, 0, 14);
    this.bar = s.keep(s.ctx.world.spawn({ x: 0, y: 0, layer: 13, shape: { kind: 'rect', width: 74, height: 13, color: '#0f2038', radius: 5 } })); this.life = s.keep(s.ctx.world.spawn({ x: 0, y: 0, layer: 13.1, shape: { kind: 'rect', width: 68, height: 7, color: '#fbd07a', radius: 3 } })); for (const a of [this.bang, this.bar, this.life, this.mark, this.lane]) a.visible = false;
  }
  /** `px` where the player stands and `ph` how tall, both in metres. */
  put(X: (m: number) => number, z: number, px: number, ph: number, now: number, dt: number): void {
    const f = this.foe, b = BEASTS[f.id], x0 = X(f.x), near = Math.abs(x0) < 900; for (const a of [this.body, this.shade]) a.visible = near; if (!near) { for (const a of [this.mark, this.lane, this.bang, this.bar, this.life]) a.visible = false; return; }
    const k = (this.k = (z / 100) * Math.sqrt(107 / z)), t = f.t, sit = f.mood === 'sit', tell = f.mood === 'tell', go = f.mood === 'go'; const flap = f.id === 'gnat' && Math.floor(now * 14) % 2 ? 'b' : 'a', name = `${f.id}-${sit ? 'sit' : tell ? 'tell' : go ? 'go' : flap}`; if (name !== this.name) { this.name = name; const id = look(this.s.ctx, name); this.body.setImage(id); this.shade.setImage(id); }
    let x = x0, y = SEA + TOP[f.id] * k + Math.sin(now * 2 + f.home) * 2, sx = 1, sy = 1, deg = 0; const side = f.dir > 0 ? -1 : 1, q = go ? Math.min(1, t / b.go) : 0;
    if (f.id === 'gnat') { const want = sit ? 0.12 : go ? ph * 0.5 + 0.4 : f.mood === 'rest' ? 1.3 : 3.1 + Math.sin(now * 3) * 0.12; this.high += (want - this.high) * Math.min(1, dt * (go ? 9 : sit ? 6 : 3)); y = SEA + this.high * z; if (f.mood === 'idle' || f.mood === 'wait') x += Math.sin(now * 2.3) * 9; }
    if (tell) { const u = Math.min(1, t / b.tell); sx = 1 + 0.12 * u; sy = 1 - 0.1 * u; if (f.id === 'croc') x -= f.dir * 14 * u; } if (f.id === 'frog' && go) y += Math.sin(q * Math.PI) * 1.15 * z; if (f.id === 'croc' && go) x += f.dir * 1.3 * z * Math.sin(q * Math.PI * 0.5); if (f.id === 'croc' && f.mood === 'rest') x += f.dir * 1.3 * z * Math.max(0, 1 - t / 0.5); if (f.id === 'heron' && sit) y = SEA + 74 * k; if (f.id === 'heron' && go) x += f.dir * 24 * q;
    if (f.pain > 0) { const u = f.pain / 0.25; sx += 0.14 * u; sy -= 0.14 * u; deg = -side * 9 * u; } let al = 1; if (sit) { al = t > 6 ? Math.max(0, 1 - (t - 6)) : 1; deg = Math.sin(t * 5) * Math.max(0, 6 - t * 3); if (f.id === 'croc' && t > 2) y -= (t - 2) * 26; }
    this.x = x; this.y = y; const a = this.body, r = this.shade; a.x = x; a.y = y; a.scaleX = k * sx * side; a.scaleY = k * sy; a.angle = deg; a.alpha = al; r.x = x; r.y = 2 * SEA - y; r.scaleX = k * sx * side; r.scaleY = -k * sy; r.angle = -deg; r.alpha = 0.2 * al;
    const half = (BEASTSIZE[f.id][1] / 2) * k; this.bang.visible = tell; if (tell) { this.bang.x = x + side * -10; this.bang.y = y + half + 34; const u = 1 + 0.25 * Math.sin(Math.min(1, t * 7) * Math.PI); this.bang.scaleX = this.bang.scaleY = u; }
    const warn = tell || go, spot = f.id === 'frog' || f.id === 'gnat'; this.mark.visible = warn && spot; if (this.mark.visible) { this.mark.x = X(tell && !f.aimed ? px : f.to); this.mark.scaleX = (b.reach * 2 * z) / 156; this.mark.alpha = f.aimed || go ? 1 : 0.5; }
    this.lane.visible = warn && !spot && !(f.id === 'turtle' && go && q > 0.8); if (this.lane.visible) { const L = f.id === 'turtle' ? 6 * (1 - (go ? q : 0)) : b.reach; this.lane.x = X(f.x + (f.dir * L) / 2); this.lane.scaleX = (L * z * f.dir) / 250; this.lane.alpha = f.aimed || go ? 1 : 0.55; }
    const hurt = f.hp < f.most && !sit; this.bar.visible = this.life.visible = hurt; if (hurt) { const u = f.hp / f.most, w = f.id === 'croc' ? 1.7 : 1; this.bar.x = x; this.bar.y = this.life.y = y + half + 12; this.bar.scaleX = w; this.life.scaleX = Math.max(0.03, u) * w; this.life.x = x - (34 - 34 * u) * w; }
  }
}

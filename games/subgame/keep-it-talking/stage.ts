// A house with its things, the people, him and it, and the tube with the two lines: what a night looks like, not what it does.

import type { Actor } from '../../../engine/api/core';
import { pic, ready } from './art';
import { left, PLANS, px, right, spotOf, stepAt } from './house';
import { AMBER, clamp, CREAM, INK, NAVY, NIGHT, type Stage, Z } from './kit';
import { THINGS, type Night, type Person, type Watch } from './rules';

const TOP = 130;
export const TX = -580, TY = -262, TH = 520;
export const yOf = (v: number): number => TY + (TH * clamp(v, 0, TOP)) / TOP;
interface Seen { a: Actor; ring: Actor; halo: Actor; wave: Actor; num?: Actor; x: number; y: number; ph: number }
interface Kid { a: Actor; bar: Actor; back: Actor; sel: Actor; ph: number }

export class House {
  things: Record<number, Seen> = {}; kids: Kid[] = []; gent: Actor; fur: Actor; day: Actor; night: Actor; z: number; mid: number; h: number;
  private gx = 0; private gy = 0; private wipe = 0; private turned = 0; private furZ: number; private hail = false; private snow: Actor[] = [];
  constructor(readonly s: Stage, readonly n: Night, list: number[], readonly wears: number[], people: number, numbers = true) {
    const { ctx } = s, h = (this.h = n.house), p = PLANS[h], z = (this.z = p.size); this.mid = (left(h) + right(h)) / 2;
    pic(ctx, 'sky', 0, 0, Z.back); this.day = pic(ctx, 'sky-d', 0, 0, Z.back + 1); this.day.alpha = 0; s.box(0, p.base[0] - 316, 2600, 604, '#26365f', Z.back + 2); pic(ctx, 'house' + h, 0, 0, Z.far);
    this.furZ = h === 1 ? 1.35 : 0.76; this.fur = pic(ctx, 'furry', this.mid, p.attic + 62 * this.furZ, Z.far + 2, this.furZ);
    this.night = s.box(this.mid, (p.base[0] + p.attic) / 2, right(h) - left(h), p.attic - p.base[0], NAVY, Z.water + 6); this.night.alpha = 0;
    for (const i of list) {
      const [x, y] = spotOf(n, i), halo = pic(ctx, 'halo', x, y + 42 * z, Z.thing - 2, z), wave = pic(ctx, 'wave', x, y + 44 * z, Z.thing - 1, 0.95 * z), a = pic(ctx, 't-' + THINGS[i].id, x, y + 46 * z, Z.thing, z), ring = pic(ctx, 'ring24', x, y + 44 * z, Z.thing + 1, 0.92 * z);
      halo.visible = wave.visible = ring.visible = false; const t: Seen = { a: a, ring: ring, halo: halo, wave: wave, x: x, y: y, ph: i * 1.7 };
      if (numbers) { s.panel(x, y - 7, 46, 27, Z.thing + 2, { ...NIGHT, radius: 9, border: { color: INK, width: 2.5 } }); t.num = s.text(x, y - 7, String(THINGS[i].loud), 24, CREAM, Z.thing + 3, { room: 60, dark: true }); }
      this.things[i] = t;
    }
    for (let k = 0; k < people; k++) { const sel = pic(ctx, 'chosen', 0, 0, Z.water, z), a = pic(ctx, `k${k}-${wears[k]}s`, 0, 0, Z.water + 1 + k * 0.1, z), back = s.box(0, 0, 62, 15, INK, Z.water + 4, 6), bar = s.box(0, 0, 54, 8, AMBER, Z.water + 5, 3); sel.visible = back.visible = bar.visible = false; this.kids.push({ a: a, bar: bar, back: back, sel: sel, ph: 0 }); }
    [this.gx, this.gy] = stepAt(h, 0); this.gent = pic(ctx, 'gent-walk', this.gx, this.gy + 48, Z.far + 3, 0.56); this.gent.scaleX = -1;
    for (let i = 0; i < 40; i++) { const f = pic(ctx, 'flake', ((i * 211) % 1280) - 640, ((i * 97) % 720) - 360, Z.back + 4, 0.7 + (i % 3) * 0.3); f.visible = false; this.snow.push(f); }
  }
  /** He tips his hat and goes. */
  greet(): void { this.hail = true; }
  roll(): void { this.turned = 2.2; }
  show(w: Watch, dt: number, now: number, near: number[], chosen: number): void {
    for (const i of w.list) this.thing(w, i, now, near.includes(i));
    w.people.forEach((p, k) => this.person(w, p, k, dt, now, chosen === k));
    this.listeners(w.steps, w.tension[1], dt, now); this.night.alpha += ((w.dark > 0 ? 0.5 : 0) - this.night.alpha) * Math.min(1, dt * 4);
    const pale = w.over === 'morning' ? 1 : Math.max(0.6 * clamp((w.t - w.night.secs * 0.8) / (w.night.secs * 0.2), 0, 1), w.flashed ? 0.55 : 0); this.day.alpha += (pale - this.day.alpha) * Math.min(1, dt * 1.5);
    const snowing = w.snow > 0; this.snow.forEach((f, i) => { f.visible = snowing && (Math.abs(f.x - this.mid) > (right(this.h) - left(this.h)) / 2 + 6 || f.y > PLANS[this.h].roof - 20); if (!snowing) return; f.y -= dt * (50 + (i % 5) * 14); f.x += Math.sin(now + i) * 0.4; if (f.y < -160) f.y = 366; });
  }
  private thing(w: Watch, i: number, now: number, near: boolean): void {
    const t = this.things[i], g = THINGS[i], z = this.z, on = w.left[i] > 0, soon = w.wait[i] > 0, v = w.voice(i), spin = !!g.end && w.left[i] <= g.end[0], beat = Math.sin(now * (g.id === 'chair' ? 3.6 : spin ? 22 : 11) + t.ph), soft = g.id === 'gram' || g.id === 'fish' || g.id === 'fan' || g.id === 'box';
    t.a.angle = on ? beat * (g.id === 'chair' ? 9 : soft ? 1.6 : 3.2) : 0; t.a.scaleY = on && !g.hold ? 1 + beat * 0.03 : 1; t.a.x = t.x + (on && g.id === 'train' ? Math.sin(now * 1.3) * 7 : 0); t.a.y = t.y + 46 * z + (on && g.id !== 'chair' ? Math.abs(beat) * 2 : 0);
    t.wave.visible = on; if (on) { const k = (now * 1.1 + t.ph) % 1; t.wave.scaleX = t.wave.scaleY = 0.85 + k * 0.3 * (0.6 + v / 40); t.wave.alpha = (1 - k) * Math.min(1, 0.35 + v / 34); }
    t.ring.visible = (on && !g.hold) || soon;
    if (t.ring.visible) { const k = soon ? 1 - w.wait[i] / g.delay : w.left[i] / w.whole[i]; t.ring.setImage(ready(this.s.ctx, (soon ? 'wait' : w.left[i] <= 3 ? 'rung' : 'ring') + Math.max(1, Math.ceil(clamp(k, 0, 1) * 24)))); }
    t.halo.visible = near; if (t.num) { t.num.setText(String(Math.round(v * (w.snow > 0 ? 0.75 : 1)))); t.num.alpha = on ? 1 : 0.62; } t.a.alpha = g.plug && w.dark > 0 ? 0.5 : 1;
  }
  private person(w: Watch, p: Person, k: number, dt: number, now: number, chosen: boolean): void {
    const q = this.kids[k], z = this.z, y = this.feet(p), x = px(this.h, p.x), at = p.busy; q.ph += p.walking ? dt * w.speed * 3 : 0;
    const pose = at >= 0 ? (THINGS[at].hold && Math.floor(now * 5) % 2 ? 's' : 'w') : p.walking ? (Math.floor(q.ph) % 2 ? 'a' : 'b') : 's', tx = at >= 0 ? this.things[at].x : x, side = tx > x + 4 ? 1 : tx < x - 4 ? -1 : p.face, to = at >= 0 ? tx - side * 34 * z : x;
    q.a.setImage(ready(this.s.ctx, `k${k}-${this.wears[k]}${pose}`)); q.a.x += (to - q.a.x) * (at >= 0 || Math.abs(to - q.a.x) < 60 ? Math.min(1, dt * 14) : 1); q.a.y = y + 58 * z; q.a.scaleX = side; q.sel.x = q.a.x; q.sel.y = y; q.sel.visible = this.kids.length > 1 && chosen;
    const busy = at >= 0 && !THINGS[at].hold; q.back.visible = q.bar.visible = busy; if (busy) { const f = clamp(p.work / w.work(at), 0.02, 1); q.back.x = q.a.x; q.back.y = q.bar.y = y + 132 * z; q.bar.scaleX = f; q.bar.x = q.a.x - 27 * (1 - f); }
  }
  feet(p: Person): number { const b = PLANS[this.h].base; return p.to < 0 ? b[p.f] : b[p.f] + (b[p.f + Math.sign(p.to - p.f)] - b[p.f]) * p.climb; }
  private listeners(steps: number, restless: number, dt: number, now: number): void {
    const { ctx } = this.s, [x, y] = stepAt(this.h, steps), g = this.gent, d = x - this.gx, far = Math.hypot(d, y - this.gy), going = far > 1;
    if (going) { const v = Math.min(1, (dt * 110) / far); this.gx += d * v; this.gy += (y - this.gy) * v; g.scaleX = d > 0 ? 1 : -1; this.wipe = 0.9; } else { if (this.wipe > 0) this.wipe -= dt; g.scaleX = this.hail ? 1 : -1; }
    g.setImage(ready(ctx, this.hail ? 'gent-hello' : !going && this.wipe > 0 && Math.floor(now * 5) % 2 ? 'gent-wipe' : 'gent-walk')); g.x = this.gx; g.y = this.gy + 48 + (going ? Math.abs(Math.sin(now * 9)) * 4 : 0);
    if (this.turned > 0) this.turned -= dt; const f = this.fur; f.setImage(ready(ctx, this.turned > 0 ? 'furry-turn' : 'furry')); f.scaleX = this.turned > 1.1 ? -1 : 1; f.scaleY = 1 + Math.sin(now * 1.4) * 0.035 + restless * 0.14; f.y = PLANS[this.h].attic + 62 * this.furZ * f.scaleY;
  }
}

/** The tube on the left: how loud it is. Below the band stripes, above it dots, so that colour is not needed. */
export class Tube {
  private needle: Actor; private fill: Actor; private v = 0; private hat: Actor; private paw: Actor;
  constructor(s: Stage, w: Watch) {
    const a = yOf(w.low), b = yOf(w.high), top = TY + TH; s.box(TX, TY + TH / 2, 62, TH + 18, INK, Z.hud, 22); s.box(TX, (TY + a) / 2, 48, a - TY, '#5f86cf', Z.hud + 1, 12); s.box(TX, (a + b) / 2, 48, b - a, CREAM, Z.hud + 1); s.box(TX, (b + top) / 2, 48, top - b, '#e58a5c', Z.hud + 1, 12);
    for (let y = TY + 16; y < a - 5; y += 18) s.box(TX, y, 48, 4, '#3f62a8', Z.hud + 2); for (let y = b + 14, k = 0; y < top - 6; y += 16, k++) for (const x of k % 2 ? [-12, 12] : [0]) s.dot(TX + x, y, 4, '#b9543a', Z.hud + 2);
    this.fill = s.box(TX, TY, 18, 100, AMBER, Z.hud + 3, 6); for (const y of [a, b]) s.box(TX, y, 66, 6, INK, Z.hud + 4, 2); this.needle = pic(s.ctx, 'mark', TX - 38, 0, Z.hud + 6, 1); this.needle.angle = 90;
    this.hat = pic(s.ctx, 'hat', TX, TY + (a - TY) * 0.3, Z.hud + 5, 0.86); this.paw = pic(s.ctx, 'paw', TX, top - (top - b) * 0.3, Z.hud + 5, 0.86);
  }
  show(loud: number, down: number, up: number, dt: number): void { this.v += (loud - this.v) * Math.min(1, dt * 7); const y = yOf(this.v), h = Math.max(4, y - TY); this.needle.y = y; this.fill.scaleY = h / 100; this.fill.y = TY + h / 2; this.hat.scaleX = this.hat.scaleY = 1 + down * 0.3; this.paw.scaleX = this.paw.scaleY = 1 + up * 0.3; }
}

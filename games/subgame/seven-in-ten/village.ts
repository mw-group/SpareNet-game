// The upper half of the screen: the street at dusk with the omens in their places, night, rain and morning.
import type { Actor } from '../../../engine/api/core';
import { CREAM, forget, INK, NIGHT, picture, SPOT } from './art';
import type { Sheet, Stage } from './kit';
import { have, roofOn } from './state';

/** Layers. */
export const L = { back: 0, omen: 2, house: 3, front: 5, rain: 12, night: 14, low: 20, text: 24, head: 30, over: 40 } as const;
/** From squares of the scene to units of the screen. */
export const px = (x: number): number => x * 4 - 360, py = (y: number): number => 640 - y * 4;
export const BOTTOM = 40;

/** What a new sheet holds is made by `fn`. */
export function into(s: Stage, sheet: Sheet, fn: () => void): Sheet { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; }

/** How rain sounds on each roof: which recording, how high, how loud, and how often a single drop is heard. */
const ROOF_SOUND: [string, number, number, number][] = [['rain1', 0.92, 0.5, 0], ['rain2', 1.3, 0.55, 0.12], ['rain3', 0.75, 0.24, 0], ['rain1', 1.05, 0.45, 0.4], ['rain3', 1.1, 0.4, 0.3], ['rain2', 1.6, 0.35, 0.2], ['rain2', 1.05, 0.5, 0.25], ['rain1', 0.8, 0.5, 0.6], ['rain3', 0.9, 0.5, 0.5], ['rain3', 1.35, 0.42, 0.35], ['rain1', 0.7, 0.36, 0.9]];
export interface Weather { stop: () => void }
/** The sound of rain on roof `i`. */
export function rainOn(s: Stage, i: number): Weather {
  const [name, rate, volume, gap] = ROOF_SOUND[i], loop = s.ctx.audio.loop(name, { rate: rate, volume: 0 });
  let on = true, t = 0;
  void s.run(0.9, (k) => { if (on) loop.volume = volume * k; });
  const a = s.ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { if (!gap) return; t -= dt; if (t <= 0) { t = gap * (0.5 + s.ctx.random.next() * 1.4); s.ctx.audio.play('drip' + (1 + Math.floor(s.ctx.random.next() * 3)), { volume: 0.12 + s.ctx.random.next() * 0.14, rate: 0.8 + rate * 0.3 }); } } });
  return { stop: () => { if (!on) return; on = false; loop.stop(0.6); a.kill(); } };
}

export class Street {
  private omens: Actor[] = [];
  private marks: Actor[] = [];
  private dark: Actor;
  private drops: Actor[] = [];
  private cloth: Actor;
  constructor(readonly s: Stage, season: number, clothNo: number | null, curtain: boolean) {
    for (let i = 0; i < 5; i++) if (i !== season) forget(s.ctx, 'scene' + i);
    s.box(0, 0, 720, 1280, '#2a2146', L.back);
    s.pic('scene' + season, 0, 340, L.back + 1);
    s.pic('house' + roofOn(s.ctx), px(144), py(82), L.house);
    if (curtain) s.pic('cloth9', px(168), py(84), L.house + 1, 0.62);
    if (have(s.ctx).includes('gauge')) s.pic('gauge', px(114), py(128), L.front, 1.4);
    this.cloth = s.pic(clothNo === null ? 'line' : 'cloth' + clothNo, px(84), py(116), L.front);
    this.dark = s.box(0, 0, 720, 1280, NIGHT, L.night); this.dark.alpha = 0;
  }
  /** The omens of tonight: seen ones move a little, the others are an empty place. */
  show(omens: number[], seen: boolean[] | null, press?: (i: number) => void): void {
    for (const a of [...this.omens, ...this.marks]) a.kill();
    this.omens = []; this.marks = [];
    omens.forEach((o, i) => {
      const yes = !seen || seen[i], [u, v] = SPOT[o], x = px(u), y = py(v), layer = o === 0 || o === 1 || o === 3 || o === 6 || o === 11 ? L.omen : L.front + 1;
      const a = this.s.pic((yes ? 'om' : 'un') + o, x, y, layer), m = this.s.pic(yes ? 'mark' : 'markNo', x, y, L.front + 2);
      this.omens.push(a); this.marks.push(m);
      if (yes) { let t = i * 0.7; const far = o === 0 ? 3 : 1; this.s.sheet.add(this.s.ctx.world.spawn({ x: 0, y: 0, update: (q, dt) => { if (!a.alive) { q.kill(); return; } t += dt; a.y = y + Math.round(Math.sin(t * 1.8)) * 4; if (o === 0) a.x = x + Math.round(Math.sin(t * 0.9) * far) * 4; } })); }
      if (press) this.s.press([m], 120, 120, 'omen-' + o, () => press(i), {});
    });
  }
  /** The cloth is taken in, or hangs. */
  hang(no: number | null): void { const name = no === null ? 'line' : 'cloth' + no; picture(this.s.ctx, name); this.cloth.setImage(name); }
  night(to: number, span: number): Promise<void> { const from = this.dark.alpha; return this.s.run(span, (k) => { this.dark.alpha = from + (to - from) * k; }); }
  /** Thin lines of rain over the street, falling evenly. */
  rain(on: boolean): void {
    for (const d of this.drops) d.kill();
    this.drops = [];
    if (!on) return;
    const r = this.s.ctx.random;
    for (let i = 0; i < 44; i++) {
      const speed = 620 + r.next() * 260, d = this.s.box(r.next() * 720 - 360, BOTTOM + 20 + r.next() * 600, 4, 20 + Math.floor(r.next() * 3) * 8, i % 3 ? '#9cc8ec' : '#d6ecfa', L.rain);
      d.alpha = 0.55;
      this.s.ctx.world.spawn({ x: 0, y: 0, update: (q, dt) => { if (!d.alive) { q.kill(); return; } d.y -= speed * dt; if (d.y < BOTTOM + 16) { d.y = 628; d.x = r.next() * 720 - 360; } } });
      this.drops.push(d);
    }
  }
}

/** The bar on top: menu, which day, beans. Returns the number of beans to be changed. */
export function bar(s: Stage, title: string, beans: number, go: () => void, icon = 'menu'): { set: (n: number) => void } {
  s.button(-304, 588, 88, 76, '', L.head, 'menu', go, { icon: icon, back: true });
  s.plate('veil', -34, 588, 420, 60, L.head);
  s.print(-34, 588, title, 32, CREAM, L.head + 1, 400);
  s.plate('say', 268, 588, 148, 64, L.head);
  s.pic('bean', 222, 588, L.head + 1);
  const n = s.print(286, 588, String(beans), 34, INK, L.head + 1, 90);
  return { set: (v) => { n.setText(String(v)); } };
}

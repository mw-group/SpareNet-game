// The menus and the score display: plates, buttons and words on top of the shore.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import type { Bar } from '../../../engine/api/skin';
import { GILT, PAL, SHADE, icon, type Kit, type Letters } from './look';
import type { Run } from './run';
import { hear } from './sounds';

export const W = 540;
export const H = 960;
const LAYER = { hud: 40, value: 41, sign: 44, shade: 50, panel: 51, mark: 52, box: 53, label: 55 };
export type Align = 'left' | 'center' | 'right';

/** A text; with `align` its left or right edge is at `x`. Only centred ones may change their words later. */
function label(ctx: Ctx, x: number, y: number, text: string, size: number, more: Letters, layer: number, align: Align = 'center'): Actor {
  const a = ctx.world.spawn({ x, y, text: { text, size, align, font: 'text', color: PAL.paper, shadow: SHADE, ...more }, layer });
  if (align !== 'center') a.x += (align === 'left' ? 1 : -1) * a.width / 2;
  return a;
}

// ───────── menus ─────────

/** A column of buttons for finger, mouse and keys, with panels, pictures and texts around it. */
export class Menu {
  private all: Actor[] = [];
  private items: { parts: Actor[]; x: number; y: number; width: number; fn: () => void }[] = [];
  private mark: Actor;
  private at = 0;
  private wait = 0.25;
  private shut = false;
  constructor(private ctx: Ctx, private kit: Kit, private width = 340, shade?: Color) {
    if (shade) this.add(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 3, height: H * 1.4, color: shade }, layer: LAYER.shade }));
    this.mark = this.add(kit.sk.panel({ x: 0, y: 0, width: width + 12, height: 88, style: 'mark', layer: LAYER.mark }));
    this.mark.visible = false;
  }
  add(a: Actor): Actor { this.all.push(a); return a; }
  panel(y: number, width: number, height: number, style = 'panel', x = 0): Actor { return this.add(this.kit.sk.panel({ x, y, width, height, style, layer: LAYER.panel })); }
  icon(x: number, y: number, name: string, size: number, alpha = 1): Actor {
    const a = this.add(this.ctx.world.spawn({ x, y, ...icon(name, size), layer: LAYER.label }));
    a.alpha = alpha;
    return a;
  }
  text(x: number, y: number, text: string, size: number, more: Letters = {}, align: Align = 'center'): Actor { return this.add(label(this.ctx, x, y, text, size, more, LAYER.label, align)); }
  /** `x` and `width` are for two that share a line. */
  button(y: number, label: string, fn: () => void, main = false, delay = 0, x = 0, width = this.width): void {
    const box = this.kit.sk.panel({ x, y, width, height: 76, style: main ? 'main' : 'side', layer: LAYER.box });
    const small = width < this.width, words = this.text(x, y + 1, label, small ? 25 : 32, { ...GILT, outline: { color: main ? '#7a2216' : '#0c2740', width: 4 }, spacing: small ? 0 : 2 });
    this.all.push(box);
    const parts = [box, words];
    const go = (): void => {
      if (this.shut || this.wait > 0) return;
      this.wait = 0.3;
      hear(this.ctx, 'tap', { volume: 0.7 });
      // The glass gives a little under the finger before it answers.
      for (const a of parts) void a.tween({ scaleX: 0.95, scaleY: 0.95 }, 0.07, 'out');
      this.ctx.time.after(0.09, () => { for (const a of parts) if (a.alive) void a.tween({ scaleX: 1, scaleY: 1 }, 0.1, 'out'); fn(); });
    };
    box.onTap(go);
    this.items.push({ parts, x, y, width, fn: go });
    for (const a of parts) {
      const to = a.y;
      a.y = to - 34; a.alpha = 0;
      this.ctx.time.after(delay, () => { if (a.alive) void a.tween({ y: to, alpha: 1 }, 0.26, 'out'); });
    }
  }
  update(dt: number): void {
    this.wait -= dt;
    if (this.shut || !this.items.length) return;
    const input = this.ctx.input, d = (input.pressed('slide') ? 1 : 0) - (input.pressed('jump') ? 1 : 0);
    if (d) { this.at = this.mark.visible ? (this.at + d + this.items.length) % this.items.length : 0; const to = this.items[this.at]; this.mark.visible = true; this.mark.x = to.x; this.mark.y = to.y; this.mark.scaleX = (to.width + 12) / (this.width + 12); }
    if (input.pressed('ok')) this.items[this.at].fn();
  }
  close(): void { this.shut = true; for (const a of this.all) a.kill(); }
}

// ───────── score display ─────────

export class Hud {
  private parts: Actor[] = [];
  private score: Actor;
  private factor: Actor;
  private light: Actor;
  private lamp: Bar;
  private tide: Bar;
  private giftIcon: Record<'shell' | 'kite' | 'bubble', Actor>;
  private giftFrame: Actor;
  private gift: Bar;
  private sign: Actor;
  private signText: Actor | null = null;
  private signIcons: Record<string, Actor> = {};
  private signIcon: Actor | null = null;
  private signLeft = 0;
  private last = { score: -1, light: -1, lamp: -1, tide: -1, gift: -1 };
  private on = true;

  constructor(private ctx: Ctx, kit: Kit, onPause: () => void) {
    const top = H / 2 - 54, { sk } = kit;
    const plate = (x: number, w: number): Actor => { const a = sk.panel({ x, y: top, width: w, height: 80, style: 'plaque', layer: LAYER.hud }); this.parts.push(a); return a; };
    const words = (x: number, y: number, text: string, size: number, more: Letters): Actor => { const l = label(ctx, x, y, text, size, more, LAYER.value); this.parts.push(l); return l; };
    plate(-163, 194); plate(56, 232);
    this.score = words(-163, top + 11, '0', 38, { font: 'number', gradient: ['#ffffff', '#ffe2a0'] });
    this.factor = words(-163, top - 21, '×1', 19, { font: 'number', color: PAL.gold });
    const gauge = (y: number, name: string, a: Color): Bar => {
      this.parts.push(ctx.world.spawn({ x: -38, y, ...icon(name, 31), layer: LAYER.value }), sk.panel({ x: 48, y, width: 136, height: 24, style: 'frame', layer: LAYER.hud + 0.5 }));
      const b = sk.bar({ x: 48, y, width: 114, height: 11, value: 0, color: a, layer: LAYER.value });
      this.parts.push(b.actor);
      return b;
    };
    this.lamp = gauge(top + 16, 'ic-light', PAL.light);
    this.tide = gauge(top - 17, 'ic-tide', PAL.tide);
    this.light = words(143, top + 15, '0', 21, { font: 'number' });
    const px = W / 2 - 46, stop = plate(px, 72);
    for (const a of [stop, ...[-8, 8].map((d) => ctx.world.spawn({ x: px + d, y: top, shape: { kind: 'rect', width: 7, height: 27, color: '#ffe2a0', radius: 3 }, layer: LAYER.value }))]) { a.onTap(onPause); if (a !== stop) this.parts.push(a); }

    // What a gift still gives, at the lower edge.
    const low = -H / 2 + 62;
    this.giftFrame = sk.panel({ x: 16, y: low, width: 230, height: 24, style: 'frame', layer: LAYER.hud });
    this.gift = sk.bar({ x: 16, y: low, width: 206, height: 11, value: 0, color: PAL.gift, layer: LAYER.value });
    const sign = (name: string): Actor => ctx.world.spawn({ x: -122, y: low, ...icon(name, 46), layer: LAYER.value });
    this.giftIcon = { shell: sign('ic-shell'), kite: sign('ic-kite'), bubble: sign('ic-bubble') };
    this.giftIcon.bubble.x = 170;
    this.giftIcon.bubble.y = low + 2;

    this.sign = sk.panel({ x: 0, y: H / 2 - 146, width: 500, height: 60, style: 'banner', layer: LAYER.sign });
    for (const n of ['ic-light', 'ic-tide', 'ic-lamp', 'ic-shell', 'ic-bubble', 'ic-kite']) { const a = ctx.world.spawn({ x: 0, y: H / 2 - 145, ...icon(n, 40), layer: LAYER.sign + 1 }); a.visible = false; this.signIcons[n] = a; }
    this.toast('', '', 0);
    this.showGift(null, false);
  }

  show(on: boolean): void {
    this.on = on;
    for (const a of this.parts) a.visible = on;
    if (!on) { this.showGift(null, false); this.toast('', '', 0); }
    this.last.gift = -1;
  }

  private showGift(kind: 'shell' | 'kite' | null, bubble: boolean): void {
    this.giftFrame.visible = this.gift.actor.visible = !!kind;
    this.giftIcon.shell.visible = kind === 'shell';
    this.giftIcon.kite.visible = kind === 'kite';
    this.giftIcon.bubble.visible = bubble;
  }

  /** A strip of sailcloth with a picture and a sentence. */
  toast(name: string, text: string, seconds = 2.3): void {
    this.signLeft = seconds;
    if (this.signIcon) this.signIcon.visible = false;
    this.signIcon = this.signIcons[name] ?? null;
    const on = seconds > 0;
    this.sign.visible = on;
    this.signText?.kill();
    this.signText = null;
    if (!on) return;
    const words = (this.signText = label(this.ctx, this.signIcon ? 22 : 0, H / 2 - 145, text, 23, { color: '#ffeab8' }, LAYER.sign + 1)), parts = [this.sign, words];
    // A long sentence is set a little smaller, so that it stays on the cloth.
    const fit = Math.min(1, 408 / words.width);
    words.scaleX = words.scaleY = fit;
    if (this.signIcon) { this.signIcon.visible = true; this.signIcon.x = (-words.width * fit) / 2 - 6; parts.push(this.signIcon); }
    for (const a of parts) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.16); }
  }

  update(dt: number, run: Run): void {
    const l = this.last, score = Math.floor(run.tally.score);
    if (score !== l.score) { l.score = score; this.score.setText(String(score)); }
    if (run.tally.light !== l.light) { l.light = run.tally.light; this.light.setText(String(l.light)); }
    // Bars are drawn again only when they have moved by a pixel or so.
    const lamp = Math.round(run.lamp * 100), tide = Math.round(run.tide * 100);
    if (lamp !== l.lamp) { l.lamp = lamp; this.lamp.value = run.lamp; }
    if (tide !== l.tide) { l.tide = tide; this.tide.value = run.tide; }
    const shell = run.gifts.shell / run.giftTime.shell, kite = run.gifts.kite / run.giftTime.kite, bubble = run.gifts.bubble > 0;
    const g = Math.round(Math.max(shell, kite, 0) * 100) * 2 + (bubble ? 1 : 0);
    if (this.on && g !== l.gift) { l.gift = g; this.showGift(kite > 0 ? 'kite' : shell > 0 ? 'shell' : null, bubble); this.gift.value = Math.max(shell, kite, 0); }
    if (this.signLeft > 0) { this.signLeft -= dt; if (this.signLeft <= 0) this.toast('', '', 0); }
  }
  setFactor(n: number): void { this.factor.setText('×' + n); }
}

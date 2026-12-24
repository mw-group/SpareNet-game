// Sheets with things to press on them, for a finger, a mouse, keys and a gamepad alike. Only the topmost sheet listens.
// How a plate looks is not decided here: the theme names a picture for every kind and size.
import type { Actor, Ctx, TextDef } from '../../../engine/api/core';
import { skin, type Face } from '../../../engine/api/skin';

export interface Theme {
  font: string; ink: string;
  /** Name of a picture of this kind in this size. */
  plate(ctx: Ctx, kind: string, w: number, h: number): string;
  /** A picture file of this kind to be cut in nine parts, once there is one. */
  nine?(kind: string): Face | undefined;
  hear(ctx: Ctx, name: string): void;
}
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export interface Hot { x: number; y: number; w: number; h: number; parts: Actor[]; fn: () => void; off?: boolean; home: number[]; quiet?: boolean }

/** A width in which a text of several lines breaks into lines of about the same length, instead of leaving two letters alone. */
/** Breaks a text of two lines without spaces where a reader would: after a mark, or before a new word, near the middle. */
export function halve(t: string, size: number, room: number): string {
  const c = [...t], full = c.length * size; if (t.includes('\n') || full * 1.02 <= room || full > room * 1.9 || c.filter((k) => k > '\u2e80').length < c.length * 0.6) return t;
  const kana = c.some((k) => k >= '\u3041' && k <= '\u30ff'), most = Math.floor(room / size); let best = 0, least = 9;
  for (let i = 3; i < c.length - 2; i++) { if (i > most || c.length - i > most || '、。，！？…」）'.includes(c[i])) continue; const a = c[i - 1], b = c[i], soft = a >= '\u3041' && a <= '\u309f'; const cost = Math.abs(i - c.length / 2) / c.length + ('、。，！？ 　'.includes(a) ? 0 : kana ? (soft && !(b >= '\u3041' && b <= '\u309f') ? 0.15 : 0.7) : 0.25); if (cost < least) { least = cost; best = i; } }
  return best ? c.slice(0, best).join('') + '\n' + c.slice(best).join('').trimStart() : t;
}
export const even = (t: string, size: number, room: number): number => { const n = [...t].reduce((a, c) => a + (c > '\u2e80' ? 1 : c === ' ' ? 0.27 : 0.56), 0) * size, lines = Math.ceil((n * 1.02) / room), wide = [...t].some((c) => c > '\u2e80'); return lines < 2 || t.includes('\n') ? room : Math.min(room, (n / lines) * (wide ? 1 : 1.1) + size * (wide ? 1.3 : 1.6)); };

export class Sheet {
  parts: Actor[] = []; hots: Hot[] = [];
  /** What Escape or B does here. */
  back?: () => void;
  /** Where the frame of the keys begins. */
  first = 0;
  open = true;
  /** Confirming with nothing chosen yet presses the first button at once: for title pages. */
  eager = false;
  /** The game moves its own frame here; the desk shows none by itself. */
  own = false;
  constructor(readonly desk: Desk, readonly layer: number) {}
  put(a: Actor): Actor { this.parts.push(a); return a; }
  pic(image: string, x: number, y: number, w: number, h = w, up = 1): Actor { return this.put(this.desk.ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer: this.layer + up })); }
  text(x: number, y: number, text: string, size: number, o: Letters & { up?: number; at?: 'left' | 'right' } = {}): Actor {
    const { up, at, ...rest } = o; if (rest.font === 'number') y -= Math.round(size * 0.15); /* its letters stand high */ if (rest.width) { text = halve(text, size, rest.width); rest.width = even(text, size, rest.width); } const a = this.put(this.desk.ctx.world.spawn({ x, y, text: { text, size, font: this.desk.theme.font, color: this.desk.theme.ink, align: at ?? 'center', ...rest }, layer: this.layer + (up ?? 4) }));
    // The engine measures a text once, when it is made; after a change the width is reckoned from its letters.
    const rough = (t: string): number => size * Math.max(...t.split('\n').map((l) => [...l].reduce((n, c) => n + (c > '\u2e80' ? 1 : c === ' ' ? 0.27 : /[.,:'/il]/.test(c) ? 0.34 : 0.59), 0)));
    let w = a.width || rough(text); const own = rough(text) ? w / rough(text) : 1, place = (): void => { a.x = at === 'left' ? x + w / 2 : at === 'right' ? x - w / 2 : x; };
    place();
    const set = a.setText.bind(a);
    a.setText = (t: string): void => { set(t); w = rough(t) * own; place(); };
    return a;
  }
  plate(kind: string, x: number, y: number, w: number, h: number, up = 0): Actor { const cut = this.desk.theme.nine?.(kind); if (cut) return this.put(skin(this.desk.ctx).panel({ x, y, width: w, height: h, style: cut, layer: this.layer + up })); return this.pic(this.desk.theme.plate(this.desk.ctx, kind, w, h), x, y, w + 20, h + 20, up); }
  /** Makes a place that can be pressed; `parts` move with it. */
  hot(x: number, y: number, w: number, h: number, parts: Actor[], fn: () => void, quiet = false): Hot {
    const o: Hot = { x, y, w, h, parts, fn, home: parts.map((p) => p.y), quiet };
    this.hots.push(o);
    return o;
  }
  button(x: number, y: number, w: number, h: number, kind: string, label: string, fn: () => void, o: Letters & { size?: number; icon?: string } = {}): Hot {
    const { size = Math.round(h * 0.4), icon, ...rest } = o, parts = [this.plate(kind, x, y, w, h, 2)];
    if (label) { const t = this.text(x, y + 2, label, size, rest), room = w - 24 - (icon ? h * 0.72 : 0); if (t.width > room) t.scaleX = t.scaleY = room / t.width; parts.push(t); if (icon) { t.x += h * 0.32; parts.push(this.pic(icon, x - w / 2 + h * 0.5, y + 1, h * 0.6, h * 0.6, 4)); } }
    else if (icon) parts.push(this.pic(icon, x, y + 1, h * 0.66, h * 0.66, 4));
    return this.hot(x, y, w, h, parts, fn);
  }
  /** Shuts off a button and shows it faintly, or opens it again. */
  able(h: Hot, on: boolean): void { h.off = !on; for (const p of h.parts) p.alpha = on ? 1 : 0.42; }
  show(h: Hot, on: boolean): void { h.off = !on; for (const p of h.parts) p.visible = on; }
  clear(): void { for (const p of this.parts) p.kill(); this.parts = []; this.hots = []; this.desk.lost(this); }
  close(): void { if (!this.open) return; this.open = false; this.clear(); this.desk.stack = this.desk.stack.filter((s) => s !== this); this.desk.moved(); }
}

export class Desk {
  stack: Sheet[] = [];
  /** Whether the player last used keys or a gamepad: then new sheets open with the frame on their first button. */
  static keyed = false;
  /** The hot place the keys stand on; -1 while a finger or the mouse is used. */
  spot = -1;
  private held: Hot | null = null;
  private ring: Actor | null = null;
  private ringFor: Hot | null = null;
  private lean = 0; private leanX = 0; private leanY = 0;
  /** The press that opened a sheet must not press it at once. */
  private fresh = 0;
  constructor(readonly ctx: Ctx, readonly theme: Theme, private names = { move: 'move', ok: 'hold', back: 'back', shut: 'pause' }) {}
  get top(): Sheet | undefined { return this.stack[this.stack.length - 1]; }
  sheet(layer = 100 + this.stack.length * 20): Sheet { const s = new Sheet(this, layer); this.stack.push(s); this.moved(); return s; }
  /** A sheet that darkens what lies under it. */
  over(color = '#2b2420', alpha = 0.55): Sheet {
    const s = this.sheet(200 + this.stack.length * 20), { width, height } = this.ctx.screen, a = s.put(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: width + 1200, height: height + 1200, color }, layer: s.layer - 1 }));
    a.alpha = 0; void a.tween({ alpha }, 0.18, 'out');
    return s;
  }
  moved(): void { this.up(); this.spot = -1; this.fresh = 0.12; this.draw(); }
  lost(s: Sheet): void { if (this.held && s.hots.length === 0) this.held = null; this.ringFor = null; this.draw(); }
  private up(): void { const h = this.held; this.held = null; if (h) h.parts.forEach((p, i) => { if (p.alive) p.y = h.home[i]; }); }
  private draw(): void {
    const h = this.spot >= 0 ? this.top?.hots[this.spot] : undefined;
    if (h === this.ringFor && this.ring?.alive) { if (h) { this.ring.x = h.x; this.ring.y = h.y; } return; }
    this.ring?.kill(); this.ring = null; this.ringFor = h ?? null;
    if (h && this.top) { const w = Math.round(h.w + 16), hh = Math.round(h.h + 16); this.ring = this.ctx.world.spawn({ x: h.x, y: h.y, image: this.theme.plate(this.ctx, 'focus', w, hh), size: { width: w + 20, height: hh + 20 }, layer: this.top.layer + 6 }); }
  }
  /** Moves the frame of the keys to a place. */
  stand(h: Hot): void { const i = this.top?.hots.indexOf(h) ?? -1; if (i >= 0) { this.spot = i; this.draw(); } }
  /** A step of the keys or the stick in this frame, with repeats while held; null when there is none. */
  step(dt: number): { x: number; y: number } | null {
    const v = this.ctx.input.stick(this.names.move), x = Math.abs(v.x) > 0.55 && Math.abs(v.x) >= Math.abs(v.y) ? Math.sign(v.x) : 0, y = !x && Math.abs(v.y) > 0.55 ? Math.sign(v.y) : 0;
    if (!x && !y) { this.lean = 0; this.leanX = this.leanY = 0; return null; }
    if (x !== this.leanX || y !== this.leanY) { this.leanX = x; this.leanY = y; this.lean = 0.34; return { x, y }; }
    if ((this.lean -= dt) <= 0) { this.lean = 0.11; return { x, y }; }
    return null;
  }
  walk(d: { x: number; y: number }): void {
    const hots = this.top!.hots, now = hots[this.spot];
    if (!now || now.off) { const f = hots.findIndex((h, i) => !h.off && i >= (this.top!.first ?? 0)); this.spot = f >= 0 ? f : hots.findIndex((h) => !h.off); this.draw(); return; }
    let best = -1, far = 1e9;
    hots.forEach((h, i) => { if (i === this.spot || h.off) return; const dx = h.x - now.x, dy = h.y - now.y, on = dx * d.x + dy * d.y, side = Math.abs(dx * d.y) + Math.abs(dy * d.x); if (on < 6) return; const c = on + side * 2.2; if (c < far) { far = c; best = i; } });
    if (best >= 0) { this.spot = best; this.theme.hear(this.ctx, 'move'); this.draw(); }
  }
  /** Runs the topmost sheet. Returns true when it took the pointer or a key, so that the game below leaves them alone. */
  update(dt: number, walking = true): boolean {
    const s = this.top, { input } = this.ctx, p = input.pointer;
    if (this.fresh > 0) { this.fresh -= dt; if (this.fresh <= 0 && Desk.keyed && s && !s.own && this.spot < 0 && s.hots[s.first] && !s.hots[s.first].off) { this.spot = s.first; this.draw(); } return true; }
    if (!s) return false;
    if (this.held) {
      const h = this.held, on = Math.abs(p.x - h.x) <= h.w / 2 + 14 && Math.abs(p.y - h.y) <= h.h / 2 + 14;
      if (p.down) h.parts.forEach((a, i) => { a.y = h.home[i] - (on && !h.quiet ? 3 : 0); });
      else { this.up(); if (on && !h.off) { if (!h.quiet) this.theme.hear(this.ctx, 'tap'); h.fn(); } }
      return true;
    }
    if (p.pressed) {
      Desk.keyed = false;
      if (this.spot >= 0) { this.spot = -1; this.draw(); }
      for (let i = s.hots.length - 1; i >= 0; i--) { const h = s.hots[i]; if (!h.off && Math.abs(p.x - h.x) <= h.w / 2 && Math.abs(p.y - h.y) <= h.h / 2) { h.home = h.parts.map((a) => a.y); this.held = h; return true; } }
      return false;
    }
    if ((input.pressed(this.names.back) || input.pressed(this.names.shut)) && s.back) { this.theme.hear(this.ctx, 'tap'); s.back(); return true; }
    if (!walking) return false;
    const d = this.step(dt);
    if (d || (input.pressed(this.names.ok) || input.pressed('done'))) Desk.keyed = true;
    if (d) { if (this.spot < 0) { this.spot = s.first; if (s.hots[this.spot]?.off) this.walk(d); else this.draw(); } else this.walk(d); return true; }
    if ((input.pressed(this.names.ok) || input.pressed('done'))) { const h = s.hots[this.spot]; if (h && !h.off) { if (!h.quiet) this.theme.hear(this.ctx, 'tap'); h.fn(); return true; } if (this.spot < 0 && s.hots.length) { this.spot = s.first; this.draw(); if (s.eager && !s.hots[s.first]?.off) s.hots[s.first].fn(); return true; } }
    return false;
  }
}

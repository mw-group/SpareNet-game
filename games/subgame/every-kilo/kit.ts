// The frame every scene stands in: pictures by name, texts, buttons that work by finger, mouse, keys and pad,
// sheets that open over the play, small animations.

import type { Actor, Color, Ctx, SceneDef, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { paint } from '../../../engine/api/paint';
import { skin } from '../../../engine/api/skin';
import { ART, IMAGES, plate, STYLE, type Art } from './art';
import { Pic } from './brush';
import { hear } from './sounds';
import { WORDS } from './words';

const painted = new Set<string>();
/** The same picture with its edges carried on: what lies beyond is the mirror of what lies inside. */
function spread(p: { width: number; height: number; data: Uint8ClampedArray }, side: number, up: number, down: number): typeof p {
  const W = p.width + side * 2, H = p.height + up + down, from = new Uint32Array(p.data.buffer, p.data.byteOffset, p.width * p.height), to = new Uint32Array(W * H);
  const back = (v: number, n: number): number => { const q = ((v % (2 * n)) + 2 * n) % (2 * n); return q < n ? q : 2 * n - 1 - q; };
  const cols = Int32Array.from({ length: W }, (_, x) => back(x - side, p.width));
  for (let y = 0; y < H; y++) { const row = back(y - up, p.height) * p.width; for (let x = 0; x < W; x++) to[y * W + x] = from[row + cols[x]]; }
  return { width: W, height: H, data: new Uint8ClampedArray(to.buffer) };
}

/** The picture's name in the engine: the file of that name if there is one, else painted now, once. */
export function look(ctx: Ctx, name: string, made?: () => Art): string {
  if (IMAGES[name]) return name;
  const id = 'art.' + name;
  if (!painted.has(id)) {
    const a = made ? made() : ART[name];
    if (!a) throw new Error(`no picture named ${name}`);
    const [side, up, down] = a.grow ?? [0, 0, 0], k = Math.min(a.k ?? 2, 2040 / (a.w + side * 2), 2040 / (a.h + up + down)); // The engine takes at most 2048 dots each way
    const s = new Pic(a.w, a.h, k);
    a.draw(s);
    const done = s.done();
    paint(ctx).write(id, a.grow ? spread(done, Math.round(side * k), Math.round(up * k), Math.round(down * k)) : done, { width: a.w + side * 2, height: a.h + up + down });
    painted.add(id);
  }
  return id;
}

export type Lang = 0 | 1 | 2;
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 1 : ctx.platform.lang.startsWith('zh') ? 2 : 0);

/** How wide a text will be, about, in units of its size. */
const wideOf = (t: string): number => wide(t);
export const wide = (t: string): number => {
  let most = 0;
  for (const row of t.split('\n')) { let n = 0; for (const c of row) n += c.charCodeAt(0) > 0x2e00 ? 1 : /[ilI.,'!:;| ]/.test(c) ? 0.3 : /[A-Zmw]/.test(c) ? 0.68 : 0.49; most = Math.max(most, n); }
  return most;
};

/** Breaks a text into rows that fit a width; Japanese and Chinese between any two signs, but no row begins with a comma. */
export const fold = (t: string, size: number, room: number): string => {
  const words = /[\u3040-\u9fff]/.test(t) ? [...t] : t.split(/(?<= )/), rows: string[] = [''];
  for (const w of words) {
    const last = rows.length - 1;
    if (rows[last] && wide(rows[last] + w.trimEnd()) * size > room && !/^[。、，．！？!?,.」）：…]/.test(w)) rows.push(w); else rows[last] += w;
  }
  return rows.map((r) => r.trimEnd()).join('\n');
};

export type Ease = (t: number) => number;
export const out: Ease = (t) => 1 - (1 - t) ** 3;
export const inOut: Ease = (t) => t * t * (3 - 2 * t);
export const back: Ease = (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2;
export const even: Ease = (t) => t;

export interface HotDef {
  x: number; y: number; w: number; h: number; id?: string;
  go: () => void;
  /** Called when the button becomes the chosen one, by keys or by the mouse over it. */
  over?: () => void;
  /** Held longer than a moment: called with true, and with false on letting go; then `go` is not called. */
  hold?: (on: boolean) => void;
  off?: boolean;
  /** Moves the look while pressed. */
  press?: (on: boolean) => void;
  /** No frame round it when chosen by keys: it shows that itself. */
  bare?: boolean;
}
export interface Hot extends HotDef { dead?: boolean }
export interface ButtonDef { x: number; y: number; w: number; h: number; label?: string; icon?: string; kind?: string; size?: number; id?: string; layer?: number; go: () => void; off?: boolean; quiet?: boolean; hold?: (on: boolean) => void; over?: () => void }
export interface Btn extends Hot { set(label: string): void; enable(on: boolean): void; remove(): void; show(on: boolean): void }
export type TextOpts = Partial<Omit<TextDef, 'text' | 'size'>> & { layer?: number; fit?: number };

export interface Scope {
  hots: Hot[]; made: Actor[]; at: Hot | null; base: number;
  back?: () => void;
  /** The pointer where no button is. */
  free?: (kind: 'down' | 'move' | 'up', x: number, y: number) => void;
  /** Keys before the buttons get them; true when used. */
  keys?: (dx: number, dy: number, ok: boolean) => boolean;
}

export class Stage {
  readonly lang: Lang;
  readonly fx: Fx;
  scope: Scope;
  private scopes: Scope[] = [];
  private jobs: { t: number; long: number; fn: (k: number) => void; done: () => void; ease: Ease; scope: Scope }[] = [];
  private loops: { fn: (dt: number) => void; scope: Scope }[] = [];
  private armed: Hot | null = null; private held = 0; private holding = false; private wasDown = false; private freeDown = false;
  private stickAt = 0; private stickWas = '0,0'; byKeys = false; private lastX = 0; private lastY = 0;
  private ring: Actor[] = [];
  now = 0;

  constructor(readonly ctx: Ctx) {
    this.lang = langOf(ctx);
    this.fx = fx(ctx, { limit: 320, layer: 70 });
    this.scope = this.scopes[0] = { hots: [], made: [], at: null, base: 0 };
  }

  say(key: string, ...v: (string | number)[]): string {
    const w = WORDS[key];
    if (!w) throw new Error(`no words for ${key}`);
    return w[this.lang].replace(/\{(\d)\}/g, (_, i) => String(v[+i]));
  }
  keep(a: Actor): Actor { this.scope.made.push(a); return a; }
  pic(name: string, x: number, y: number, layer = 0, o: { w?: number; h?: number; alpha?: number; angle?: number; scale?: number; tags?: string[] } = {}): Actor {
    const id = look(this.ctx, name), art = ART[name];
    const [side, up, down] = art.grow ?? [0, 0, 0], kx = (o.w ?? art.w) / art.w, ky = o.h ? o.h / art.h : kx;
    const a = this.ctx.world.spawn({ x, y: y + ((up - down) / 2) * ky, image: id, size: { width: (art.w + side * 2) * kx, height: (art.h + up + down) * ky }, layer: layer + this.scope.base, tags: o.tags });
    if (o.alpha !== undefined) a.alpha = o.alpha;
    if (o.angle) a.angle = o.angle;
    if (o.scale !== undefined) a.scaleX = a.scaleY = o.scale;
    return this.keep(a);
  }
  /** A picture made for one size: a button's face, a sheet of paper. */
  face(kind: string, x: number, y: number, w: number, h: number, layer: number, tags?: string[]): Actor {
    const file = 'plate-' + kind;
    if (IMAGES[file]) return this.keep(skin(this.ctx).panel({ x, y, width: w, height: h, style: { image: file, inset: 30, scale: 0.6 }, layer: layer + this.scope.base, tags }));
    const a = plate(kind, w, h), id = look(this.ctx, `${file}-${w}x${h}`, () => a);
    return this.keep(this.ctx.world.spawn({ x, y, image: id, size: { width: a.w, height: a.h }, layer: layer + this.scope.base, tags }));
  }
  text(t: string, x: number, y: number, size: number, o: TextOpts = {}): Actor {
    const { layer = 40, fit, ...d } = o; if (d.color === undefined) delete d.color;
    const wide = (q: string): number => wideOf(q) * (d.font === 'sign' && this.lang === 0 ? STYLE.broad : 1);
    // On a phone 24 units are 13 points: nothing is written smaller, long texts are folded instead.
    if (fit && wide(t) * size > fit) { size = Math.max(STYLE.least, fit / wide(t)); if (wide(t) * size > fit * 1.02) t = fold(t.replace(/\n/g, ''), size, fit); }
    size = Math.max(size, STYLE.least);
    // Bangers leans: a space on both sides, or the last letter is cut.
    if (d.font === 'sign' && this.lang === 0) t = t.split('\n').map((r) => ` ${r} `).join('\n');
    // The Chinese sign font is hard to read when small.
    if (d.font === 'sign' && this.lang === 2 && size < 51.5) d.font = 'body';
    // The engine puts a text's middle at x: with align left or right, x is that edge here.
    if (!d.width && (d.align === 'left' || d.align === 'right')) { d.width = Math.ceil(wide(t) * size * 1.3 + size); x += d.align === 'left' ? d.width / 2 : -d.width / 2; }
    return this.keep(this.ctx.world.spawn({ x, y, layer: layer + this.scope.base, text: { text: t, size, font: 'body', color: STYLE.ink, ...d } }));
  }
  sign(t: string, x: number, y: number, size: number, o: TextOpts = {}): Actor { return this.text(t, x, y, size, { font: STYLE.digits && /\d/.test(t) && this.lang !== 2 ? 'body' : 'sign', ...o }); }

  hot(d: HotDef): Hot { const h = d as Hot; this.scope.hots.push(h); return h; }
  /** How far the real edge of the screen lies beyond the design's, left and right, without the notch. */
  get side(): number { const { full, safe } = this.ctx.screen; return full.width > full.height ? Math.max(0, Math.min(220, full.width / 2 - 640 - Math.max(safe.left, safe.right))) : 0; }
  button(d: ButtonDef): Btn {
    // The small round ones at the edge of a page stand at the real edge
    if (d.kind === 'round' && !this.scope.base && Math.abs(d.x) > 560) d = { ...d, x: d.x + Math.sign(d.x) * this.side };
    const kind = d.kind ?? 'main', layer = d.layer ?? 42, look0 = STYLE.buttons[kind] ?? STYLE.buttons['main'];
    const face = this.face(kind, d.x, d.y, d.w, d.h, layer, ['button', d.id ?? 'button']);
    const wide = (q: string): number => wideOf(q) * ((look0.font ?? 'sign') === 'sign' && this.lang === 0 ? STYLE.broad : 1);
    const parts: Actor[] = [face];
    const size = Math.min(d.size ?? d.h * 0.42, 60), room = d.w - 34 - (d.icon && d.label ? size * 1.9 : 0), lift = look0.lift ?? 0;
    let label: Actor | null = null;
    if (d.label !== undefined) {
      const s = Math.min(size, room / Math.max(0.1, wide(d.label))), dx = d.icon ? size * 0.95 : 0;
      label = this.text(d.label, d.x + dx, d.y + lift, s, { font: look0.font ?? 'sign', color: look0.ink, layer: layer + 1, outline: look0.outline ? { color: look0.outline, width: 3 } : undefined });
      parts.push(label);
      if (d.icon) parts.push(this.pic(d.icon, d.x + dx - wide(d.label) * s / 2 - size * 1.05, d.y + lift, layer + 1, { w: size * 1.8 }));
    } else if (d.icon) parts.push(this.pic(d.icon, d.x, d.y + lift, layer + 1, { w: d.size ?? Math.min(d.w, d.h) * 0.62 }));
    const at = parts.map((a) => [a.x, a.y, a.scaleX, a.scaleY]);
    const b = this.hot({
      x: d.x, y: d.y, w: d.w, h: d.h, id: d.id, off: d.off, hold: d.hold, over: d.over,
      go: () => { if (!d.quiet) hear(this.ctx, 'tap'); d.go(); },
      press: (on) => parts.forEach((a, i) => { if (!a.alive) return; const k = on ? 0.95 : 1; a.x = d.x + (at[i][0] - d.x) * k; a.y = d.y + (at[i][1] - d.y) * k; a.scaleX = at[i][2] * k; a.scaleY = at[i][3] * k; }),
    }) as Btn;
    const pale = (): void => { for (const a of parts) a.alpha = b.off ? 0.45 : 1; };
    b.set = (t) => { label?.setText(` ${t} `); };
    b.enable = (on) => { b.off = !on; pale(); };
    b.show = (on) => { b.dead = !on; for (const a of parts) a.visible = on; };
    b.remove = () => { b.dead = true; for (const a of parts) a.kill(); };
    pale();
    return b;
  }

  /** Runs `fn` with 0 to 1 over the time; ends early with its sheet. */
  run(seconds: number, fn: (k: number) => void, ease: Ease = inOut): Promise<void> {
    fn(0);
    return new Promise((done) => this.jobs.push({ t: 0, long: Math.max(0.001, seconds), fn, done, ease, scope: this.scope }));
  }
  wait(seconds: number): Promise<void> { return this.run(seconds, () => undefined); }
  each(fn: (dt: number) => void): void { this.loops.push({ fn, scope: this.scope }); }

  /** Opens a layer over everything; what is made until `close` belongs to it. */
  open(o: { w?: number; h?: number; x?: number; y?: number; kind?: string; back?: () => void; dim?: number } = {}): { close: () => void } {
    const scope: Scope = { hots: [], made: [], at: null, base: this.scope.base + 60, back: o.back };
    this.scopes.push(scope); this.scope = scope; this.armed = null; this.hideRing();
    const { width, height } = this.ctx.screen;
    const dark = this.keep(this.ctx.world.spawn({ x: 0, y: 0, layer: scope.base, shape: { kind: 'rect', width: width * 3, height: height * 3, color: STYLE.dim } }));
    dark.alpha = 0;
    void this.run(0.2, (k) => { dark.alpha = k * (o.dim ?? 1); });
    if (o.w) {
      const p = this.face(o.kind ?? 'sheet', o.x ?? 0, o.y ?? 0, o.w, o.h!, 1);
      void this.run(0.22, (k) => { p.scaleX = p.scaleY = 0.92 + 0.08 * k; p.alpha = Math.min(1, k * 2); }, back);
    }
    return { close: () => {
      const i = this.scopes.indexOf(scope);
      if (i < 0) return;
      for (const s of this.scopes.splice(i)) {
        for (const a of s.made) if (a.alive) a.kill();
        const mine = this.jobs.filter((j) => j.scope === s);
        this.jobs = this.jobs.filter((j) => j.scope !== s); this.loops = this.loops.filter((l) => l.scope !== s);
        for (const j of mine) j.done();
      }
      this.scope = this.scopes[this.scopes.length - 1]; this.armed = null; this.hideRing();
    } };
  }
  get layers(): number { return this.scopes.length; }

  focus(id: string): void { const h = this.scope.hots.find((a) => a.id === id && !a.dead); if (h) { this.scope.at = h; h.over?.(); } }
  private hideRing(): void { for (const a of this.ring) a.kill(); this.ring = []; }
  private showRing(): void {
    this.hideRing();
    const h = this.scope.at;
    if (!h || !this.byKeys || h.dead || h.bare) return;
    const g = 7, t = 5, w = h.w + 2 * g, k = h.h + 2 * g;
    for (const [x, y, a, b] of [[0, k / 2, w + t, t], [0, -k / 2, w + t, t], [-w / 2, 0, t, k], [w / 2, 0, t, k]])
      this.ring.push(this.ctx.world.spawn({ x: h.x + x, y: h.y + y, layer: this.scope.base + 58, shape: { kind: 'rect', width: a, height: b, color: STYLE.ring as Color, radius: 2 } }));
  }
  private step(dx: number, dy: number): void {
    const s = this.scope, list = s.hots.filter((h) => !h.dead && !h.off);
    if (!list.length) return;
    if (!s.at || s.at.dead) { s.at = list[0]; s.at.over?.(); return; }
    let best: Hot | null = null, score = 1e9;
    for (const h of list) {
      if (h === s.at) continue;
      const ex = h.x - s.at.x, ey = h.y - s.at.y, along = ex * dx + ey * dy, across = Math.abs(ex * dy) + Math.abs(ey * dx);
      if (along <= 4 || across > along * 4) continue;
      const v = along + across * 2.2;
      if (v < score) { score = v; best = h; }
    }
    if (best) { s.at = best; best.over?.(); }
  }

  update(dt: number): void {
    this.now += dt;
    const { input } = this.ctx, p = input.pointer, s = this.scope;
    for (const j of [...this.jobs]) {
      if (!this.jobs.includes(j)) continue;
      j.t += dt;
      const k = Math.min(1, j.t / j.long);
      j.fn(j.ease(k));
      if (k >= 1) { this.jobs = this.jobs.filter((x) => x !== j); j.done(); }
    }
    for (const l of [...this.loops]) if (this.loops.includes(l)) l.fn(dt);
    if (this.scope !== s) { this.wasDown = p.down; return; }

    // Pointer
    const moved = Math.abs(p.x - this.lastX) + Math.abs(p.y - this.lastY) > 1;
    this.lastX = p.x; this.lastY = p.y;
    const under = (): Hot | null => { for (let i = s.hots.length - 1; i >= 0; i--) { const h = s.hots[i]; if (!h.dead && Math.abs(p.x - h.x) <= h.w / 2 && Math.abs(p.y - h.y) <= h.h / 2) return h; } return null; };
    if (p.pressed) {
      this.byKeys = false; this.hideRing();
      const h = under();
      if (h) { if (!h.off) { this.armed = h; this.held = 0; this.holding = false; h.press?.(true); } else hear(this.ctx, 'nope'); }
      else { this.freeDown = true; s.free?.('down', p.x, p.y); }
    } else if (moved && !p.down && input.device !== 'touch') {
      const h = under();
      if (h && h !== s.at && !h.off) { s.at = h; h.over?.(); }
      s.free?.('move', p.x, p.y);
    } else if (moved && this.freeDown) s.free?.('move', p.x, p.y);
    if (this.scope !== s) { this.wasDown = p.down; return; }
    const a = this.armed;
    if (a && p.down) { this.held += dt; if (a.hold && !this.holding && this.held > 0.28) { this.holding = true; a.hold(true); } }
    if ((this.wasDown || p.pressed) && !p.down) {
      if (a) {
        this.armed = null; a.press?.(false);
        const on = Math.abs(p.x - a.x) <= a.w / 2 + 12 && Math.abs(p.y - a.y) <= a.h / 2 + 12;
        if (this.holding) { this.holding = false; a.hold!(false); }
        else if (on && !a.dead && !a.off) a.go();
      } else if (this.freeDown) s.free?.('up', p.x, p.y);
      this.freeDown = false;
    }
    this.wasDown = p.down;
    if (this.scope !== s) return;

    // Keys and pad
    const st = input.stick('nav'), dx = st.x > 0.5 ? 1 : st.x < -0.5 ? -1 : 0, dy = dx ? 0 : st.y > 0.5 ? 1 : st.y < -0.5 ? -1 : 0, way = `${dx},${dy}`;
    let hit = false;
    if (way !== this.stickWas) { hit = !!(dx || dy); this.stickAt = this.now + 0.36; } else if ((dx || dy) && this.now > this.stickAt) { hit = true; this.stickAt = this.now + 0.13; }
    this.stickWas = way;
    const ok = input.pressed('ok');
    if (hit || ok) {
      this.byKeys = true;
      if (!s.keys?.(hit ? dx : 0, hit ? dy : 0, ok)) {
        if (hit) { this.step(dx, dy); this.showRing(); }
        else if (s.at && !s.at.dead && !s.at.off) { this.hideRing(); s.at.go(); }
        else { this.step(0, -1); this.showRing(); }
      } else this.hideRing();
    }
    if (this.scope === s && input.pressed('back') && s.back) s.back();
  }
}

/** The keys every scene has. The order is the order on a gamepad: A, X, B, Y. */
export const NAV = {
  nav: { kind: 'stick' as const, label: 'Move', keys: 'both' as const },
  ok: { kind: 'button' as const, label: 'OK', keys: ['Space', 'Enter'] },
  alt: { kind: 'button' as const, label: 'X', keys: ['KeyX', 'KeyR'] },
  back: { kind: 'button' as const, label: 'Back', keys: ['Escape', 'Backspace'] },
  more: { kind: 'button' as const, label: 'Y', keys: ['KeyC', 'Tab'] },
};

export function scene(build: (s: Stage, data: unknown) => void): SceneDef {
  let s: Stage | null = null;
  return { controls: 'none', enter(ctx, data) { s = new Stage(ctx); build(s, data); }, update(_, dt) { s?.update(dt); } };
}

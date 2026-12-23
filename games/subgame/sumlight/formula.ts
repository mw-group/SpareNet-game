// Sets formulas properly: fractions, roots, powers, sums, integrals. A formula is laid out as boxes round a middle line
// (the height of a minus sign) and then shown with letters and thin plates.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { read, type Node } from './maths';

/** A laid out piece: width, how far it reaches above and below the middle line, and how to place it. */
interface Box { w: number; up: number; down: number; at(x: number, y: number): void }
interface Ink { text(s: string, x: number, y: number, size: number, tall?: number): void; line(x1: number, y1: number, x2: number, y2: number, thick: number): void; gap(x: number, y: number, w: number, h: number): void }

const widths = new Map<string, number>();
let ruler: { ctx: Ctx; font: string; lang: string } | null = null;
/** How wide a text is at size 1. Measured once with the real font. */
function wide(s: string): number {
  const { ctx, font, lang } = ruler!, key = lang + s, known = widths.get(key);
  if (known !== undefined) return known;
  const a = ctx.world.spawn({ x: 99999, y: 0, text: { text: s, size: 60, font } }), w = a.width / 60;
  a.kill();
  widths.set(key, w);
  return w;
}

const SIGN: Record<string, string> = { '*': '×', ':': '÷', '-': '−', '·': '·' };
const row = (list: Box[]): Box => ({
  w: list.reduce((s, b) => s + b.w, 0), up: Math.max(0, ...list.map((b) => b.up)), down: Math.max(0, ...list.map((b) => b.down)),
  at(x, y) { for (const b of list) { b.at(x, y); x += b.w; } },
});

function layout(tree: Node, size: number, ink: Ink, lang: string): Box {
  const glyphs = (s: string, z: number, before = 0, after = 0): Box => { const w = wide(s) * z; return { w: w + (before + after) * z, up: z * 0.42, down: z * 0.42, at: (x, y) => ink.text(s, x + before * z + w / 2, y, z) }; };
  const space = (w: number): Box => ({ w, up: 0, down: 0, at: () => undefined });
  const lift = (b: Box, dy: number): Box => ({ w: b.w, up: b.up + dy, down: b.down - dy, at: (x, y) => b.at(x, y + dy) });
  /** Brackets as tall as what they hold. */
  const wrap = (b: Box, z: number, l = '(', r = ')'): Box => {
    const h = Math.max(b.up, b.down) * 2 + z * 0.08, tall = Math.max(1, h / (z * 0.92)), w = wide(l) * z;
    return { w: b.w + w * 2, up: h / 2, down: h / 2, at: (x, y) => { ink.text(l, x + w / 2, y, z, tall); b.at(x + w, y); ink.text(r, x + w * 1.5 + b.w, y, z, tall); } };
  };
  const stack = (top: Box, low: Box, z: number, bar: boolean): Box => {
    const w = Math.max(top.w, low.w) + z * 0.24, g = z * (bar ? 0.09 : 0.02);
    return { w: w + z * 0.12, up: top.up + top.down + g, down: low.up + low.down + g, at: (x, y) => { const m = x + z * 0.06 + w / 2; top.at(m - top.w / 2, y + g + top.down); low.at(m - low.w / 2, y - g - low.up); if (bar) ink.line(m - w / 2, y, m + w / 2, y, z * 0.055); } };
  };
  const compound = (n: Node): boolean => n.t === 'row' && n.c.some((c) => c.t === 'op');

  const put = (n: Node, z: number, deep: number): Box => {
    // Fractions inside fractions get smaller, but never too small to read.
    const less = Math.max(z * (deep ? 0.86 : 0.8), size * 0.5);
    switch (n.t) {
      case 'num': return glyphs(n.s, z);
      case 'var': return glyphs(n.s === 'pi' ? 'π' : n.s === 'inf' ? '∞' : n.s, z, 0.02, 0.02);
      case 'op': return glyphs(SIGN[n.s] ?? n.s, z, 0.18, 0.18);
      case 'gap': { const w = z * 1.08, h = z * 0.98; return { w: w + z * 0.2, up: h / 2, down: h / 2, at: (x, y) => ink.gap(x + z * 0.1 + w / 2, y, w, h) }; }
      case 'par': return wrap(put(n.x, z, deep), z);
      case 'row': return row(n.c.flatMap((c, i) => {
        const last = n.c[i - 1];
        // A sign in front of a number stands close to it.
        if (c.t === 'op' && (i === 0 || (last.t === 'op' && c.s === '-'))) return [glyphs(SIGN[c.s] ?? c.s, z, 0.02, 0.05)];
        const word = c.t === 'call' && /^(sin|cos|tan|ln|log)$/.test(c.f) && last && last.t !== 'op';
        const dot = c.t === 'call' && c.f === 'mixed';
        return word || dot ? [space(z * 0.12), put(c, z, deep)] : [put(c, z, deep)];
      }));
      case 'pow': {
        const e = put(n.e, Math.max(z * 0.62, size * 0.42), deep + 1);
        // sin²x
        if (n.b.t === 'call' && /^(sin|cos|tan)$/.test(n.b.f)) return row([glyphs(n.b.f, z), lift(e, z * 0.34 + e.down * 0.4), space(z * 0.1), arg(n.b.a[0], z, deep)]);
        const b = put(n.b, z, deep);
        return row([b, lift(e, Math.max(z * 0.3, b.up - z * 0.12) + e.down * 0.35)]);
      }
      case 'call': return call(n.f, n.a, z, deep, less);
    }
  };
  const adds = (n: Node): boolean => n.t === 'row' && n.c.some((c, i) => i > 0 && c.t === 'op' && (c.s === '+' || c.s === '-'));
  /** What stands behind a big sign: in brackets only when it is a sum. */
  const term = (n: Node, z: number, deep: number): Box => (adds(n) ? wrap(put(n, z, deep), z) : put(n, z, deep));
  /** What stands behind sin or ln: in brackets only when it is a sum or a product with signs. */
  const arg = (n: Node, z: number, deep: number): Box => (compound(n) ? wrap(put(n, z, deep), z) : put(n, z, deep));
  /** A big sign with something written over and under it. */
  const big = (sign: string, over: Box | null, under: Box, z: number, scale: number): Box => {
    const g = glyphs(sign, z * scale), w = Math.max(g.w, over?.w ?? 0, under.w), h = z * scale * 0.42;
    return { w: w + z * 0.14, up: h + (over ? over.up + over.down : 0), down: h + under.up + under.down, at: (x, y) => { const m = x + w / 2; g.at(m - g.w / 2, y); if (over) over.at(m - over.w / 2, y + h + over.down); under.at(m - under.w / 2, y - h - under.up); } };
  };
  const call = (f: string, a: Node[], z: number, deep: number, less: number): Box => {
    const tiny = Math.max(z * 0.56, size * 0.4);
    switch (f) {
      case 'frac': return stack(put(a[0], less, deep + 1), put(a[1], less, deep + 1), z, true);
      case 'mixed': return row([put(a[0], z, deep), stack(put(a[1], less, deep + 1), put(a[2], less, deep + 1), z, true)]);
      case 'root': {
        const b = put(a[0], z * 0.96, deep), up = b.up + z * 0.12, down = b.down, l = z * 0.46, t = z * 0.06;
        return { w: b.w + l + z * 0.12, up: up + z * 0.06, down, at: (x, y) => { b.at(x + l, y); ink.line(x + z * 0.04, y - down * 0.15, x + z * 0.14, y - down * 0.05, t); ink.line(x + z * 0.14, y - down * 0.05, x + z * 0.25, y - down * 0.95, t * 1.5); ink.line(x + z * 0.25, y - down * 0.95, x + z * 0.42, y + up, t); ink.line(x + z * 0.42, y + up, x + l + b.w + z * 0.08, y + up, t); } };
      }
      case 'abs': { const b = put(a[0], z, deep), h = Math.max(b.up, b.down) * 1.04, p = z * 0.16; return { w: b.w + p * 2, up: h, down: h, at: (x, y) => { b.at(x + p, y); for (const q of [x + p * 0.45, x + b.w + p * 1.55]) ink.line(q, y - h, q, y + h, z * 0.055); } }; }
      case 'sin': case 'cos': case 'tan': case 'ln': return row([glyphs(f, z), space(z * (compound(a[0]) ? 0.02 : 0.14)), arg(a[0], z, deep)]);
      case 'log': { const b = put(a[0], tiny, deep + 1); return row([glyphs('log', z), lift(b, -z * 0.3), space(z * 0.1), arg(a[1], z, deep)]); }
      case 'deg': return row([put(a[0], z, deep), glyphs('°', z)]);
      case 'pct': return row([put(a[0], z, deep), glyphs('%', z, 0.03)]);
      case 'ratio': return row([put(a[0], z, deep), glyphs(':', z, 0.14, 0.14), put(a[1], z, deep)]);
      case 'list': return row(a.flatMap((n, i) => (i ? [glyphs(',', z, 0, 0.22), put(n, z, deep)] : [put(n, z, deep)])));
      case 'vec': return wrap(row(a.flatMap((n, i) => (i ? [glyphs(',', z, 0, 0.2), put(n, z, deep)] : [put(n, z, deep)]))), z);
      case 'comb': case 'perm': {
        // As the schools of each country write it: ₅C₂, or C with the 2 above the 5.
        const [n, k] = a.map((q) => put(q, tiny, deep + 1)), sign = glyphs(f === 'comb' ? 'C' : 'P', z);
        if (lang !== 'zh') return row([lift(n, -z * 0.26), sign, lift(k, -z * 0.26)]);
        return row([sign, { w: Math.max(n.w, k.w), up: z * 0.6, down: z * 0.6, at: (x, y) => { k.at(x, y + z * 0.3); n.at(x, y - z * 0.3); } }]);
      }
      case 'diff': return row([wrap(put(a[0], z, deep), z), lift(glyphs('′', z * 0.9), z * 0.12)]);
      case 'lim': return row([big('lim', null, row([put(a[0], tiny, deep + 1), glyphs('→', tiny, 0.05, 0.05), put(a[1], tiny, deep + 1)]), z, 1), space(z * 0.1), term(a[2], z, deep)]);
      case 'sum': return row([big('Σ', put(a[1], tiny, deep + 1), row([glyphs('k=', tiny), put(a[0], tiny, deep + 1)]), z, 1.35), space(z * 0.06), term(a[2], z, deep)]);
      case 'int': {
        const lo = put(a[0], tiny, deep + 1), hi = put(a[1], tiny, deep + 1), sign = glyphs('∫', z * 1.5), h = z * 0.62;
        return row([{ w: sign.w * 0.86 + Math.max(lo.w, hi.w) + z * 0.06, up: h + hi.up, down: h + lo.down, at: (x, y) => { sign.at(x, y); hi.at(x + sign.w * 0.86, y + h); lo.at(x + sign.w * 0.66, y - h); } }, term(a[2], z, deep), glyphs('dx', z, 0.12)]);
      }
      default: return glyphs(f, z);
    }
  };
  return put(tree, size, 0);
}

export interface Look { color?: Color; layer: number; font?: string; lang: string; align?: 'left' | 'center'; line?: Color; gap?: Color; bold?: { color: Color; width: number } }

/** A formula on the screen. It is made once for its text; `move` carries all its parts along. */
export class Formula {
  readonly w: number; readonly h: number; readonly size: number;
  private parts: { a: Actor; dx: number; dy: number }[] = [];
  x: number; y: number;
  constructor(ctx: Ctx, text: string, x: number, y: number, size: number, room: { w: number; h?: number }, look: Look) {
    const font = look.font ?? 'maths', tree = read(text), color = look.color ?? '#fff6df', parts = this.parts;
    ruler = { ctx, font, lang: look.lang };
    const spawn = (a: Actor, dx: number, dy: number): void => { parts.push({ a, dx, dy }); };
    const ink: Ink = {
      text(s, px, py, z, tall = 1) { const a = ctx.world.spawn({ x: 0, y: 0, text: { text: s, size: z, color, font, outline: look.bold }, layer: look.layer }); a.scaleY = tall; spawn(a, px, py); },
      line(x1, y1, x2, y2, thick) { const len = Math.hypot(x2 - x1, y2 - y1), t = Math.max(1.6, thick), a = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: len + t * 0.6, height: t, color: look.line ?? color, radius: t / 2 }, layer: look.layer }); a.angle = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI; spawn(a, (x1 + x2) / 2, (y1 + y2) / 2); },
      gap(px, py, w, h) { spawn(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w, height: h, color: look.gap ?? '#ffcf6b', radius: h * 0.2 }, layer: look.layer - 0.02 }), px, py); spawn(ctx.world.spawn({ x: 0, y: 0, text: { text: '?', size: h * 0.86, color: '#3a2a4a', font }, layer: look.layer }), px, py); },
    };
    // First as large as wanted, then as large as there is room.
    let b = layout(tree, size, ink, look.lang), z = size;
    const k = Math.min(1, room.w / b.w, room.h ? room.h / (b.up + b.down) : 1);
    if (k < 1) { z = size * k; b = layout(tree, z, ink, look.lang); }
    this.size = z; this.w = b.w; this.h = b.up + b.down;
    // The middle of the box, not the middle line, goes to the wanted height.
    b.at(look.align === 'left' ? 0 : -b.w / 2, (b.down - b.up) / 2);
    this.x = x; this.y = y;
    this.move(x, y);
  }
  move(x: number, y: number): void { this.x = x; this.y = y; for (const p of this.parts) { p.a.x = x + p.dx; p.a.y = y + p.dy; } }
  layer(n: number): void { for (const p of this.parts) p.a.layer = n; }
  alpha(v: number): void { for (const p of this.parts) p.a.alpha = v; }
  show(on: boolean): void { for (const p of this.parts) p.a.visible = on; }
  kill(): void { for (const p of this.parts) p.a.kill(); this.parts = []; }
}

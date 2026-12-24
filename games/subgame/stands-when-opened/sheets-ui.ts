// The sheets that lie over the book: how to, a book that is sewn, choosing a piece, drawing a shape of one's own.
import type { Actor, Ctx } from '../../../engine/api/core';
import { IDS, PAL, piece, prepare } from './art';
import { STORY } from './pages-data';
import { hear } from './sounds';
import { books, memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['grab-d', 64, 64], ['grab-h', 64, 64], ['knob', 72, 72], [piece(ctx, 'wicket', 1, 3, true), 150, 70], ['photo', 0, 0], ['grandpa', 66, 78]]; prepare(ctx, ['grab-d', 'grab-h', 'knob', 'photo', 'grandpa']); p.veil('#1c2c34b0'); p.plate(0, 0, 1130, 690, 'sheet'); p.text(0, 300, w.help, 46, { color: PAL.coral, fit: 700 }); w.helpLines.forEach((t, i) => { const y = 214 - i * 87; if (i === 4) for (let k = 0; k < 12; k++) p.keep(ctx.world.spawn({ x: -498 + (k % 4) * 21, y: y + 21 - Math.floor(k / 4) * 21, shape: { kind: 'rect', width: 18, height: 18, color: k < 7 ? PAL.sun : '#d8ceb4' }, layer: 95 })); else p.picture(-466, y, ...pics[i]); p.text(-378, y, t, 27, { color: PAL.ink, width: 890, align: 'left' }); }); const done = (): void => { p.close(); back(); }; p.button(0, -302, 280, 70, 'main', done, w.close, 31); p.back = done; return p;
}
export function endSheet(ctx: Ctx, book: number, fresh: boolean): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.4), en = langOf(ctx) === 'en'; prepare(ctx, [`book${book}`, 'jia']); p.veil('#1c2c3470'); p.plate(60, 0, 900, 470, 'sheet'); const b = p.picture(-360, 10, `book${book}`, 270, 360, 6); b.angle = 4; const t = p.text(-352, 40, w.books[book], 32, { color: '#fff3cf', width: en ? 150 : 180 }, 8); t.angle = 4; p.text(130, 168, w.sewn, 54, { color: PAL.coral, fit: 560 }); if (book === 3) p.text(130, 82, w.last[0], 26, { color: PAL.ink, width: 600 }); if (fresh) p.text(130, book === 3 ? -4 : 50, w.reward[book], 29, { color: PAL.ink, width: 580 }); const last = books(memory(ctx)) >= 4 || !fresh; p.button(270, -152, 330, 92, 'main', () => (last ? ctx.goto('own') : ctx.goto('book', { book: book + 1 })), last ? w.ownGo : w.nextBook, 33); p.button(-20, -152, 220, 84, 'side', () => ctx.goto('shelf'), w.board, 27); p.back = () => ctx.goto('shelf'); return p;
}
/** All pieces that have stood in a sewn book. */
export function seenPieces(sewn: number): { id: string; wide: number }[] { const l: { id: string; wide: number }[] = []; STORY.slice(0, sewn * 3).forEach((s) => s.pieces.forEach(([id, a, b]) => { if (!l.some((q) => q.id === id)) l.push({ id, wide: b - a + 1 }); })); return l; }
const TALL: Record<string, number> = { stage: 2, wall: 3, meadow: 3, wave: 3, swell: 3, bridge: 3, wicket: 3, house: 5, keep: 5, tower: 6, scene: 5 };
export function pieceSheet(ctx: Ctx, take: (id: string, wide: number) => void, draw: (() => void) | null, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.2), list = seenPieces(books(memory(ctx))), shut = (): void => { p.close(); back(); }; p.veil('#1c2c34a0'); p.plate(0, 0, 1220, 700, 'sheet'); p.text(-60, 306, w.add, 42, { color: PAL.coral, fit: 700 }); const n = list.length + (draw ? 1 : 0), cols = n > 18 ? 7 : 6, rows = Math.ceil(n / cols), dx = 1170 / cols, dy = Math.min(150, 560 / rows); for (let i = 0; i < n; i++) { const x = -585 + dx * ((i % cols) + 0.5), y = 262 - dy * (Math.floor(i / cols) + 0.5), q = list[i], b = p.plate(x, y, dx - 12, dy - 10, 'slip', 2), parts: Actor[] = [b]; if (q) { const h = TALL[q.id] ?? 4, pw = q.wide * 218, ph = h * 34, k = Math.min((dx - 34) / pw, (dy - 56) / ph); parts.push(p.picture(x, y + 12, piece(ctx, q.id, q.wide, h, true), pw * k, ph * k)); } else { prepare(ctx, ['tint']); parts.push(p.picture(x, y + 14, 'tint', 48)); } parts.push(p.text(x, y - dy / 2 + 24, q ? w.names[q.id] : w.draw, 21, { color: PAL.ink, fit: dx - 26 })); p.spot(x, y, dx - 10, dy - 8, () => { p.close(); if (q) take(q.id, q.wide); else draw!(); }, parts); } p.button(510, 308, 170, 62, 'side', shut, w.never, 24); p.back = shut; return p;
}
/** One line drawn round something; the points become a card from 0 to 100. */
export class DrawSheet {
  panel: Panel;
  private ctx: Ctx;
  private pts: number[] = [];
  private dots: Actor[] = [];
  private state: 'wait' | 'draw' | 'done' = 'wait';
  private note: Actor;
  private take: (shape: number[]) => void;
  constructor(ctx: Ctx, take: (shape: number[]) => void, back: () => void) { this.ctx = ctx; this.take = take; const w = TEXT[langOf(ctx)], p = (this.panel = new Panel(ctx, 80, 0.2)); p.veil('#1c2c34a0'); p.plate(0, 0, 900, 700, 'sheet'); p.text(0, 304, w.draw, 40, { color: PAL.coral, fit: 600 }); this.note = p.text(0, 252, w.drawHow, 24, { color: PAL.ink, fit: 820 }); p.plate(0, -8, 640, 460, 'slip', 1); const shut = (): void => { p.close(); this.clean(); back(); }; p.button(-280, -298, 220, 68, 'side', shut, w.never, 26); p.button(0, -298, 220, 68, 'side', () => this.clean(), w.again, 26); p.button(280, -298, 240, 72, 'main', () => { if (this.state === 'done') { const s = this.shape(); p.close(); this.clean(); this.take(s); } }, w.use, 28); p.back = shut; p.first = 2; }
  private clean(): void { for (const d of this.dots) d.kill(); this.dots = []; this.pts = []; this.state = 'wait'; }
  private box(): number[] { const xs = this.pts.filter((_, i) => i % 2 === 0), ys = this.pts.filter((_, i) => i % 2); return [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]; }
  private shape(): number[] { const [a, b, c, d] = this.box(), n = this.pts.length / 2, m = Math.min(44, n), s: number[] = []; for (let i = 0; i < m; i++) { const k = Math.floor((i * n) / m) * 2; s.push(Math.round(((this.pts[k] - a) / (b - a)) * 100), Math.round(((d - this.pts[k + 1]) / (d - c)) * 100)); } return s; }
  update(dt: number): void {
    const { pointer: p } = this.ctx.input, inside = Math.abs(p.x) < 312 && Math.abs(p.y + 8) < 222; if (p.pressed && inside) { this.clean(); this.state = 'draw'; } if (this.state === 'draw') { if (!p.down) { const [a, b, c, d] = this.pts.length > 12 ? this.box() : [0, 0, 0, 0]; if (b - a < 70 || d - c < 50) { this.clean(); this.note.setText(TEXT[langOf(this.ctx)].blank); } else { this.state = 'done'; hear(this.ctx, 'cut'); const n = this.pts.length; this.line(this.pts[n - 2], this.pts[n - 1], this.pts[0], this.pts[1]); } } else { const x = Math.max(-312, Math.min(312, p.x)), y = Math.max(-230, Math.min(214, p.y)), n = this.pts.length; if (!n || Math.hypot(x - this.pts[n - 2], y - this.pts[n - 1]) > 9) { if (n) this.line(this.pts[n - 2], this.pts[n - 1], x, y); this.pts.push(x, y); } } return; } this.panel.update(dt);
  }
  private line(x0: number, y0: number, x1: number, y1: number): void { const a = this.ctx.world.spawn({ x: (x0 + x1) / 2, y: (y0 + y1) / 2, shape: { kind: 'rect', width: Math.hypot(x1 - x0, y1 - y0) + 5, height: 6, color: PAL.ink, radius: 3 }, layer: 86 }); a.angle = (Math.atan2(y1 - y0, x1 - x0) * 180) / Math.PI; this.dots.push(a); }
}
void IDS;

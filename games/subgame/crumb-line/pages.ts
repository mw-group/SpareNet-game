// Title, the picnic book with its fifteen drawings, the basket, granny's notes, and the page for new blankets.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, PAL, prepare } from './art';
import { H, W } from './colony';
import { blanket, PRICE, TOOLS, word } from './meadow';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { buy, clock, keep, memory } from './store';
import { Panel } from './ui';
import { ground } from './view';
import { langOf, TEXT } from './words';

const open = (ctx: Ctx, p: Panel, title: string, back: () => void, money = true): void => { prepare(ctx, ['book', 'cap']); ctx.platform.mayLeave(true); ctx.audio.loop('noon', { volume: 0.55 }); ctx.world.spawn({ x: 0, y: 0, image: 'book', layer: -20 }); p.button(-552, 304, 130, 78, 'side', back, '←', 44); p.back = back; p.text(-460, 304, title, 54, { font: 'title', color: PAL.cherry, align: 'left', fit: 560 }); if (money) { p.plate(530, 304, 180, 68, 'slip', 1); p.picture(476, 304, 'cap', 52); p.text(552, 304, `${memory(ctx).caps}`, 38, { color: PAL.ink }); } };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); prepare(ctx, ['poster']); ctx.platform.mayLeave(true); ctx.audio.loop('noon', { volume: 0.6 }); ctx.world.spawn({ x: 40, y: 0, image: 'poster', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(lang === 'zh' ? 40 : 60, 270, w.title, lang === 'en' ? 104 : 96, { font: 'title', color: PAL.cherry, fit: 760, outline: { color: '#fffaf0', width: 10 } }); const t = p.text(452, 0, w.line, 30, { color: PAL.ink, width: 300 }); t.y = 96; p.plate(452, 96, 344, t.height + 40, 'slip', 1);
    const go = (): void => { if (m.run) ctx.goto('picnic', { n: m.run.n, word: m.run.word || undefined, run: m.run }); else if (m.done < 15) ctx.goto('picnic', { n: m.done }); else ctx.goto('list'); }, fresh = !m.opened && !m.run; p.button(452, -62, 344, 116, 'main', go, m.run ? w.go : w.start, lang === 'zh' ? 46 : 38); if (!fresh) p.button(452, -180, 344, 84, 'side', () => ctx.goto('list'), w.list, 36); p.button(452, fresh ? -180 : -280, 344, 78, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 32);
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
export class List {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); open(ctx, p, w.list, () => ctx.goto('title')); prepare(ctx, ['star', 'bell', 'lock', ...Array.from({ length: 15 }, (_, i) => `mini${i + 1}`)]);
    for (let i = 0; i < 15; i++) { const x = -480 + (i % 5) * 240, y = 182 - Math.floor(i / 5) * 156, on = i <= m.done, a = p.picture(x, y, `mini${i + 1}`, 178, 110, 3), now = i === m.done, s = p.plate(x, y - 66, 214, 44, now ? 'main' : 'slip', 4), t = p.text(x, y - 66, `${i + 1} ${w.picnics[i][0]}`, 27, { color: now ? '#fffaf0' : PAL.ink, fit: 200 }, 7); if (!on) { a.alpha = 0.28; s.alpha = 0.5; t.alpha = 0.6; continue; } if (i < m.done) for (let k = 0; k < 3; k++) { const q = p.picture(x - 66 + k * 32, y + 38, 'star', 32, 32, 6); q.alpha = k < m.stars[i] ? 1 : 0.25; } if (m.bells.includes(i)) p.picture(x + 72, y + 36, 'bell', 36, 36, 6); p.spot(x, y - 18, 220, 148, () => ctx.goto('picnic', { n: i }), [a, s, t]); if (i === Math.min(m.done, 14)) p.first = p.buttons.length - 1; }
    const rich = TOOLS.some((t) => ((PRICE[t] as readonly number[])[m.kit[t]] ?? 1e9) <= m.caps), all = m.done >= 15; p.button(-400, -294, 340, 88, rich ? 'main' : 'side', () => ctx.goto('basket'), w.shop, 34); p.button(-20, -294, 380, 88, 'side', () => ctx.goto('notes'), `${w.notes}  ${m.tricks.length}/12`, 32); p.button(388, -294, 390, 88, all ? 'main' : 'off', () => { if (all) ctx.goto('fresh'); else { const t = p.text(388, -226, w.locked, 27, { color: PAL.ink, fit: 420 }, 9); p.plate(388, -226, t.width + 34, 46, 'slip', 8); } }, w.fresh, 32);
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Basket {
  private ctx: Ctx; private panel: Panel;
  constructor(ctx: Ctx) { this.ctx = ctx; this.panel = this.build(true); }
  private build(first: boolean, at = -1): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.25); if (first) open(ctx, p, w.shop, () => ctx.goto('list')); else { p.button(-552, 304, 130, 78, 'side', () => ctx.goto('list'), '←', 44); p.back = (): void => ctx.goto('list'); p.text(-460, 304, w.shop, 54, { font: 'title', color: PAL.cherry, align: 'left', fit: 560 }); p.plate(530, 304, 180, 68, 'slip', 1); p.picture(476, 304, 'cap', 52); p.text(552, 304, `${m.caps}`, 38, { color: PAL.ink }); } const pics: [string, number, number][] = [['cloth', 90, 79], ['cup3', 70, 79], ['pen', 90, 79], ['mint', 84, 78], ['bowl', 92, 78]]; prepare(ctx, [...pics.map((q) => q[0]), 'granny-0', 'basket']); p.picture(-478, 30, 'basket', 220); p.picture(-478, -196, 'granny-0', 180, 199);
    TOOLS.forEach((t, i) => { const y = 192 - i * 106, list = PRICE[t] as readonly number[], lv = m.kit[t], cost = list[lv], can = cost !== undefined && cost <= m.caps, col = PAL.ink, b = p.button(130, y, 900, 96, cost === undefined ? 'off' : 'side', () => { if (cost === undefined) return; if (buy(ctx, t)) { hear(ctx, 'buy'); const n = p.buttons.indexOf(b); p.close(); this.panel = this.build(false, n); if (ctx.input.device !== 'touch') this.panel.mark = n; } else { const s = p.text(470, y, w.lack(cost - m.caps), 29, { color: PAL.cherry, fit: 190 }, 9); p.plate(470, y, s.width + 34, 58, 'slip', 8); } }); p.plate(-258, y, 104, 84, 'slip', 4); b.parts.push(p.picture(-258, y, ...pics[i], 8), p.text(-190, y + 20, w.goods[i][0], 34, { color: col, align: 'left', fit: 260 }, 6), p.text(-190, y - 21, w.goods[i][1], 27, { color: col, align: 'left', fit: 420 }, 6)); for (let k = 0; k < list.length; k++) p.keep(ctx.world.spawn({ x: 262 + k * 28, y: y + 20, shape: { kind: 'circle', radius: 10, color: k < lv ? PAL.orange : '#d8c8a4' }, layer: 27 })); if (cost !== undefined && can) b.parts.push(p.plate(498, y + 2, 146, 72, 'main', 4)); if (cost !== undefined) b.parts.push(p.picture(464, y, 'cap', 50, 50, 6), p.text(530, y, `${cost}`, 38, { color: can ? '#fffaf0' : PAL.ink }, 6)); else b.parts.push(p.text(500, y, w.maxed, 29, { color: col, fit: 150 }, 6)); });
    p.first = at >= 0 ? at : 1; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Notes {
  private panel: Panel;
  constructor(ctx: Ctx) { const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)), pics = ['ant-lead-0', 'pip', 'bowl', 'ant-scout-0', 'ant-plain-0', 'ant-fast-0', 'ant-big-0', 'ant-wing-0', 'ant-mind-0', 'ant-queen-0', 'cloth', 'cake3']; open(ctx, p, w.notes, () => ctx.goto('list'), false); prepare(ctx, [...pics, 'lock']); p.text(590, 304, w.notesLine, 29, { color: PAL.ink, align: 'right', fit: 620 }); w.tricks.forEach(([a, b], i) => { const x = -400 + (i % 3) * 400, y = 180 - Math.floor(i / 3) * 140, on = m.tricks.includes(i); const q = p.plate(x, y, 386, 128, on ? 'slip' : 'pale', 1); if (!on) q.alpha = 0.6; const wide = pics[i].startsWith('ant') || pics[i] === 'cake3' || pics[i] === 'bowl' || pics[i] === 'cloth', pic = p.picture(x - 138, y, pics[i], wide ? 92 : 64, wide ? 74 : 64); if (!on) pic.alpha = 0.15; const t = p.text(x - 82, y + 34, on ? a : '？', 31, { color: on ? PAL.cherry : PAL.ink, align: 'left', fit: 262 }); const s = p.text(x - 82, y - 18, b, 26, { color: PAL.ink, align: 'left', width: 266 }); if (!on) t.alpha = s.alpha = 0.6; }); }
  update(dt: number): void { this.panel.update(dt); }
}
const KEYS = 'ACDEFHJKLMNPRTUVWXYZ';
export class Fresh {
  private ctx: Ctx; private panel: Panel; private map: Actor[] = []; private at = 0;
  constructor(ctx: Ctx) { this.ctx = ctx; const m = memory(ctx); if (m.word.length !== 5) { m.word = word(Math.random); keep(ctx); } this.panel = this.build(true); }
  private build(first: boolean): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, first ? 0.25 : 0.05); if (first) open(ctx, p, w.fresh, () => ctx.goto('list'), false); else { p.button(-552, 304, 130, 78, 'side', () => ctx.goto('list'), '←', 44); p.back = (): void => ctx.goto('list'); p.text(-460, 304, w.fresh, 54, { font: 'title', color: PAL.cherry, align: 'left', fit: 560 }); }
    for (const a of this.map) a.kill(); this.map = []; const g = blanket(m.word), k = 0.51, x0 = -322, y0 = 44, add = (a: Actor): Actor => { this.map.push(a); return a; }; prepare(ctx, ['nest', 'bowl', 'cake3', 'flag']); ground(ctx, g, m.word.charCodeAt(0) % 4, x0, y0, k, 2, add); const put = (q: number[], n: string, s: number, h: number): void => { add(ctx.world.spawn({ x: x0 + (q[0] + 0.5 - W / 2) * CELL * k, y: y0 - (q[1] + 0.5 - H / 2) * CELL * k, image: n, size: { width: s, height: h }, layer: 7 })); }; for (const q of g.nests) put(q, 'nest', 60, 57); for (const q of g.bowls) put(q, 'bowl', 66, 56); for (const q of g.cakes) put(q, 'cake3', 78, 67); if (g.wind) put([25, 0], 'flag', 44, 46);
    p.text(290, 0, w.freshLine, 28, { color: PAL.ink, width: 520 }).y = 180; if (m.best) p.text(290, 82, `${w.best(clock(m.best))}　${m.bestWord}`, 30, { color: PAL.cherry, fit: 520 }); [...m.word].forEach((c, i) => { const b = p.button(130 + i * 80, 14, 72, 80, i === this.at ? 'main' : 'side', () => { this.at = i; this.redo(); }, c, 44); void b; }); p.text(290, -54, w.type, 26, { color: PAL.ink, fit: 520 });
    [...KEYS].forEach((c, i) => p.button(2 + (i % 10) * 64, -112 - Math.floor(i / 10) * 66, 58, 60, 'side', () => { m.word = m.word.slice(0, this.at) + c + m.word.slice(this.at + 1); this.at = (this.at + 1) % 5; keep(ctx); this.redo(); }, c, 32)); p.button(-190, -286, 340, 88, 'side', () => { m.word = word(Math.random); keep(ctx); this.redo(); }, w.freshNew, 34); const n = p.buttons.length; p.button(190, -286, 340, 88, 'main', () => ctx.goto('picnic', { n: 14, word: m.word }), w.freshGo, 36); p.first = n; return p;
  }
  private redo(): void { const k = this.panel.mark; this.panel.close(); this.panel = this.build(false); if (k >= 0) this.panel.mark = k; }
  update(dt: number): void { this.panel.update(dt); }
}

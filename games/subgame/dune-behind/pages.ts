// Title, the map of the road with its ten places, packing, the twelve doors by the sea, and the road back.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare, SPOTS } from './art';
import { offer, PRICE, WARES } from './road';
import { helpSheet, nameOf } from './sheets-ui';
import { hear } from './sounds';
import { buy, keep, memory } from './store';
import type { Rule } from './town';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const purse = (ctx: Ctx, p: Panel): void => { p.plate(516, 300, 190, 70, 'slip', 1); p.picture(458, 300, 'coin', 50); p.text(540, 300, `${memory(ctx).coins}`, 38); };
const head = (ctx: Ctx, p: Panel, title: string, back: () => void, money = true): void => { prepare(ctx, ['coin']); p.button(-548, 300, 130, 78, 'side', back, '←', 44); p.back = back; const t = p.text(-452, 300, title, 50, { font: 'title', align: 'left', fit: 620 }); p.plate(t.x, 300, t.width + 50, 78, 'slip', 1); if (money) purse(ctx, p); };
const lay = (ctx: Ctx, bg: string): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop('town', { volume: 0.45 }); ctx.world.spawn({ x: 0, y: 0, image: bg, layer: -20 }); };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(-60, 262, w.title, lang === 'en' ? 88 : 104, { font: 'title', color: PAL.ink, fit: 900, outline: { color: '#faf3df', width: 12 } }); const l = p.text(-60, 168, w.line, 30, { fit: 860 }); p.plate(l.x, 168, l.width + 48, 60, 'slip', 1);
    const go = (): void => { const r = m.run; if (r) ctx.goto('move', { n: r.n, back: r.back, run: r }); else if (m.done < 10) ctx.goto('move', { n: m.done }); else ctx.goto('map'); }, fresh = !m.tries && !m.run; p.button(454, -92, 340, 112, 'main', go, m.run ? w.go : w.start, 46); if (!fresh) p.button(454, -204, 340, 82, 'side', () => ctx.goto('map'), w.map, 34); p.button(454, fresh ? -204 : -298, 340, 78, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 32);
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
export class Chart {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'chart'); head(ctx, p, w.map, () => ctx.goto('title')); prepare(ctx, ['lock', 'tent', 'well', 'palm', 'kiln', 'market', 'tower', ...[0, 1, 2].flatMap((i) => [`seal${i}-0`, `seal${i}-1`])]); const icon = ['tent', 'well', 'palm', 'kiln', 'tent', 'market', 'tower', 'well', 'tent', 'tower'];
    SPOTS.forEach(([x, y], i) => { const on = i <= m.done, now = i === m.done, up = i % 2 === 0 ? -1 : 1, parts: Actor[] = [p.plate(x, y, 104, 104, now ? 'on' : 'slip', 2), p.picture(x, y + 2, on ? icon[i] : 'lock', on ? 92 : 48)]; const t = p.text(x, y + up * 78, w.places[i][0], 27, { fit: 176, color: on ? PAL.ink : '#8c7a58' }, 7); parts.push(t, p.plate(x, y + up * 78, t.width + 24, 42, 'slip', 6)); if (!on) { for (const a of parts) a.alpha = 0.65; return; } if (m.seals[i]) for (let k = 0; k < 3; k++) parts.push(p.picture(x + (k - 1) * 38, y + up * 122, `seal${k}-${m.seals[i] & (1 << k) ? 1 : 0}`, 36, 35)); p.spot(x, y + up * 34, 118, 180, () => ctx.goto('move', { n: i, run: m.run && !m.run.back && m.run.n === i ? m.run : undefined }), parts); if (i === Math.min(9, m.done)) p.first = p.buttons.length - 1; });
    const rich = WARES.some((q) => (PRICE[q][m.gear[q]] ?? 1e9) <= m.coins), all = m.done >= 10; p.button(-400, -298, 320, 88, rich ? 'main' : 'side', () => ctx.goto('packing'), w.shop, 34); p.button(-34, -298, 380, 88, 'side', () => ctx.goto('doors'), `${w.doors}  ${m.doors.length}/12`, 32); p.button(360, -298, 370, 88, all ? 'main' : 'off', () => { if (all) ctx.goto('back'); else { const t = p.text(360, -226, w.locked, 27, { fit: 400 }, 9); p.plate(360, -226, t.width + 34, 46, 'slip', 8); } }, w.road, 34);
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Packing {
  private ctx: Ctx; private panel: Panel;
  constructor(ctx: Ctx) { this.ctx = ctx; lay(ctx, 'cards'); this.panel = this.build(1); }
  private build(at: number): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.2); head(ctx, p, w.shop, () => ctx.goto('map')); prepare(ctx, ['heap1', 'horn', 'rope', 'camel', 'ling']); const pics: [string, number, number][] = [['heap1', 180, 131], ['horn', 130, 130], ['rope', 130, 130]];
    WARES.forEach((t, i) => { const x = (i - 1) * 376, list = PRICE[t], lv = m.gear[t], cost = list[lv], can = cost !== undefined && cost <= m.coins, b = p.button(x, -20, 352, 420, 'card', () => { if (cost === undefined) return; if (buy(ctx, t)) { hear(ctx, 'coins'); const n = p.buttons.indexOf(b), keys = p.mark >= 0; p.close(); this.panel = this.build(n); if (keys) this.panel.mark = n; } else { const s = p.text(x, -76, w.lack(cost - m.coins), 30, { color: PAL.brown, fit: 300 }, 9); p.plate(x, -76, s.width + 36, 54, 'side', 8); } }); b.parts.push(p.picture(x, 106, ...pics[i]), p.text(x, 14, w.wares[t][0], 40, { font: 'title', fit: 310 }), p.text(x, -34, w.wares[t][1], 28, { fit: 320 })); for (let k = 0; k < list.length; k++) p.keep(ctx.world.spawn({ x: x + (k - (list.length - 1) / 2) * 36, y: -86, shape: { kind: 'rect', width: 26, height: 16, color: k < lv ? PAL.brown : '#d9c79c', radius: 3 }, layer: 26 })); if (cost !== undefined) { b.parts.push(p.plate(x, -166, 210, 76, can ? 'main' : 'slip', 4), p.picture(x - 52, -166, 'coin', 50, 50, 6), p.text(x + 26, -166, `${cost}`, 38, { color: can ? '#faf3df' : PAL.ink }, 6)); } else b.parts.push(p.text(x, -166, w.maxed, 32, { color: PAL.brown }, 6)); });
    const l = p.text(0, -292, w.shopLine, 29, { fit: 900 }); p.plate(0, -292, l.width + 50, 58, 'slip', 1); p.first = at; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Doors {
  private panel: Panel;
  constructor(ctx: Ctx) { const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'coast'); head(ctx, p, w.doors, () => ctx.goto('map'), false); prepare(ctx, Array.from({ length: 12 }, (_, i) => `door${i}`)); w.doorList.forEach(([a, b], i) => { const x = -436 + (i % 4) * 291, y = 128 - Math.floor(i / 4) * 184, on = m.doors.includes(i); p.plate(x, y, 280, 172, on ? 'slip' : 'pale', 1); const d = p.picture(x - 88, y + 4, `door${i}`, 90, 104); if (!on) d.alpha = 0.16; const t = p.text(x + 46, y + (on ? 52 : 40), on ? a : '？', 30, { font: 'title', fit: 170 }), s = p.text(x + 46, y - 16, on ? b : i < 10 ? `${w.places[i][0]}\n${w.seals[1]}` : w.doorHow[i - 9], 26, { width: 172 }); if (s.height > 104) s.scaleX = s.scaleY = 104 / s.height; if (!on) t.alpha = s.alpha = 0.75; }); const l = p.text(588, 300, w.doorsLine, 28, { fit: 600, align: 'right' }); p.plate(l.x, 300, l.width + 40, 58, 'slip', 1); }
  update(dt: number): void { this.panel.update(dt); }
}
const MARK: Record<Rule, string> = { edge: 'coin', crew: 'hand', mixed: 'well', early: 'palm', loaded: 'heap1', banner: 'flag' };
export class RoadBack {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'cards'); head(ctx, p, w.road, () => ctx.goto('map'), false); p.text(560, 300, w.best(m.best), 36, { align: 'right', fit: 320, color: PAL.brown }); m.back ??= { seed: 1 + Math.floor(Math.random() * 1e6), n: 0, rules: [] }; keep(ctx); const b = m.back, need = Math.min(6, Math.floor(b.n / 3) + 1), go = (): void => ctx.goto('move', { n: b.n, back: true, run: m.run?.back && m.run.n === b.n ? m.run : undefined }); prepare(ctx, [...Object.values(MARK), 'camel']); const t = p.text(0, 0, w.roadLine, 28, { width: 1040 }); t.y = 210;
    if (b.rules.length < need) { p.text(0, 120, w.choose, 40, { font: 'title', fit: 900 }); offer(b.seed, b.n, b.rules).forEach((r, i) => { const x = (i - 1) * 372, q = p.button(x, -70, 350, 300, 'card', () => { b.rules.push(r); keep(ctx); ctx.goto('back'); }); const s = p.text(x, -128, w.rules[r][1], 28, { width: 310 }); if (s.height > 112) s.scaleX = s.scaleY = 112 / s.height; q.parts.push(p.picture(x, 26, MARK[r], r === 'loaded' ? 140 : 96, r === 'loaded' ? 102 : 96), p.text(x, -46, w.rules[r][0], 34, { font: 'title', fit: 310 }), s); if (!i) p.first = p.buttons.length - 1; }); }
    else { p.text(0, 112, `${w.stage(b.n + 1)}　${nameOf(ctx, b.n, true)}`, 46, { font: 'title', fit: 1000 }); b.rules.forEach((r, i) => { const x = (i - (b.rules.length - 1) / 2) * 190; p.plate(x, -24, 176, 176, 'slip', 1); p.picture(x, 6, MARK[r], r === 'loaded' ? 116 : 84, r === 'loaded' ? 84 : 84); p.text(x, -84, w.rules[r][0], 26, { fit: 160 }); }); p.first = p.buttons.length; p.button(0, -232, 400, 104, 'main', go, w.backGo, 42); }
  }
  update(dt: number): void { this.panel.update(dt); }
}

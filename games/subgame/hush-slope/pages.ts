// Title, the fifteen hills, the shop, the benches by the fire, and the snow days.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { FACES, HILLS, PRICE, WARES, type Ware } from './hills';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { buy, memory } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const lay = (ctx: Ctx, bg: string, fire = false): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop(fire ? 'fire' : 'hush', { volume: 0.5 }); ctx.world.spawn({ x: 0, y: 0, image: bg, layer: -20 }); };
const head = (ctx: Ctx, p: Panel, title: string, back: () => void, coins = -1): void => { p.button(-290, 580, 110, 90, 'side', back, '←', 44); p.back = back; const t = p.text(-212, 580, title, 48, { font: 'title', align: 'left', fit: coins >= 0 ? 330 : 520 }); p.plate(t.x, 580, t.width + 40, 84, 'slip', 1); if (coins >= 0) { prepare(ctx, ['heart']); p.plate(262, 580, 160, 84, 'slip', 1); p.picture(214, 580, 'heart', 46); p.text(284, 580, `${coins}`, 38); } };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)), size = lang === 'zh' ? 136 : lang === 'ja' ? 92 : 100; w.title.forEach((t, i) => p.text(0, 520 - i * (size + 14), t, size, { font: 'title', color: PAL.deep, fit: 660 })); const l = p.text(0, 246, w.line, 32, { fit: 620 }); p.plate(0, 246, l.width + 44, 60, 'slip', 1);
    const r = m.run, first = !m.done && !m.tries[0] && !r, go = (): void => { if (r) ctx.goto('climb', { mode: r.mode, n: r.n, run: r }); else if (m.done < 15) ctx.goto('climb', { mode: 'story', n: m.done }); else ctx.goto('hills'); }; p.button(0, -390, 440, 118, 'main', go, first ? w.start : w.go, 50); const help = (): void => { this.over = helpSheet(ctx, () => { this.over = null; }); }; if (first) p.button(0, -524, 320, 90, 'side', help, w.help, 36); else { p.button(-150, -524, 280, 96, 'side', () => ctx.goto('hills'), w.hills, 36); p.button(150, -524, 280, 96, 'side', help, w.help, 36); }
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
export class Hills {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'hill-0'); head(ctx, p, w.hills, () => ctx.goto('title'), m.coins); prepare(ctx, ['lamp', 'dark', 'lock']);
    HILLS.forEach((_, i) => { const x = ((i % 3) - 1) * 230, y = 434 - Math.floor(i / 3) * 166, on = i <= m.done, now = i === m.done, fn = (): void => ctx.goto('climb', m.run?.mode === 'story' && m.run.n === i ? { mode: 'story', n: i, run: m.run } : { mode: 'story', n: i }); if (!on) { p.plate(x, y, 218, 152, 'off', 2); p.text(x, y + 34, `${i + 1}`, 34, { color: '#5f7690' }); p.picture(x, y - 26, 'lock', 54); return; } const b = p.button(x, y, 218, 152, now ? 'main' : 'card', fn), c = now ? PAL.white : PAL.ink; b.parts.push(p.text(x, y + 48, `${i + 1}`, 30, { color: now ? '#c3d0dd' : '#5f7690' }), p.text(x, y + 6, w.list[i][0], 34, { color: c, fit: 200 })); for (let k = 0; k < 3; k++) b.parts.push(p.picture(x + (k - 1) * 54, y - 44, m.lamps[i] & (1 << k) ? 'lamp' : 'dark', 46)); if (i === Math.min(14, m.done)) p.first = p.buttons.length - 1; });
    const rich = WARES.some((q) => (PRICE[q][m.gear[q]] ?? 1e9) <= m.coins); p.button(-172, -404, 332, 100, rich ? 'main' : 'side', () => ctx.goto('shop'), w.shop, 38); p.button(172, -404, 332, 100, 'side', () => ctx.goto('fire'), w.fire, 34); p.button(0, -520, 676, 100, m.done >= 15 ? 'side' : 'off', () => { if (m.done >= 15) ctx.goto('more'); else { hear(ctx, 'no'); const t = p.text(0, -596, w.closed, 29, { fit: 640 }, 9); p.plate(0, -596, t.width + 36, 50, 'side', 8); } }, w.more, 36);
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Shop {
  private panel: Panel;
  constructor(private ctx: Ctx) { lay(ctx, 'camp', true); this.panel = this.build(0); }
  private build(at: number): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.2), icon: Record<Ware, string> = { whistle: 'whistle', pole: 'pole', team: 'coat', board: 'board' }; head(ctx, p, w.shop, () => ctx.goto('hills'), m.coins); prepare(ctx, [...Object.values(icon), 'team3', 'team4', 'heart']);
    WARES.forEach((t, i) => { const y = 400 - i * 212, list = PRICE[t], lv = m.gear[t], cost = list[lv], can = cost !== undefined && cost <= m.coins, hire = t === 'team' && cost !== undefined ? w.hire[lv] : null, b = p.button(0, y, 676, 196, 'card', () => { if (cost === undefined) return; if (buy(ctx, t)) { hear(ctx, 'coins'); const keys = p.mark >= 0; p.close(); this.panel = this.build(i); if (keys) this.panel.mark = i + 1; } else { hear(ctx, 'no'); const s = p.text(240, y + 62, w.lack(cost - m.coins), 29, { color: PAL.red, fit: 170 }, 9); void s; } });
      b.parts.push(hire ? p.picture(-262, y, `team${3 + lv}`, 128, 154) : p.picture(-262, y, icon[t], 112)); b.parts.push(p.text(-180, y + 52, hire ? hire[0] : w.wares[t][0], 40, { align: 'left', fit: 290 })); const s = p.text(-180, y - 8, hire ? hire[1] : w.wares[t][1], 30, { align: 'left', width: 300 }); if (s.height > 70) { const k = 70 / s.height; s.scaleX = s.scaleY = k; s.x = -180 + (s.width * k) / 2; } b.parts.push(s); for (let k = 0; k < list.length; k++) p.keep(ctx.world.spawn({ x: -166 + k * 38, y: y - 66, shape: { kind: 'circle', radius: 11, color: k < lv ? PAL.red : '#c3d0dd' }, layer: 26 }));
      if (cost !== undefined) b.parts.push(p.plate(240, y - 10, 164, 96, can ? 'main' : 'pale', 4), p.picture(196, y - 10, 'heart', 46, 46, 6), p.text(262, y - 10, `${cost}`, 42, { color: can ? PAL.white : PAL.ink }, 6)); else b.parts.push(p.text(240, y - 10, w.maxed, 34, { color: '#5f7690', fit: 170 }, 6)); });
    const l = p.text(0, -402, w.shopLine, 30, { fit: 640 }); p.plate(0, -402, l.width + 44, 58, 'slip', 1); p.button(0, -510, 440, 108, 'main', () => ctx.goto('climb', { mode: 'story', n: Math.min(14, m.done) }), w.next, 42); p.first = at + 1; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
/** Everybody who was brought down sits here, and has something to give and to say. */
export class Fire {
  private panel: Panel; private card: Actor[] = []; private flame: Actor; private t = 0;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'camp', true); head(ctx, p, w.fire, () => ctx.goto('hills')); prepare(ctx, ['fire', ...Array.from({ length: 8 }, (_, i) => `lost${i}`)]); let k = 0, count = 0; const groups: [number, number, number][] = [[2, 0, 2], [6, 0, 4], [12, 0, 6], [14, 0, 3]], full = groups.map(([h, a, z]) => Array.from({ length: z - a }, (_, i) => a + i).every((i) => m.saved[h] & (1 << i)));
    const show = (i: number, h: number, j: number): void => { for (const a of this.card) p.drop(a); const g = groups.findIndex(([q, a, z]) => q === h && j >= a && j < z), f = full[g] ?? false, a = p.text(0, -430, w.people[i][0], 36, { fit: 600 }, 8), b = p.text(0, -482, w.people[i][1], 32, { fit: 620 }, 8), c = f ? p.text(0, -532, w.family[g], 29, { fit: 630, color: PAL.red }, 8) : null; this.card = [p.plate(0, f ? -480 : -458, 676, f ? 170 : 130, 'sheet', 6), a, b, ...(c ? [c] : [])]; };
    FACES.forEach((l, h) => l.forEach((f, j) => { const i = k++, r = Math.floor(i / 8), x = ((i % 8) - 3.5) * 84 + (r % 2 ? 6 : -6), y = 440 - r * 106, on = !!(m.saved[h] & (1 << j)); const a = p.picture(x, y, `lost${f}`, 88, 106, 4 + r * 0.1); if (!on) { a.alpha = 0.16; return; } count++; p.spot(x, y, 80, 100, () => show(i, h, j), [a]); }));
    this.flame = p.picture(((59 % 8) - 1.4) * 84, 440 - 7 * 106 - 4, 'fire', 104, 104, 6); const n = p.text(0, -586, w.bench(count), 32, { fit: 500 }); p.plate(0, -586, n.width + 44, 58, 'slip', 1); p.first = Math.min(1, p.buttons.length - 1); if (count > 0) p.buttons[1].fn();
  }
  update(dt: number): void { this.panel.update(dt); this.t += dt; this.flame.scaleY = 1 + Math.sin(this.t * 1.6) * 0.03; }
}
export class More {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'hill-2'); head(ctx, p, w.more, () => ctx.goto('hills')); prepare(ctx, ['pine', 'whistle']);
    (['snow', 'one'] as const).forEach((k, i) => { const y = 220 - i * 530, r = m.run?.mode === k ? m.run : null; p.plate(0, y, 676, 500, 'sheet', 1); p.picture(-250, y + 160, i ? 'whistle' : 'pine', 100, i ? 100 : 124); p.text(50, y + 176, w[k][0], 52, { font: 'title', fit: 460 }); p.text(50, y + 108, w.count(m[k].count, m[k].same), 30, { fit: 460, color: PAL.red }); const s = p.text(0, y, w[k][1], 33, { width: 600 }); s.y = y - 4; if (s.height > 150) s.scaleX = s.scaleY = 150 / s.height; p.button(0, y - 164, 420, 108, 'main', () => ctx.goto('climb', r ? { mode: k, n: 0, run: r } : { mode: k, n: 0 }), r ? w.go : w.start, 42); }); p.first = 1;
  }
  update(dt: number): void { this.panel.update(dt); }
}

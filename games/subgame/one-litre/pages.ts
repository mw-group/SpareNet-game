// The pages between the drives: the first page, the hillside with twelve road signs, the yard at nightfall.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare, STOPS } from './art';
import { LAMP, ROADS, type Part } from './roads';
import { helpSheet, noteSheet } from './sheets-ui';
import { hear } from './sounds';
import { LAMPS, beaten, canBuy, fitted, isOpen, keep, looks, memory, nextRoad, price, won } from './store';
import { Track } from './truck';
import { Panel } from './ui';
import { View } from './view';
import { TEXT, langOf } from './words';

/** Morning, an empty road, the truck rolls with its engine off. */
export class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private view: View;
  private x = 260;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = nextRoad(mem), begun = Object.keys(mem.tries).length > 0, road = { ...ROADS[0], parts: Array.from({ length: 60 }, (_, i) => [420, i % 2 ? 1.6 : -1.6] as [number, number]), zones: [], time: 0 }; ctx.audio.loop('morning', { volume: 0.7 }); ctx.audio.loop('tyre', { volume: 0.12, rate: 0.7 }); ctx.platform.mayLeave(true);
    this.view = new View(ctx, new Track(road), 'field', 'dawn', looks(mem), []); this.view.at = this.x; const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 226, w.title, lang === 'zh' ? 124 : lang === 'ja' ? 108 : 116, { font: 'title', color: '#17323e', fit: 1160 }), l = p.text(0, 126, w.line, 30, { color: '#ffffff', fit: 1000 }); void t; p.plate(0, 126, l.width + 50, 56, 'glass');
    p.button(400, -84, 400, 112, 'main', () => ctx.goto(!begun ? 'play' : n >= 0 ? 'play' : 'roads', { road: Math.max(0, n) }), begun ? w.go : w.start, 42); p.button(296, -206, 192, 84, 'side', () => ctx.goto('roads'), w.roads, 28); p.button(504, -206, 192, 84, 'side', () => ctx.goto('yard'), w.yard, 28); p.button(400, -302, 400, 76, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 28);
  }
  update(dt: number): void { this.x += 26 * dt; if (this.x > 20000) this.x = 260; this.view.at = this.x; this.view.update(dt, [{ x: this.x, v: 6, on: false }]); (this.over ?? this.panel).update(dt); }
}
/** Twelve signs along one winding road. */
export class Roads {
  private panel: Panel;
  private over: Panel | null = null;
  constructor(ctx: Ctx, data?: { end?: boolean }) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), n = nextRoad(mem), far = n < 0; prepare(ctx, ['hillside', 'board-open', 'board-won', 'board-shut', 'drop', 'tick', 'flag']); ctx.platform.mayLeave(true); ctx.audio.loop('morning', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'hillside', layer: -20 });
    const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(0, 312, w.roads, 50, { font: 'title', color: '#ffffff', fit: 520 });
    ROADS.forEach((r, i) => { const [x, y] = STOPS[i], ok = won(mem, i), open = isOpen(mem, i), k = i === n ? 1.12 : 1, a = p.picture(x, y + 40, ok ? 'board-won' : open ? 'board-open' : 'board-shut', 178 * k, 104 * k, 1), t = p.text(x, y + (ok ? 68 : 57), `${i + 1} ${w.names[i]}`, (ok ? 23 : 25) * k, { color: open ? '#ffffff' : '#dfe6e6', fit: 150 * k }), parts: Actor[] = [a, t]; if (ok) { parts.push(p.text(x, y + 44, w.best(mem.used[i]), 21, { color: '#ffe6a8', fit: 96 })); if (mem.qin[i]) { prepare(ctx, ['mark-qin']); parts.push(p.picture(x + 74, y + 84, 'mark-qin', 34, 54, 3)); } } if (open) p.spot(x, y + 46, 180 * k, 92 * k, () => ctx.goto('play', { road: i }), parts); void r; }); p.first = Math.max(0, n);
    p.button(-540, 308, 160, 72, 'side', () => ctx.goto('title'), w.home, 24); p.button(530, 308, 180, 72, canBuy(mem) ? 'warm' : 'side', () => ctx.goto('yard'), w.yard, 30);
    p.plate(-150, 226, 560, 62, 'glass'); p.text(-150, 226, w.qins(beaten(mem)), 26, { color: '#ffffff', fit: 520 }); if (far) p.button(340, 214, 420, 92, 'warm', () => ctx.goto('play', { far: true }), mem.stones.length ? `${w.far}\n${w.farBest((mem.stones[0].m / 1000).toFixed(1))}` : w.far, mem.stones.length ? 25 : 32); else { p.plate(340, 226, 380, 62, 'glass'); p.text(340, 226, w.farLock, 23, { color: '#c4d4d6', fit: 350 }); }
    if (data?.end) this.over = noteSheet(ctx, w.endTitle, w.endLine, () => { this.over = null; });
  }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
/** What is left of every litre goes into this barrel, and out of it into the truck. */
export class Yard {
  private ctx: Ctx;
  private panel: Panel;
  constructor(ctx: Ctx, at = -1) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], mem = memory(ctx), look = looks(mem); prepare(ctx, ['yard', 'barrel', 'wheel', 'light-on', 'light-off', 'tyres', 'nose', 'body', 'drop', 'tick', look]); ctx.platform.mayLeave(true); ctx.world.spawn({ x: 0, y: 0, image: 'yard', layer: -20 });
    // The string of lamps from the shed to the pole.
    for (let i = 0; i < LAMPS; i++) { const u = i / (LAMPS - 1), x = -30 + u * 640, y = 262 - Math.sin(u * Math.PI) * 58; if (i) { const v = (i - 0.5) / (LAMPS - 1), a = ctx.world.spawn({ x: -30 + v * 640, y: 264 - Math.sin(v * Math.PI) * 58 + 22, shape: { kind: 'rect', width: 60, height: 3, color: '#22282c' }, layer: -13 }); a.angle = (Math.atan2(-Math.cos(v * Math.PI) * 58 * Math.PI, 640) * 180) / Math.PI; } ctx.world.spawn({ x, y, image: i < mem.lamps ? 'light-on' : 'light-off', layer: -12 }); }
    const X = 270, Y = 10, s = 1.7; ctx.world.spawn({ x: X, y: Y, image: look, size: { width: 240 * s, height: 116 * s }, layer: -8 }); for (const dx of [-74, 72]) ctx.world.spawn({ x: X + dx * s, y: Y - 42 * s, image: 'wheel', size: { width: 44 * s, height: 44 * s }, layer: -7 }); ctx.world.spawn({ x: -150, y: -10, image: 'barrel', size: { width: 170, height: 210 }, layer: -6 });
    const p = (this.panel = new Panel(ctx, 40, 0.15)); p.button(-540, 308, 160, 72, 'side', () => ctx.goto('roads'), w.roads, 24); p.text(-150, 312, w.yard, 46, { font: 'title', color: '#ffffff', fit: 360 }); const b = p.text(-330, -128, w.barrel(mem.barrel), 32, { color: '#ffffff', fit: 460 }); p.plate(-330, -128, b.width + 50, 60, 'glass');
    if (Object.values(mem.kit).some((v) => v)) p.button(430, -128, 330, 62, 'side', () => { mem.plain = !mem.plain; keep(ctx); ctx.goto('yard', { at: 1 }); }, mem.plain ? w.plain : w.plainOn, 25);
    (['tyres', 'nose', 'body'] as Part[]).forEach((n, i) => { const x = -414 + i * 414, y = -258, cost = price(mem, n), steps = n === 'body' ? 3 : 4, can = cost !== null && cost <= mem.barrel; p.plate(x, y, 398, 178, 'sheet'); p.picture(x - 130, y + 14, n, 112, 100); p.text(x + 58, y + 62, w.parts[n][0], 29, { color: PAL.ink, fit: 250 }); p.text(x + 58, y + 26, w.parts[n][1], 23, { color: '#45595f', fit: 260 }); for (let k = 0; k < steps; k++) p.keep(ctx.world.spawn({ x: x - 160 + k * 21, y: y - 60, shape: { kind: 'rect', width: 16, height: 16, color: k < mem.kit[n] ? '#d97f16' : '#c9d2d0', radius: 4 }, layer: 46 }));
      if (cost === null) { p.text(x + 58, y - 38, w.full, 28, { color: PAL.green, fit: 240 }); return; } const q = p.button(x + 58, y - 38, 240, 70, can ? 'warm' : 'side', () => { if (!can) { hear(ctx, 'tap', { rate: 0.6 }); return; } mem.barrel -= cost; mem.kit[n]++; mem.plain = false; keep(ctx); ctx.platform.event('upgrade', { part: n, level: mem.kit[n] }); ctx.goto('yard', { at: i, sound: 'coin' }); }, `${cost} ${w.ml}`, 28); if (!can) for (const a of q.parts) a.alpha = 0.7; });
    if (fitted(mem) && mem.lamps < LAMPS) { p.button(-400, 60, 280, 76, mem.barrel >= LAMP ? 'warm' : 'side', () => { if (mem.barrel < LAMP) { hear(ctx, 'tap', { rate: 0.6 }); return; } mem.barrel -= LAMP; mem.lamps++; keep(ctx); ctx.goto('yard', { at: 1, sound: 'lamp' }); }, `${w.lamps}  ${LAMP}`, 27); const a = p.text(-400, 142, w.lampLine, 24, { color: '#ffffff', width: 420 }); p.plate(-400, 142, a.width + 40, a.height + 22, 'glass'); } if (at >= 0) p.first = Math.min(at + 1, p.buttons.length - 1); p.back = () => ctx.goto('roads');
  }
  update(dt: number): void { this.panel.update(dt); void this.ctx; }
}

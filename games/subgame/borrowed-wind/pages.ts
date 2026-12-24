// Title, the map of four lands, the shed with parts and patterns.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { medals } from './play';
import { draw, RACES } from './races';
import { helpSheet } from './sheets-ui';
import { SKIES } from './skies';
import { hear } from './sounds';
import { GOOD, keep, memory, PARTS, price, PRICES, reached, SKINS, weekNumber } from './store';
import { Panel } from './ui';
import { View } from './view';
import { choose, Flight, FULL, PLAIN } from './wind';
import { TEXT, langOf } from './words';

/** Somebody is already on the way: a real flight goes on behind the letters. */
export class Title {
  private panel: Panel;
  private over: Panel | null = null;
  private view: View;
  private f: Flight;
  private want = 2;
  private next = 0;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], mem = memory(ctx), n = reached(mem), sky = draw(RACES[3], SKIES[3].seeds[0]); ctx.platform.mayLeave(true); ctx.audio.loop('open', { volume: 0.8 }); this.view = new View(ctx, sky, 0, mem.skin, false); this.f = new Flight(sky, FULL, 60); this.f.h = 0.9; this.f.x = 20; for (const [who, x, h] of [['mona', 45, 1.5], ['otto', -6, 0.6]] as [string, number, number][]) { const o = new Flight(sky, PLAIN, 60); o.x = x; o.h = h; this.pals.push(o); this.view.add(who, o, ''); } this.view.update(0, this.f, 0);
    const p = (this.panel = new Panel(ctx, 40, 0.2)); for (const [dx, dy, c] of [[5, -6, PAL.ink], [0, 0, PAL.cream]] as [number, number, string][]) p.text(130 + dx, 214 + dy, w.title, lang === 'zh' ? 190 : lang === 'ja' ? 130 : 112, { font: 'title', color: c, fit: 940 }, dx ? 4 : 5); const t = p.text(130, 92, w.line, 29, { color: PAL.cream, fit: 800 }); p.plate(130, 92, t.width + 50, 58, 'strip'); p.button(330, -40, 420, 116, 'main', () => (n < 16 ? ctx.goto('play', { race: n }) : ctx.goto('map')), n || Object.keys(mem.tries).length ? w.go : w.start, 44); p.button(222, -172, 200, 88, 'side', () => ctx.goto('map'), w.map, 30); p.button(438, -172, 200, 88, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 28);
  }
  private pals: Flight[] = [];
  update(dt: number): void { const f = this.f, d = Math.min(0.1, dt); if (f.t > this.next) { this.want = choose(f, 1); this.next = f.t + 2; if (f.x > 900) { f.x = 20; } } f.step(d, Math.min(this.want, 1.4)); this.pals.forEach((o, i) => { o.step(d, i ? 0.6 : 1.6); /* Never behind or in front of the red one: that is the player's own. */ o.x = i ? Math.max(f.x - 48, Math.min(f.x - 24, o.x)) : Math.max(f.x + 23, Math.min(f.x + 32, o.x)); }); this.view.update(d, f, 0); (this.over ?? this.panel).update(dt); }
}
export class Map {
  private panel: Panel;
  private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), n = reached(mem), en = langOf(ctx) === 'en'; prepare(ctx, ['map', 'done', 'medal', 'coin']); ctx.platform.mayLeave(true); ctx.audio.loop('open', { volume: 0.6 }); ctx.world.spawn({ x: 0, y: 0, image: 'map', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.button(-546, 312, 160, 70, 'side', () => ctx.goto('title'), w.home, 23); p.text(0, 314, w.map, 44, { color: PAL.cream }); p.picture(330, 312, 'medal', 48, 48); p.text(360, 312, `${medals(mem)}/16`, 28, { color: PAL.cream, align: 'left' }); p.picture(490, 312, 'coin', 44, 44); p.text(520, 312, String(mem.coins), 30, { color: PAL.cream, align: 'left' });
    [-458, -148, 170, 480].forEach((x, r) => { const head = p.text(x, 236, w.regions[r], 30, { color: PAL.cream, fit: 210 }); p.plate(x, 235, head.width + 44, 50, 'strip'); for (let k = 0; k < 4; k++) { const i = r * 4 + k, y = 152 - k * 98; if (i > n) { p.keep(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 13, color: '#1f2a4a50' }, layer: 42 })); continue; } const t = p.text(x - 116 + (mem.best[i] ? 0 : 0), y + (mem.best[i] ? 14 : 0), `${i + 1} ${w.names[i]}`, en ? 24 : 26, { color: PAL.ink, align: 'left', fit: 200 }), parts: Actor[] = [t, p.plate(x, y, 262, 88, i === n ? 'on' : 'side', 2)]; if (mem.best[i]) { parts.push(p.text(x - 116, y - 22, `${mem.best[i]} / ${SKIES[i].limit} ${w.sec}`, 21, { color: '#5a6480', align: 'left' })); parts.push(p.picture(x + 102, y, mem.best[i] <= SKIES[i].limit * GOOD ? 'medal' : 'done', 42, 42)); } p.spot(x, y, 262, 88, () => ctx.goto('play', { race: i }), parts); if (i === Math.min(n, 15)) p.first = p.buttons.length - 1; } });
    const by = -302; p.button(-300, by, 270, 84, 'side', () => ctx.goto('shed'), w.shed, 30); if (n >= 5) { const old = mem.weeks[weekNumber()]; p.button(0, by, 290, 84, old ? 'side' : 'on', () => ctx.goto('play', { week: true }), w.week + (old ? `  ${old} ${w.sec}` : ''), 28); } if (n >= 8) p.button(310, by, 290, 84, 'side', () => { const q = (this.over = new Panel(ctx, 80, 0.2)), shut = (): void => { q.close(); this.over = null; }; q.veil('#1f2a4a90'); q.plate(0, 0, 720, 480, 'sheet'); q.text(0, 178, w.calm, 44, { color: PAL.red }); q.text(0, 112, w.calmLine, 26, { color: PAL.ink, fit: 640 }); for (let k = 0; k < 4; k++) q.button(-160 + (k % 2) * 320, 26 - Math.floor(k / 2) * 98, 300, 84, mem.calm[k] ? 'side' : 'on', () => ctx.goto('play', { calm: k }), w.regions[k] + (mem.calm[k] ? `  ${mem.calm[k]} ${w.sec}` : ''), 28); q.button(0, -176, 260, 72, 'side', shut, w.close, 28); q.back = shut; }, w.calm, 28); p.back = () => ctx.goto('title');
  }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}
export class Shed {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], mem = memory(ctx), got = medals(mem); prepare(ctx, ['shed', 'coin', 'medal', 'part0', 'part1', 'part2', 'part3', ...SKINS.map((_, i) => `balloon-me${i}`)]); ctx.platform.mayLeave(true); ctx.audio.loop('open', { volume: 0.4 }); ctx.world.spawn({ x: 0, y: 0, image: 'shed', layer: -20 }); const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 312, w.shed, 44, { color: PAL.ink }); p.plate(0, 310, t.width + 60, 72, 'sheet'); p.button(-546, 310, 160, 72, 'side', () => ctx.goto('map'), w.map, 28); p.plate(520, 310, 190, 64, 'strip'); p.picture(462, 310, 'coin', 46, 46); p.text(494, 311, String(mem.coins), 32, { color: PAL.cream, align: 'left' });
    PARTS.forEach((k, i) => { const x = -462 + i * 308, y = 90, c = price(mem, k), can = c !== null && c <= mem.coins, parts: Actor[] = [p.plate(x, y, 288, 326, can ? 'on' : 'side', 2), p.picture(x, y + 88, `part${i}`, 132, 119), p.text(x, y + 6, w.parts[i], 30, { color: PAL.ink, fit: 260 }), p.text(x, y - 34, w.partLine[i], 23, { color: '#5a6480', fit: 264 })]; const most = PRICES[k].length; for (let q = 0; q < most; q++) parts.push(p.keep(ctx.world.spawn({ x: x + (q - (most - 1) / 2) * 34, y: y - 72, shape: { kind: 'circle', radius: 11, color: q < mem.gear[k] ? PAL.red : '#d8cba8' }, layer: 45 }))); if (c === null) p.text(x, y - 122, w.full, 27, { color: PAL.teal }); else { parts.push(p.picture(x - 40, y - 122, 'coin', 38, 38), p.text(x - 12, y - 121, String(c), 32, { color: can ? PAL.red : '#8a8578', align: 'left' })); } p.spot(x, y, 288, 326, () => { if (!can) return; mem.coins -= c; mem.gear[k]++; keep(ctx); hear(ctx, 'coin'); ctx.platform.event('buy', { part: k }); ctx.goto('shed'); }, parts); if (can) p.first = p.buttons.length - 1; });
    p.plate(0, -222, 1212, 236, 'side', 1); p.text(-580, -132, w.skins, 27, { color: PAL.ink, align: 'left' }); p.text(580, -132, w.medals(got), 25, { color: PAL.ink, align: 'right' }); SKINS.forEach((s, i) => { const x = -490 + i * 196, on = got >= s, a = p.picture(x, -230, `balloon-me${i}`, 100, 129), b = p.plate(x, -232, 172, 152, mem.skin === i ? 'on' : 'sky', 2); if (!on) { a.alpha = 0.25; p.text(x, -290, w.need(s), 22, { color: PAL.ink, fit: 150 }, 6); } p.spot(x, -232, 172, 152, () => { if (!on || mem.skin === i) return; mem.skin = i; keep(ctx); ctx.goto('shed'); }, [a, b]); }); p.back = () => ctx.goto('map');
  }
  update(dt: number): void { this.panel.update(dt); }
}

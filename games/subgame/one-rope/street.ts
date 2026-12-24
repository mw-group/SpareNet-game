// Tower Street at night: twelve houses are the twelve days, three windows in each. What the light opens stands below.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { DAYS } from './days';
import { hear } from './sounds';
import { coming, has, isOpen, keep, lights, memory, nextDay, type Gift } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Street {
  private panel: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  private ctx: Ctx;
  constructor(ctx: Ctx) {
    this.ctx = ctx; const w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.panel = new Panel(ctx, 10, 0.25)), next = nextDay(mem), names = DAYS.map((_, i) => `house${i}-${isOpen(mem, i) ? mem.windows[i] ?? 0 : 'shut'}`);
    prepare(ctx, ['paper', 'spark', ...names]); ctx.world.spawn({ x: 0, y: 0, image: 'paper', layer: -9 }); ctx.audio.loop('wind', { volume: 0.2 });
    p.button(-300, 584, 84, 78, 'side', () => ctx.goto('title'), '←', 40); p.text(30, 598, w.street, 52, { color: PAL.gold, font: 'title', fit: 480 }); p.text(30, 546, w.lights(lights(mem)), 30, { color: PAL.cream, fit: 480 });
    names.forEach((image, i) => {
      const col = i % 3, x = -222 + col * 222, y = 412 - Math.floor(i / 3) * 224, open = isOpen(mem, i), parts: Actor[] = [];
      if (i === next) { p.first = p.buttons.length; parts.push(p.plate(x, y - 14, 216, 218, 'main', 0)); }
      parts.push(p.picture(x, y + 12, image, 200, 188, 2)); const t = p.text(x, y - 98, `${i + 1} ${w.names[i]}`, 26, { color: open ? PAL.cream : '#9a88ad', fit: 200 }); parts.push(t);
      p.spot(x, y, 212, 216, () => { if (open) ctx.goto('play', { day: i }); else this.say(w.shut); }, parts);
    });
    const doors: [string, () => void][] = []; if (has(mem, 'free')) doors.push([w.free, () => ctx.goto('play', { kind: 'free' })]); if (has(mem, 'long')) doors.push([mem.long ? `${w.long} · ${mem.long}` : w.long, () => ctx.goto('play', { kind: 'long' })]);
    if (next < 0) p.first = p.buttons.length; doors.forEach(([t, fn], k) => p.button(doors.length > 1 ? -166 + k * 332 : 0, -490, 316, 88, 'calm', fn, t, 32));
    const c = coming(mem); if (c) { const t = p.text(0, doors.length ? -584 : -520, w.soon(c.left, w.gifts[c.gift][0]), 30, { color: PAL.gold, fit: 620 }); p.plate(0, t.y, t.width + 50, 62, 'strip'); }
    p.back = () => ctx.goto('title'); ctx.platform.mayLeave(true); this.tell(next < 0);
  }
  /** What the last windows have opened, one after another. */
  private tell(all: boolean): void {
    const { ctx } = this, mem = memory(ctx), w = TEXT[langOf(ctx)], g = (Object.keys(w.gifts) as Gift[]).find((k) => has(mem, k) && !mem.told.includes(k)), end = !g && all && !mem.told.includes('end'); if (!g && !end) return;
    mem.told.push(g ?? 'end'); keep(ctx); ctx.time.after(0.5, () => {
      hear(ctx, 'done', { volume: 0.6 }); prepare(ctx, ['window-on', 'tao-glad']); const p = (this.over = new Panel(ctx, 60, 0.4)), close = (): void => { p.close(); this.over = null; this.tell(all); }; p.veil('#1b1720a0'); p.plate(0, 0, 640, 660, 'sheet'); p.picture(0, 180, g ? 'window-on' : 'tao-glad', g ? 170 : 170, g ? 194 : 193); p.text(0, 32, g ? w.gifts[g][0] : w.endTitle, 50, { color: PAL.red, font: 'title', fit: 560 }); p.text(0, -84, g ? w.gifts[g][1] : w.endLine, 31, { color: PAL.ink, width: 540 });
      const go = g === 'free' || g === 'masters' ? 'free' : g === 'long' ? 'long' : null; if (go) { p.button(130, -238, 270, 92, 'main', () => ctx.goto('play', { kind: go }), w.start, 34); p.button(-145, -238, 250, 92, 'side', close, w.close, 32); } else p.button(0, -238, 320, 92, 'main', close, w.close, 36); p.back = close;
    });
  }
  private say(text: string): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 50, 0)), t = p.text(0, -400, text, 32, { color: PAL.ink, fit: 600 }); p.plate(0, -400, t.width + 60, 76, 'note'); this.ctx.time.after(2.2, () => { if (this.note === p) { p.close(); this.note = null; } }); }
  update(dt: number): void { (this.over ?? this.panel).update(dt); }
}

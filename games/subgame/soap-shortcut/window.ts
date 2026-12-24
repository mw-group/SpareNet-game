// The room with the great window: every finished film is one of its panes. It is the place to choose the next one, and
// when all eight windows are lit, to sit down and watch the light of a whole day go by.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LIGHTS, PAL, PANE, paneAt, prepare, small } from './art';
import { filmOf } from './film';
import { helpSheet } from './sheets-ui';
import { SHEETS } from './sheets';
import { hear } from './sounds';
import { allDone, gifts, isOpen, keep, lightOf, memory, nextSheet } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export class Room {
  private panel: Panel;
  private over: Panel | null = null;
  private note: Panel | null = null;
  private back: Actor;
  private day = false;
  private clock = 0;
  private ctx: Ctx;
  constructor(ctx: Ctx, data: { lit?: number }) {
    this.ctx = ctx;
    const w = TEXT[langOf(ctx)], mem = memory(ctx), p = (this.panel = new Panel(ctx, 10, 0.25)), lit = data.lit ?? -1, all = allDone(mem) === SHEETS.length, g = gifts(mem);
    if (lit >= 0) { mem.room = mem.lights[lit]; keep(ctx); }
    prepare(ctx, [`room${mem.room}`, 'pane-open', 'pane-shut', 'granny-calm', 'granny-glad', 'kid-calm', 'kid-glad', 'glow']);
    this.back = ctx.world.spawn({ x: 0, y: 0, image: `room${mem.room}`, size: { width: 1720, height: 968 }, layer: -9 });
    SHEETS.forEach((s, i) => {
      const { x, y } = paneAt(i), group = Math.floor(i / 3), open = isOpen(mem, group), way = mem.done[i], light = lightOf(mem, i);
      let image = open ? 'pane-open' : 'pane-shut';
      if (way) { image = `film-${i}-${light}-${way.join()}`; small(ctx, image, filmOf(s.nailed, way), light); }
      const parts = [p.picture(x, y, image, PANE.w, PANE.h, 1)];
      if (open && !way) parts.push(p.text(x, y, String(i + 1), 26, { color: '#6d8791', font: 'title' }));
      p.spot(x, y, PANE.w, PANE.h, () => { if (open) ctx.goto('play', { sheet: i }); else this.say(w.shutTwo); }, parts);
      if (way) for (const a of parts) { const late = group === lit ? 0.4 + (i % 3) * 0.35 : 0; if (late) { a.alpha = 0; ctx.time.after(late, () => { void a.tween({ alpha: 1 }, 0.9, 'out'); hear(ctx, 'bell', { volume: 0.4, rate: 1.4 + (i % 3) * 0.25 }); }); } }
      // Light that came through the pane lies on the floor.
      if (way) { const f = p.keep(ctx.world.spawn({ x: x * 1.18, y: (group < 4 ? -170 : -125), image: 'glow', size: { width: 92, height: 40 }, layer: -8 })); f.alpha = 0; const a = p.keep(ctx.world.spawn({ x: x * 1.18, y: (group < 4 ? -170 : -125), shape: { kind: 'circle', radius: 15, color: LIGHTS[light].film[(i % 3) + 1] }, layer: -8 })); a.scaleX = 2.2; a.scaleY = 0.7; a.alpha = 0; void a.tween({ alpha: 0.3 }, 1.6); void f.tween({ alpha: 0.35 }, 1.6); }
    });
    const next = nextSheet(mem, mem.last - 1);
    ctx.world.spawn({ x: -386, y: -186, image: lit >= 0 || all ? 'kid-glad' : 'kid-calm', layer: 2 }); ctx.world.spawn({ x: 384, y: -174, image: lit >= 0 || all ? 'granny-glad' : 'granny-calm', layer: 2 });
    p.first = p.buttons.length;
    if (all) p.button(0, -118, 300, 56, 'main', () => this.watch(), w.day, 22);
    else if (next >= 0) p.button(0, -118, 300, 56, 'main', () => ctx.goto('play', { sheet: next }), `${w.sheet(next + 1)}  ${SHEETS[next].name[langOf(ctx)]}`, 22);
    const free = p.button(0, -182, 300, 50, 'side', () => { if (g.board) ctx.goto('free'); else this.say(w.soon(w.free)); }, w.free, 20); if (!g.board) for (const a of free.parts) a.alpha = 0.6;
    p.button(-90, -240, 170, 44, 'side', () => ctx.goto('title'), w.home, 17);
    p.button(90, -240, 170, 44, 'side', () => { this.over = helpSheet(ctx, false, () => { this.over = null; }); }, w.help, 17);
    p.back = () => ctx.goto('title');
    if (all && !mem.told) { mem.told = true; keep(ctx); ctx.time.after(1.6, () => this.finale()); }
    else if (lit >= 0) { const more = lit + 1 < 8 ? w.group[lit + 1] : ''; ctx.time.after(1.7, () => this.say([`${w.group[lit]}`, more && isOpen(mem, lit + 1) ? `→ ${more}` : ''].filter(Boolean).join('  '))); }
  }
  private say(text: string): void { this.note?.close(); const p = (this.note = new Panel(this.ctx, 30, 0)), t = p.text(0, -52, text, 20, { color: '#fff6dc', fit: 640 }); p.plate(0, -52, t.width + 44, 40, 'glass'); this.ctx.time.after(3.2, () => { if (this.note === p) { p.close(); this.note = null; } }); }
  private finale(): void {
    const { ctx } = this, w = TEXT[langOf(ctx)], p = new Panel(ctx, 60, 0.4), close = (): void => { p.close(); this.over = null; };
    hear(ctx, 'done', { volume: 0.7 }); ctx.platform.event('game_over', { won: true });
    p.veil('#1a242c70'); p.plate(0, 0, 560, 290, 'sheet'); p.text(0, 90, w.allDone, 34, { color: PAL.coral, font: 'title', fit: 500 }); p.text(0, 22, w.allLine, 20, { color: PAL.ink, width: 480 });
    p.button(-130, -88, 230, 56, 'side', () => { close(); ctx.goto('free'); }, w.toFree, 20); p.button(130, -88, 230, 56, 'main', () => { close(); this.watch(); }, w.day, 20); p.first = 1; p.back = close; this.over = p;
  }
  /** Dawn, noon, dusk, rain, lamplight, moon, and dawn again. */
  private watch(): void { const { ctx } = this, w = TEXT[langOf(ctx)]; this.day = true; this.clock = 0; this.panel.open = false; for (const b of this.panel.buttons.slice(this.panel.first)) for (const a of b.parts) a.visible = false; this.panel.mark = -1; const p = new Panel(ctx, 40, 0.4); p.button(0, -240, 190, 44, 'side', () => { ctx.goto('window'); }, w.dayOff, 18); p.back = () => ctx.goto('window'); this.over = p; }
  update(dt: number): void {
    (this.over ?? this.panel).update(dt);
    if (!this.day || (this.clock -= dt) > 0) return;
    this.clock = 9; const { ctx } = this, mem = memory(ctx); mem.room = (mem.room + 1) % LIGHTS.length; prepare(ctx, [`room${mem.room}`]);
    const old = this.back, now = (this.back = ctx.world.spawn({ x: 0, y: 0, image: `room${mem.room}`, size: { width: 1720, height: 968 }, layer: -8.5 })); now.alpha = 0; void now.tween({ alpha: 1 }, 5).then(() => { old.kill(); now.layer = -9; });
    this.say(TEXT[langOf(ctx)].lights[mem.room]);
  }
}

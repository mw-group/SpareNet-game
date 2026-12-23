// The sheets around a game: how to play, settings, statistics and an own size. Each returns its panel; `done` is called
// when it is left.
import type { Ctx } from '../../../engine/api/core';
import { Panel } from './panel';
import { LIMIT, sane } from './rules';
import { PAL } from './skin';
import { hear } from './sounds';
import { clock, setSettings, settings, tallies, type Settings, type Tally } from './store';
import { TEXT, langOf, pick } from './words';

function sheet(ctx: Ctx, title: string, w: number, h: number, done: () => void): Panel {
  const p = new Panel(ctx, 60), leave = (): void => { hear(ctx, 'tap'); done(); };
  p.plate(0, 0, 3000, 1600, '#17100cf4');
  p.board(0, 0, w, h);
  p.text(0, h / 2 - 48, title, 34, PAL.ink, 'center', undefined, { font: 'title' });
  p.button(0, -h / 2 + 52, 220, 56, 'main', leave, TEXT[langOf(ctx)].back, 22);
  p.back = leave;
  return p;
}
export function helpPanel(ctx: Ctx, done: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = sheet(ctx, w.help, 780, 510, done);
  let y = 178;
  w.helpLines.forEach((line, i) => {
    const t = p.text(-282, 0, pick(ctx, line), 18, PAL.ink, 'left', 620);
    t.y = y - Math.max(38, t.height) / 2;
    p.picture(-322, t.y, ['n1', 'flag', 'n3', 'tile1', 'n2'][i], 38);
    y -= Math.max(38, t.height) + 16;
  });
  return p;
}
type Switch = 'pure' | 'ask' | 'left' | 'music';
export function settingsPanel(ctx: Ctx, done: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = sheet(ctx, w.settings, 540, 440, done);
  (['pure', 'ask', 'left', 'music'] as Switch[]).forEach((k, i) => {
    const y = 106 - i * 60;
    p.text(-212, y, { pure: w.pure, ask: w.ask, left: w.left, music: w.music }[k], 21, PAL.ink, 'left');
    toggle(ctx, p, 156, y, k);
  });
  p.first = 1;
  return p;
}
/** On or off; the word changes with a press and the setting is kept at once. */
export function toggle(ctx: Ctx, p: Panel, x: number, y: number, k: Switch): void {
  const w = TEXT[langOf(ctx)];
  let now = settings(ctx)[k];
  const b = p.button(x, y, 112, 48, 'slot', () => {
    now = !now;
    setSettings(ctx, { ...settings(ctx), [k]: now } satisfies Settings);
    if (k === 'music') ctx.audio.music(now ? 'quiet' : null, { volume: 0.3 });
    hear(ctx, 'tap'); paint();
  });
  const lit = p.board(x, y, 112, 48, 'lit', 3), on = p.light(x, y + 1, w.on, 20), off = p.text(x, y + 1, w.off, 20, PAL.dim);
  b.parts.push(lit, on, off);
  const paint = (): void => { lit.visible = on.visible = now; off.visible = !now; };
  paint();
}
export function statsPanel(ctx: Ctx, done: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = sheet(ctx, w.stats, 760, 480, done), all = tallies(ctx);
  const rows: [string, (r: Tally) => string][] = [
    [w.played, (r) => String(r.played)], [w.wins, (r) => String(r.won)], [w.share, (r) => (r.played ? Math.round((r.won / r.played) * 100) + '%' : '-')],
    [w.fastest, (r) => (r.best ? clock(r.best) : '-')], [w.average, (r) => (r.won ? clock(r.total / r.won) : '-')], [w.streak, (r) => String(r.streak)], [w.longest, (r) => String(r.longest)],
  ];
  all.forEach((r, i) => {
    const x = -20 + i * 155;
    p.text(x, 136, w.sizes[i], 21, PAL.teal);
    rows.forEach(([name, of], k) => { const y = 100 - k * 34; if (!i) p.text(-318, y, name, 19, PAL.dim, 'left'); p.text(x, y, of(r), 22, PAL.ink, 'center', undefined, { font: 'number' }); });
  });
  for (let k = 0; k < rows.length; k++) p.plate(0, 117 - k * 34, 640, 1.5, PAL.line, 0, 1);
  return p;
}
/**
 * Width, height and mines of an own board. `start` begins with it. The sheet is drawn anew after each step and handed
 * to `swap`; `spot` is where the frame of the keys stood.
 */
export function ownPanel(ctx: Ctx, start: () => void, done: () => void, swap: (p: Panel) => void, spot = -2): Panel {
  const w = TEXT[langOf(ctx)], { own } = settings(ctx), p = new Panel(ctx, 60), tap = (fn: () => void) => (): void => { hear(ctx, 'tap'); fn(); };
  p.plate(0, 0, 3000, 1600, '#17100cf4');
  p.board(0, 0, 580, 440); p.text(0, 172, w.sizes[3], 34, PAL.ink, 'center', undefined, { font: 'title' });
  const cells = own.w * own.h, share = LIMIT.share;
  const rows: ['w' | 'h' | 'mines', string, number, number, number][] = [['w', w.wide, LIMIT.w[0], LIMIT.w[1], 5], ['h', w.high, LIMIT.h[0], LIMIT.h[1], 5], ['mines', w.mines, Math.ceil(cells * share[0]), Math.floor(cells * share[1]), 10]];
  rows.forEach(([k, name, low, high, leap], i) => {
    const y = 98 - i * 62;
    p.text(-236, y, name, 21, PAL.dim, 'left');
    p.text(56, y, String(own[k]), 30, PAL.ink, 'center', undefined, { font: 'number' });
    ([[-104, -leap], [-36, -1], [148, 1], [216, leap]] as const).forEach(([x, d]) => {
      const b = p.button(x, y, 62, 50, 'side', tap(() => {
        // The share of mines stays the same when the board grows or shrinks.
        const to = { ...own, [k]: Math.max(low, Math.min(high, own[k] + d)) };
        if (k !== 'mines') to.mines = Math.round((to.w * to.h * own.mines) / cells);
        setSettings(ctx, { ...settings(ctx), own: sane(to) });
        const at = p.spot;
        p.close(); swap(ownPanel(ctx, start, done, swap, at));
      }), (d > 0 ? '+' : '-') + Math.abs(d), 20);
      if (d < 0 ? own[k] <= low : own[k] >= high) for (const a of b.parts) a.alpha = 0.4;
    });
  });
  p.button(-114, -150, 212, 58, 'side', tap(done), w.back, 22);
  p.button(114, -150, 212, 58, 'main', tap(start), w.start, 24);
  p.first = p.buttons.length - 1; p.back = tap(done);
  if (spot > -2) p.resume(spot);
  return p;
}

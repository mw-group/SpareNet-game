// Bluebreak, the panels: pause, the end of a stage, the end of the planes, the way in, how to play. And what is saved.

import type { Ctx } from '../../../engine/api/core';
import { Panel, type Stage } from './kit';
import { DUSK, INK } from './look';
import type { Flight } from './play';
import { PLANES, type Level, type Sim } from './sim';

/** `open`: the furthest stage reached. `medals`: 0 to 3 for each stage at each level. */
export interface Saved { open: number; level: Level; best: number; medals: Record<string, number> }
export const saved = (ctx: Ctx): Saved => ({ open: 1, level: 1, best: 0, medals: {}, ...ctx.save.get<Partial<Saved>>('sky', {}) });
const keep = (ctx: Ctx, more: Partial<Saved>): void => ctx.save.set('sky', { ...saved(ctx), ...more });

export function pausePanel(s: Stage, done: () => void, f: Flight): void {
  const p = new Panel(s, 620, s.say('paused'), 560);
  p.button(0, 136, 380, 100, s.say('resume'), 'orange', 'resume', () => { p.close(); done(); });
  p.button(0, 16, 380, 88, s.say('help'), 'blue', 'help', () => helpPanel(s, f.two));
  p.button(0, -92, 380, 88, s.say('again'), 'blue', 'again', () => s.ctx.goto('play', { ...f, from: 0 }));
  p.button(0, -200, 380, 88, s.say('toTitle'), 'navy', 'title', () => s.ctx.goto('title'));
}

/** The planes as they go into the next stage. Whoever has none left gets one. */
const crew = (sim: Sim): Flight['planes'] => sim.planes.map((p) => ({ lives: Math.max(1, p.lives), bottles: Math.max(p.bottles, 2), badge: p.badge, power: p.power, meter: p.meter }));

export function wonPanel(s: Stage, f: Flight, sim: Sim): void {
  const { ctx } = s, old = saved(ctx), key = f.level + '-' + f.stage, total = (f.total ?? 0) + sim.score, last = f.stage === 8;
  const medals = 1 + (sim.losses === 0 ? 1 : 0) + (sim.opened === 0 ? 1 : 0);
  keep(ctx, { open: Math.max(old.open, Math.min(8, f.stage + 1)), best: Math.max(old.best, total), medals: { ...old.medals, [key]: Math.max(old.medals[key] ?? 0, medals) } });
  ctx.platform.event('level_end', { stage: f.stage, level: f.level }); ctx.platform.rank.submit(total);
  const next = (): void => { if (last) ctx.goto('over', { ...f, total: total }); else ctx.goto('play', { stage: f.stage + 1, level: f.level, two: f.two, planes: crew(sim), total: total } satisfies Flight); };
  const p = new Panel(s, 820, s.say('name' + f.stage), 620);
  for (let i = 0; i < 3; i++) { const m = p.pic('medal', (i - 1) * 136, 262, 1.15); if (i >= medals) m.alpha = 0.16; }
  const lines: [string, string][] = [['score', String(total)], ['downed', String(sim.downed)], ['suns', String(sim.suns)], ['grazed', String(sim.grazes)], ['hits', String(sim.losses)]];
  lines.forEach(([k, v], i) => { p.text(-236, 142 - i * 54, s.say(k), 28, { align: 'left' }); p.sign(236, 142 - i * 54, v, 30, INK, 'right'); });
  p.button(0, -196, 400, 100, s.say(last ? 'ok' : 'next'), 'orange', 'next', next);
  p.button(-126, -318, 230, 84, s.say('again'), 'blue', 'again', () => ctx.goto('play', { ...f, from: 0 }));
  p.button(126, -318, 230, 84, s.say('toTitle'), 'navy', 'title', () => ctx.goto('title'));
}

export function overPanel(s: Stage, f: Flight, sim: Sim, mark: number): void {
  const { ctx } = s, total = (f.total ?? 0) + sim.score, end = sim.state === 'lost' && !!sim.boss;
  if (total > saved(ctx).best) keep(ctx, { best: total });
  ctx.platform.event('game_over', { stage: f.stage, level: f.level }); ctx.platform.rank.submit(total);
  // One goes on shortly before the place where the last plane was lost, with full hands.
  const from = end ? 1000 : sim.t > mark ? mark : 0;
  const p = new Panel(s, 700, s.say('over'), 600);
  p.text(0, 212, s.say('score'), 28); p.sign(0, 160, String(total), 50, INK);
  p.button(0, 40, 430, 100, s.say('carryon'), 'orange', 'next', () => ctx.goto('play', { stage: f.stage, level: f.level, two: f.two, from: from, planes: sim.planes.map((q) => ({ lives: PLANES[f.level], badge: q.badge, power: Math.max(3, q.power) })) } satisfies Flight));
  p.text(0, -34, s.say('carryhint'), 24, { color: DUSK });
  p.button(0, -124, 380, 88, s.say('again'), 'blue', 'again', () => ctx.goto('play', { stage: f.stage, level: f.level, two: f.two } satisfies Flight));
  p.button(0, -234, 380, 88, s.say('toTitle'), 'navy', 'title', () => ctx.goto('title'));
}

/** How hard, then off. */
export function levelPanel(s: Stage, stage: number, two: boolean): void {
  const p = new Panel(s, 780, s.say('level'), 620), old = saved(s.ctx).level;
  ([0, 1, 2] as Level[]).forEach((l) => {
    const y = 250 - l * 186;
    p.button(0, y, 420, 92, s.say('level' + l), l === old ? 'orange' : 'blue', 'level-' + l, () => { keep(s.ctx, { level: l }); s.ctx.platform.event('level_start', { stage: stage, level: l }); s.ctx.goto('play', { stage: stage, level: l, two: two } satisfies Flight); });
    p.text(0, y - 80, s.say('about' + l), 24, { width: 560 });
  });
  p.button(0, -318, 240, 80, s.say('back'), 'navy', 'back', () => p.close());
}

export function stagesPanel(s: Stage): void {
  const p = new Panel(s, 1120, s.say('stages'), 660), old = saved(s.ctx);
  for (let n = 1; n <= 8; n++) {
    const y = 420 - (n - 1) * 112, free = n <= old.open;
    const face = p.button(-46, y, 486, 94, free ? s.say('name' + n) : '?', free ? 'blue' : 'navy', 'stage-' + n, () => { if (free) levelPanel(s, n, false); });
    if (!free) for (const a of face) a.alpha = 0.45;
    const best = Math.max(0, ...[0, 1, 2].map((l) => old.medals[l + '-' + n] ?? 0));
    for (let i = 0; i < best; i++) p.pic('medal', 216 + i * 33, y, 0.46).layer += 2;
  }
  p.button(0, -484, 240, 80, s.say('back'), 'navy', 'back', () => p.close());
}

export function helpPanel(s: Stage, two = false): void {
  const p = new Panel(s, 1080, s.say('help'), 660), keys = s.ctx.input.device !== 'touch';
  const rows: [string, number, string][] = [['plane1', 0.95, keys ? 'help1Keys' : 'help1'], ['heart', 1, 'help2'], ['it-bomb', 1.3, keys ? 'help3Keys' : 'help3'], ['it-needle', 1.4, 'help4'], ['sun', 2.2, 'help5']];
  rows.forEach(([icon, k, key], i) => {
    const y = 386 - i * 148;
    if (icon === 'heart') { p.pic('plane1', -254, y, 0.95); p.add(s.dot(-254, y, 13, '#14456e', p.layer + 3), s.dot(-254, y, 8, '#ffffff', p.layer + 4)); } else p.pic(icon, -254, y, k);
    p.text(-180, y, s.say(key), 25, { align: 'left', width: 490 });
  });
  p.text(0, -350, s.say('helpTwo'), 22, { color: DUSK, width: 580 });
  if (two) p.pic('plane2', 254, 386, 0.7);
  p.button(0, -456, 280, 92, s.say('ok'), 'orange', 'ok', () => p.close());
}

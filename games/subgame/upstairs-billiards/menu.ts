// Upstairs Billiards, the settings and the choice of a match, on plates over the title or the table.

import type { Actor } from '../../../engine/api/core';
import type { Setup } from './match';
import type { Game } from './rules';
import { Panel, prefsOf, setPrefs, type Screen } from './kit';
import type { Puzzle } from './puzzles';
import { CLOTHS, CREAM, CUES, GOLD, PALE } from './look';

/** The regular at the bar, and how strong she plays, by `SKILLS` in brain.ts. */
export const GUEST = { name: 'ryo', skill: 2 };

export function settings(s: Screen, dress: (() => void) | null, done: () => void): Panel {
  const { ctx } = s, p = new Panel(s, 760, 560, s.say('settings'));
  const row = (y: number, name: string, value: () => string, by: (d: number) => void): void => {
    p.left(-308, y, s.say(name), 26, CREAM);
    const now = p.sign(166, y, value(), 26, GOLD);
    const tap = (d: number) => (): void => { by(d); now.setText(value()); dress?.(); };
    p.button(32, y, 74, 62, '–', 'green', name + '-less', tap(-1));
    p.button(300, y, 74, 62, '+', 'green', name + '-more', tap(1));
  };
  const round = (key: 'guide' | 'cloth' | 'cue', n: number) => (d: number): void => setPrefs(ctx, { [key]: (prefsOf(ctx)[key] + d + n) % n });
  row(116, 'turnSpeed', () => prefsOf(ctx).turn.toFixed(1), (d) => setPrefs(ctx, { turn: Math.round(Math.max(0.3, Math.min(3, prefsOf(ctx).turn + d * 0.1)) * 10) / 10 }));
  row(42, 'guide', () => s.say('guide' + prefsOf(ctx).guide), round('guide', 3));
  row(-32, 'cloth', () => s.say('cloth' + prefsOf(ctx).cloth), round('cloth', CLOTHS.length));
  row(-106, 'cue', () => s.say('cue' + prefsOf(ctx).cue), round('cue', CUES.length));
  p.button(0, -202, 260, 76, s.say('back'), 'gold', 'back', () => { p.close(); done(); });
  return p;
}

export interface Choice { game: Game; race: number }
/** Two switches that every kind of match has: which game, and how many frames to win. */
export function rules(s: Screen, p: Panel, x: number, y: number, now: Choice, changed: () => void = () => undefined): void {
  const marks: [Actor, () => boolean][] = [];
  const draw = (): void => { for (const [a, on] of marks) a.visible = on(); };
  const option = (ox: number, oy: number, w: number, label: string, tag: string, on: () => boolean, pick: () => void): void => {
    const mark = s.box(ox, oy, w + 8, 76, GOLD, 90, 30);
    p.parts.push(mark);
    marks.push([mark, on]);
    p.button(ox, oy, w, 68, label, 'green', tag, () => { pick(); draw(); changed(); });
  };
  (['eight', 'nine'] as const).forEach((g, i) => option(x - 96 + i * 192, y, 180, s.say(g), g, () => now.game === g, () => { now.game = g; }));
  p.text(x, y - 66, s.say('frames'), 21, PALE);
  [1, 2, 3, 5].forEach((n, i) => option(x - 144 + i * 96, y - 122, 84, String(n), 'race' + n, () => now.race === n, () => { now.race = n; }));
  draw();
}

/** A match with the guest at the bar. */
export function guest(s: Screen, go: (c: Choice) => void, done: () => void): Panel {
  const p = new Panel(s, 940, 520, s.say('solo')), now = s.ctx.save.get<Choice>('choice', { game: 'eight', race: 2 }), beaten = s.ctx.save.get<number[]>('beaten', []);
  p.pic('face-' + GUEST.name, -250, 82, 1.1);
  if (beaten[GUEST.skill]) p.pic('trophy', -168, 40, 0.32);
  p.sign(-250, -14, s.say(GUEST.name), 32, CREAM);
  p.text(-250, -52, s.say(GUEST.name + 'Text'), 20, PALE, 340);
  rules(s, p, 180, 90, now);
  p.button(-130, -170, 230, 76, s.say('back'), 'green', 'back', () => { p.close(); done(); });
  p.button(130, -170, 230, 76, s.say('start'), 'red', 'start', () => { s.ctx.save.set('choice', now); go(now); });
  return p;
}
export function two(s: Screen, go: (c: Choice) => void, done: () => void): Panel {
  const p = new Panel(s, 640, 520, s.say('duo')), now = s.ctx.save.get<Choice>('choice', { game: 'eight', race: 2 });
  rules(s, p, 0, 90, now);
  p.button(-130, -170, 230, 76, s.say('back'), 'green', 'back', () => { p.close(); done(); });
  p.button(130, -170, 230, 76, s.say('start'), 'red', 'start', () => { s.ctx.save.set('choice', now); go(now); });
  return p;
}

let coming = false;
/** Fetches a trick shot from the platform and goes to the table with it. */
export async function openPuzzle(s: Screen, i: number): Promise<void> {
  if (coming) return;
  coming = true;
  try {
    const trick = await s.ctx.content.get<Puzzle>('puzzles', i);
    s.ctx.goto('play', { mode: 'puzzle', game: 'free', race: 1, skill: 0, seed: 1, names: [s.say('puzzle'), ''], faces: ['face-you', 'face-guest'], me: 0, puzzle: i, trick: trick } satisfies Setup);
  } finally { coming = false; }
}
/** All trick shots with the stars won. Three more than those done are open. */
export function puzzles(s: Screen, done: () => void): Panel {
  const p = new Panel(s, 1140, 690, s.say('puzzle')), c = s.ctx.content, all = c.count('puzzles');
  let sum = 0;
  for (let i = 0; i < all; i++) {
    const x = -450 + (i % 10) * 100, y = 140 - Math.floor(i / 10) * 122, n = c.best('puzzles', i), open = c.open('puzzles', i);
    sum += n;
    p.button(x, y, 88, 74, String(i + 1), n ? 'gold' : open ? 'red' : 'green', 'puzzle-' + (i + 1), () => { if (open) void openPuzzle(s, i); });
    if (!open) p.parts[p.parts.length - 1].alpha = 0.4;
    for (let k = 0; k < 3; k++) if (open) p.pic(k < n ? 'star' : 'star-off', x - 24 + k * 24, y - 52, 0.55);
  }
  p.sign(-300, -262, sum + ' / ' + all * 3, 28, GOLD);
  p.pic('star', -390, -260, 0.9);
  p.button(300, -262, 230, 68, s.say('back'), 'green', 'back', () => { p.close(); done(); });
  return p;
}

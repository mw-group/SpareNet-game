// Market Kickabout, the notice boards over the title: choosing the stalls and the strength, how to play.

import { Panel, type Screen } from './kit';
import type { Mode, Setup } from './link';
import { CREAM, DUST, INK, RED, STALLS, type Stall } from './look';
import type { Team } from './rules';

export interface Choice { mine: Stall; theirs: Stall; skill: number }
export const choiceOf = (s: Screen): Choice => { const c = { mine: 'fish', theirs: 'flowers', skill: 0, ...s.ctx.save.get<Partial<Choice>>('choice', {}) } as Choice; if (c.mine === c.theirs) c.theirs = STALLS.find((n) => n !== c.mine)!; return c; };

/** Four badges in a row, one of them chosen. Taking the other team's stall changes the two about. */
export function stalls(s: Screen, p: Panel, x: number, y: number, name: string, tag: string, now: () => Stall, pick: (n: Stall) => void): () => void {
  p.text(x, y + 78, s.say(name), 22, DUST);
  const cups = s.ctx.save.get<Stall[]>('cups', []);
  const marks = STALLS.map((n, i) => {
    const px = x - 159 + i * 106, mark = chosen(s, p, px, y, 100, 100);
    const plate = p.button(px, y, 88, 88, '', 'wood', tag + n, () => pick(n), 'badge-' + n), word = p.text(px, y - 66, s.say(n), 19, INK);
    if (name === 'mine' && cups.includes(n)) p.pic('cup', px + 36, y + 34, 0.2);
    return { n: n, on: (v: boolean): void => { mark(v); plate.alpha = v ? 1 : 0.62; word.alpha = v ? 1 : 0.6; } };
  });
  const draw = (): void => { for (const m of marks) m.on(m.n === now()); };
  draw();
  return draw;
}
/** The mark of what is chosen: a strong red plate around it, while the others stay pale. */
function chosen(s: Screen, p: Panel, x: number, y: number, w: number, h: number): (on: boolean) => void {
  const all = [s.box(x, y, w + 14, h + 14, CREAM, 90, 20), s.box(x, y, w + 8, h + 8, RED, 91, 18)];
  p.parts.push(...all);
  return (on) => { for (const a of all) a.visible = on; };
}
export function strength(s: Screen, p: Panel, x: number, y: number, now: () => number, pick: (n: number) => void): () => void {
  p.text(x, y + 60, s.say('level'), 22, DUST);
  const marks = [0, 1, 2].map((i) => { const px = x - 190 + i * 190, mark = chosen(s, p, px, y, 170, 60), plate = p.button(px, y, 168, 58, s.say('skill' + i), 'wood', 'skill' + i, () => pick(i)); return (v: boolean): void => { mark(v); plate.alpha = v ? 1 : 0.62; }; });
  const draw = (): void => marks.forEach((m, i) => m(i === now()));
  draw();
  return draw;
}

/** Before a match at this device. */
export function before(s: Screen, mode: Mode, done: () => void): Panel {
  const c = choiceOf(s), cup = mode === 'cup', duo = mode === 'duo', shut = (): void => { p.close(); done(); };
  const p: Panel = new Panel(s, 1040, cup ? 480 : 640, s.say(mode), () => shut());
  const draws: (() => void)[] = [], draw = (): void => draws.forEach((f) => f());
  const set = (key: 'mine' | 'theirs') => (n: Stall): void => { const o = key === 'mine' ? 'theirs' : 'mine'; if (c[o] === n) c[o] = c[key]; c[key] = n; draw(); };
  if (cup) draws.push(stalls(s, p, 0, 26, 'mine', 'mine-', () => c.mine, set('mine')));
  else {
    draws.push(stalls(s, p, -236, 78, duo ? 'left' : 'mine', 'mine-', () => c.mine, set('mine')));
    draws.push(stalls(s, p, 236, 78, duo ? 'right' : 'theirs', 'theirs-', () => c.theirs, set('theirs')));
  }
  if (duo) p.text(0, -106, s.say('hintDuo'), 20, INK, 860);
  else if (cup) p.text(0, -92, s.say('cupText'), 21, INK, 800);
  else draws.push(strength(s, p, 0, -116, () => c.skill, (n) => { c.skill = n; draw(); }));
  const y = cup ? -164 : -226;
  p.button(-150, y, 230, 76, s.say('back'), 'wood', 'back', shut);
  p.button(150, y, 260, 82, s.say('start'), 'red', 'start', () => {
    s.ctx.save.set('choice', c);
    const seed = s.ctx.random.int(1, 2e9), foes = s.ctx.random.shuffle(STALLS.filter((n) => n !== c.mine));
    s.ctx.goto('play', make(mode, c.mine, cup ? foes[0] : c.theirs, cup ? 0 : c.skill, seed, cup ? { night: 0, foes: foes } : {}));
  });
  return p;
}
export function make(mode: Mode, mine: Stall, theirs: Stall, skill: number, seed: number, more: Partial<Setup> = {}): Setup {
  const people: Team[] = mode === 'duo' ? [0, 1] : mode === 'pair' ? [0, 0] : [0];
  // Team mates are never worse than usual, or an evening is lost by others.
  return { mode: mode, stalls: [mine, theirs], people: people, skill: mode === 'duo' ? [1, 1] : [Math.max(1, skill), skill], seed: seed, ...more };
}

export function help(s: Screen, done: () => void): Panel {
  const shut = (): void => { p.close(); done(); };
  const p: Panel = new Panel(s, 1080, 660, s.say('help'), () => shut());
  (['do-pass', 'do-shoot', 'do-run'] as const).forEach((n, i) => {
    const y = 158 - i * 104;
    p.pic(n, -420, y, 0.84);
    p.left(-350, y + 20, s.say('help' + (i + 1)), 26, RED, 240);
    p.left(-350, y - 18, s.say('help' + (i + 1) + 'Text'), 19, INK, 780);
  });
  p.text(0, -128, s.say('help4'), 19, INK, 900);
  p.text(0, -166, s.say('hintKeys'), 19, DUST, 960);
  p.text(0, -194, s.say('hintPad'), 19, DUST, 960);
  p.button(0, -250, 230, 70, s.say('back'), 'wood', 'back', shut);
  return p;
}

// Seven Keys Till Dawn, the sheets of paper: the house book with its three parts, the letters of the old porter, the
// question what to do, and what is written about a lost thing.

import { L, Panel, type Screen } from './kit';
import { BROWN, CREAM, INK, W } from './look';
import { GUESTS, HOURLY, ORDER, RULES } from './story';
import type { Line } from './words';


/** The house book. `hour` says which rules already stand in it. */
export function book(s: Screen, hour: number, page: 'rules' | 'order' | 'guests', done: () => void): Panel {
  const p = new Panel(s, 1120, 680, '', 'paper');
  const turn = (to: 'rules' | 'order' | 'guests') => (): void => { p.close(); book.now = book(s, hour, to, done); };
  (['order', 'rules', 'guests'] as const).forEach((name, i) => p.button(-330 + i * 270, 268, 250, 66, s.say('t_' + name), name === page ? 'rose' : 'green', 't-' + name, turn(name)));
  p.button(432, 268, 170, 66, s.say('close'), 'cream', 'back', () => { p.close(); done(); });
  const size = (page === 'order' ? 22 : 19) + (s.lang === 'en' ? 0 : 1);
  /** Paragraphs one under the other. */
  const list = (lines: { head?: string; text: Line }[], gap: number): void => {
    let y = 212;
    for (const l of lines) {
      if (l.head) { p.left(-490, y - 12, l.head, 21, BROWN, 960); y -= 28; }
      const a = p.left(-490, 0, s.pick(l.text), size, INK, 980);
      a.y = y - a.height / 2; y -= a.height + gap;
    }
  };
  if (page === 'order') list(ORDER.map((text) => ({ text: text })), 26);
  else if (page === 'rules') { const known = Object.values(RULES).filter((r) => r.from <= hour); list(known.length ? known.map((r) => ({ text: r.rule })) : [{ text: ['Nothing is written here yet.', 'まだ何も書かれていない。', '这里还没有写什么。'] }], known.length > 6 ? 14 : 22); }
  else list(GUESTS.map((g, i) => ({ head: `${s.say('room', i + 1)}　${s.pick(g.name)}`, text: g.who })), 11);
  book.now = p;
  return p;
}
/** The sheet that lies open; it changes when one turns to another part. */
book.now = null as Panel | null;

/** What Matthias wrote for this hour, with the rules that are new. */
export function letter(s: Screen, hour: number, done: () => void): Panel {
  const fresh = Object.values(RULES).filter((r) => r.from === hour), p = new Panel(s, 940, 640, '', 'paper', hour ? 0.86 : 0.7);
  const a = p.left(-390, 0, s.pick(HOURLY[hour]), s.lang === 'en' ? 23 : 24, INK, 780);
  // The sheet is written from the middle outwards.
  const parts = [a];
  let y = 268 - a.height / 2;
  a.y = y; y -= a.height / 2 + 26;
  if (fresh.length) {
    parts.push(p.sign(0, y - 10, s.say('newRule'), 25, BROWN)); y -= 40;
    for (const r of fresh) { const t = p.left(-390, 0, s.pick(r.rule), s.lang === 'en' ? 20 : 21, INK, 780); t.y = y - t.height / 2; y -= t.height + 16; parts.push(t); }
  }
  const spare = Math.max(0, (y + 200) / 2);
  for (const q of parts) q.y -= spare;
  p.button(0, -252, 280, 72, s.say('close'), 'green', 'close', () => { p.close(); done(); });
  return p;
}

/** Something about one of the seven things: its picture, a heading and a few words. */
export function thing(s: Screen, picture: string, head: string, text: string, done: () => void): Panel {
  const p = new Panel(s, 760, 430, '', 'paper', 0.45);
  p.pic(picture, -272, 40, 1.5);
  p.sign(84, 138, head, 30, BROWN);
  p.text(84, 24, text, s.lang === 'en' ? 22 : 23, INK, 470);
  p.button(0, -142, 260, 70, s.say('close'), 'green', 'close', () => { p.close(); done(); });
  return p;
}

/** What to do: three answers in mixed order. `look` opens the house book and comes back. */
export function question(s: Screen, kind: string, mix: number, look: () => void, done: (good: boolean) => void): Panel {
  const r = RULES[kind], p = new Panel(s, 860, 560, '', 'panel', 0.3);
  p.text(0, 176, s.pick(r.ask), s.lang === 'en' ? 25 : 26, CREAM, 720);
  const order = [[0, 1, 2], [1, 0, 2], [2, 1, 0], [1, 2, 0], [2, 0, 1], [0, 2, 1]][mix % 6];
  order.forEach((n, i) => p.button(0, 72 - i * 92, 620, 78, s.pick(r.answers[n]), 'green', 'answer' + n, () => { p.close(); done(n === 0); }));
  p.button(0, -212, 300, 64, s.say('book'), 'cream', 'look', () => { p.close(); look(); });
  return p;
}
/** How wide the dark goes when an hour passes. */
export const veil = (s: Screen): ReturnType<Screen['box']> => { const b = s.box(0, 0, W, 720, '#05060a', L.shade - 1); b.alpha = 0; return b; };

// Seven Keys Till Dawn, the sheets of paper: the house book with its four parts, the letters of the old porter, the
// question what to do, and what is written about a lost thing.

import { L, Panel, type Screen } from './kit';
import { BROWN, CREAM, INK, W } from './look';
import { GUESTS, NIGHT, ORDER, RULES } from './story';
import { WORDS, type Line } from './words';

import { MAPS, ROOMS, STOREY } from './plan';
import { PLACES } from './words';

type Page = 'rules' | 'order' | 'guests' | 'plan';
/** The three storeys as a drawing, with the place where one stands. */
function drawing(s: Screen, p: Panel): void {
  const flat = (x: number, y: number, w: number, h: number, color: string, round = 0): void => { p.parts.push(s.box(x, y, w, h, color, L.panel + 1, round)); };
  MAPS.forEach((map, n) => {
    // The upper storeys on the left, one above the other, the ground floor on the right.
    const k = n ? 21 : 20, left = n ? -500 - 2 * k : 5, floor = n === 2 ? -30 - 3 * k : n === 1 ? -290 - 3 * k : -112;
    p.sign(n ? -500 + 11 * k : 265, n === 1 ? -53 : 207, s.pick(PLACES['storey' + n]), 22, BROWN);
    for (const c of new Set(map.join('').replace(/\./g, ''))) {
      let x0 = 99, x1 = 0, z0 = 99, z1 = 0;
      map.forEach((row, i) => [...row].forEach((q, x) => { if (q === c) { const z = map.length - 1 - i; x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); z0 = Math.min(z0, z); z1 = Math.max(z1, z + 1); } }));
      const x = left + ((x0 + x1) / 2) * k, y = floor + ((z0 + z1) / 2) * k, w = (x1 - x0) * k, h = (z1 - z0) * k, r = ROOMS[c], guest = /^\d$/.test(c), way = /^(hall|alcove)/.test(r.name);
      flat(x, y, w + 2, h + 2, BROWN); flat(x, y, w - 2, h - 2, way ? '#d9c3a0' : r.name === 'lift' ? '#c9a86a' : guest ? '#efe2c4' : '#e6d5b0');
      if (way) continue;
      const small = r.name === 'cloak' || r.name === 'office';
      p.text(x, small ? y + h / 2 + 15 : y, guest ? c : s.pick(r.name === 'lift' ? WORDS.lift : PLACES[r.name]), guest ? 34 : r.name === 'lift' ? 16 : small ? 17 : 21, INK, small ? 150 : Math.max(w - 6, 44));
    }
    const at = book.at, inside = Math.floor(at.x / STOREY) === n;
    if (inside) { flat(left + (at.x - n * STOREY) * k, floor + at.z * k, 20, 20, CREAM, 10); flat(left + (at.x - n * STOREY) * k, floor + at.z * k, 15, 15, '#b8433f', 7); }
  });
  flat(178, -170, 20, 20, CREAM, 10); flat(178, -170, 15, 15, '#b8433f', 7); p.left(200, -170, s.say('here'), 20, INK, 260);
}

/** The house book. `hour` says which rules already stand in it. */
export function book(s: Screen, hour: number, page: Page, done: () => void): Panel {
  const p = new Panel(s, 1120, 680, '', 'paper');
  const turn = (to: Page) => (): void => { p.close(); book.now = book(s, hour, to, done); };
  (['order', 'rules', 'guests', 'plan'] as const).forEach((name, i) => p.button(-420 + i * 216, 268, 206, 66, s.say('t_' + name), name === page ? 'rose' : 'green', 't-' + name, turn(name)));
  p.button(452, 268, 150, 66, s.say('close'), 'cream', 'back', () => { p.close(); done(); });
  const size = (page === 'order' ? 22 : page === 'rules' ? 21 : 19) + (s.lang === 'en' ? 0 : 1);
  /** Paragraphs one under the other. */
  const list = (lines: { head?: string; text: Line }[], gap: number): void => {
    let y = 212;
    for (const l of lines) {
      if (l.head) { p.left(-490, y - 12, l.head, 21, BROWN, 960); y -= 28; }
      const a = p.left(-490, 0, s.pick(l.text), size, INK, 980);
      a.y = y - a.height / 2; y -= a.height + gap;
    }
  };
  if (page === 'plan') drawing(s, p);
  else if (page === 'order') list(ORDER.map((text) => ({ text: text })), 26);
  else if (page === 'rules') { const known = Object.values(RULES).filter((r) => r.from <= hour); list(known.length ? known.map((r) => ({ text: r.rule })) : [{ text: ['Nothing is written here yet.', 'まだ何も書かれていない。', '这里还没有写什么。'] }], known.length > 6 ? 14 : 22); }
  else list(GUESTS.map((g, i) => ({ head: `${s.say('room', i + 1)}　${s.pick(g.name)}`, text: g.who })), 11);
  book.now = p;
  return p;
}
/** The sheet that lies open; it changes when one turns to another part. */
book.now = null as Panel | null;
/** Where the porter stands, for the plan. */
book.at = { x: 0, z: 0 };

/** What Matthias wrote for this hour, with the rules that are new, in letters as large as the sheet allows. */
export function letter(s: Screen, hour: number, done: () => void): Panel {
  const fresh = Object.values(RULES).filter((r) => r.from === hour), p = new Panel(s, 940, 640, '', 'paper', hour ? 0.86 : 0.7);
  for (let size = 31; ; size -= 2) {
    const parts = [p.left(-400, 0, s.pick(NIGHT[hour].letter), size, INK, 800)], gaps = [26];
    if (fresh.length) { parts.push(p.sign(0, 0, s.say('newRule'), 27, BROWN)); gaps.push(12); }
    for (const r of fresh) { parts.push(p.left(-400, 0, s.pick(r.rule), size - 3, INK, 800)); gaps.push(14); }
    const high = parts.reduce((n, a, i) => n + a.height + (i ? gaps[i - 1] : 0), 0);
    if (high > 450 && size > 19) { for (const a of parts) a.kill(); p.parts = p.parts.filter((a) => a.alive); continue; }
    let y = 52 + high / 2;
    parts.forEach((a, i) => { a.y = y - a.height / 2; y -= a.height + gaps[i]; });
    break;
  }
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

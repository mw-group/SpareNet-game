// The eight streams. Each is a row of pieces of 40 metres; build() puts the things of every piece in place.
//
//   first letter    =  straight      <  bends to the left      >  bends to the right     (twice: a sharp bend)
//   what is there   -  nothing       r  stones                 l  lily pads              d  a duck
//                   w  white water   o  a sunny spot           f  a small fall           n  narrow, one stone
import type { Bar, Mark, Nature, Stream } from './rules';

export const STREAMS: { row: string; skill: number }[] = [
  { row: '=- =o >r =- <w =o >- =r <l =o >> =w =- <r =o =-', skill: 0 },
  { row: '=- <r >l =w =o <<- =r >w =d =o <- >r =w =o =l =-', skill: 0.1 },
  { row: '=- =f >r <l =o =f >>w =r <o =f =l >r =w =o =f =-', skill: 0.2 },
  { row: '=- >d <d =w =n >o =r <<l =w =o =n >r <d =w =o =r =-', skill: 0.3 },
  { row: '=- <w >w =o =r =f <<r >>l =w =o =n =f <d >r =w =o =-', skill: 0.4 },
  { row: '=- >>r <<r =w =o =l =f >n <w =d =o =r >>l =f =w <o =r =-', skill: 0.5 },
  { row: '=- =n <r >r =w =f =o <<d =l >>w =r =o =f =n <w >l =o =r =-', skill: 0.65 },
  { row: '=- <<w >>w =f =r =o =n <d >>r <<l =f =w =o =r =d >w =f =n =o =r =-', skill: 0.85 },
];
const PIECE = 40;

/** What each rival is like; `skill` 0 to 1 makes all of them better. */
export function rivals(skill: number): Nature[] {
  const k = 1 - skill;
  return [
    // Blue: neat, a little timid.
    { pause: 0.22 + k * 0.3, ahead: 13 + skill * 4, sloppy: 0.5 + k * 1.2, current: 0.8, sun: 1, white: -0.3, care: 1.2, slip: 9 + skill * 13 },
    // Yellow: always in the fast water, soaked, runs into things.
    { pause: 0.3 + k * 0.3, ahead: 10 + skill * 4, sloppy: 0.8 + k * 1.2, current: 1.3, sun: 0.35, white: 1.6, care: 0.75, slip: 6 + skill * 9 },
    // Green: dreams a lot, loves the sun.
    { pause: 0.35 + k * 0.4, ahead: 11 + skill * 4, sloppy: 0.8 + k * 1.4, current: 0.7, sun: 2, white: -0.2, care: 1, slip: 5 + skill * 8 },
  ];
}

export function build(level: number): Stream {
  const t: Stream = { marks: [], finish: 0, bars: [], spots: [], falls: [] };
  let seed = level * 9176 + 77;
  const next = (): number => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
  const pieces = STREAMS[level].row.split(' '), drops: number[] = [];
  let side = next() < 0.5 ? -1 : 1;
  const bar = (kind: Bar['kind'], s: number, x: number, r: number, swing = 0): void => { t.bars.push({ kind, s, x, r, swing, phase: next() * 6 }); };
  const bends: number[] = [], halves: number[] = [];
  pieces.forEach((p, i) => {
    const at = i * PIECE + 8, what = p[p.length - 1], way = p[0] === '<' ? -1 : p[0] === '>' ? 1 : 0, sharp = p[1] === p[0] && way ? 1.7 : 1;
    if (next() < 0.6) side = -side;
    for (let m = 0; m < PIECE; m++) { bends.push(way * sharp * 0.026 * Math.sin((Math.PI * (m + 0.5)) / PIECE)); halves.push(what === 'n' ? 3 : 4.8 + Math.sin(i * 1.7) * 0.5); }
    if (what === 'r') for (let k = 0; k < 3 + (level > 3 ? 1 : 0); k++) { bar('rock', at + k * 9, side * (k % 2 ? -1 : 1) * (0.6 + next() * 2.4), 0.75 + next() * 0.35); }
    if (what === 'n') bar('rock', at + 16, side * 1.7, 0.7);
    if (what === 'l') for (let k = 0; k < 6; k++) bar('pad', at + k * 4.6, side * (((k * 2) % 5) - 2) * 1.35 + (next() - 0.5), 0.95);
    if (what === 'd') { bar('duck', at + 8, 0, 0.75, 3); if (level > 4) bar('duck', at + 22, 0, 0.75, 3); }
    if (what === 'w') { t.spots.push({ sun: false, s: at, x: side * 2.2, len: 26, hw: 1.6 }); if (level > 1) bar('rock', at + 14, -side * 2.4, 0.8); }
    if (what === 'o') t.spots.push({ sun: true, s: at + 2, x: side * (1.2 + next() * 1.6), len: 13, hw: 1.5 });
    if (what === 'f') { drops.push(at + 14); t.falls.push({ s: at + 14, x: side * (0.8 + next() * 1.8), hw: 1.15 }); }
  });
  t.finish = pieces.length * PIECE - 20;
  for (let i = 0; i < 80; i++) { bends.push(0); halves.push(5); }
  let x = 0, z = 0, turn = 0, y = 0, flow = 0, half = halves[0];
  bends.forEach((bend, s) => {
    if (drops.includes(s)) y -= 1.1;
    half += (halves[s] - half) * 0.12;
    // The current swings to the outer side of a bend and wanders a little where it is straight.
    const goal = Math.abs(bend) > 0.006 ? -Math.sign(bend) * half * 0.5 : Math.sin(s * 0.045 + level) * 1.3;
    flow += (goal - flow) * 0.06;
    const m: Mark = { x, z, turn, y, half, bend, flow };
    t.marks.push(m);
    turn += bend; x += Math.sin(turn); z += Math.cos(turn);
  });
  return t;
}

/** Stars for a place: first three, second two, third one. */
export const starsFor = (place: number): number => 4 - place;

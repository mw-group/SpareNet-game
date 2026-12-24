// Every picture of the game. Each name has one function that paints it. A file of the same name in assets/ (listed by
// pictures.mjs) takes its place, and no other code has to change. The things themselves are in things.ts.

import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { both, Brush, circle, join, melt, oval, poly, rect, rim, stick, turn, without, type Shape } from './brush';
import { FILES } from './pictures';
import { HOUSES } from './rules';
import { C, eye, flat, ink, LINE, thing, THING } from './things';

interface Pic { size: [number, number]; sharp?: number; draw: (b: Brush) => void }
const SKIN = '#f3b98c', BLUSH = '#ff8f78';
/** The boy in grey with the orange scarf; a: legs, arm: what the arms do. He looks to the right. */
function hero(b: Brush, a: number, arm: 'hold' | 'up' | 'out' | 'give' | 'tip', lift = 0, open = true): void {
  const s = Math.sin(a) * 13, up = [Math.max(0, Math.cos(a)) * 7, Math.max(0, -Math.cos(a)) * 7];
  [[-2, -4 + s, up[0], '#3f4577'], [4, 4 - s, up[1], '#555c96']].forEach(([x, u, v, c]) => { ink(b, stick(+x, -26 + lift, +u, -48 + lift + +v, 5.4, 5), String(c)); ink(b, oval(+u + 4, -52 + lift + +v, 9, 5), C.dark, 2.8); });
  if (arm === 'up') ink(b, stick(-8, 0, -14, 28, 4.6), '#8e94b8');
  ink(b, melt(6, rect(0, -14, 27, 32, 9), circle(0, -2, 13)), '#8e94b8');
  const limb = (x0: number, y0: number, x: number, y: number): void => { ink(b, stick(x0, y0, x, y, 4.6), '#a4aacb'); ink(b, circle(x + Math.sign(x - x0) * 3, y + (y > y0 + 12 ? 4 : 0), 4), SKIN, 2.4); };
  if (arm === 'hold') limb(4, -4, -8, 6); else if (arm === 'up') limb(8, 0, 15, 26); else if (arm === 'out') { limb(-10, 0, -29, 10); limb(10, 0, 29, 10); } else if (arm === 'give') limb(6, -3, 27, 4); else limb(6, -3, 18, -14);
  ink(b, melt(4, circle(2, 25, 17), oval(3, 17, 16, 11)), SKIN); ink(b, both(melt(5, circle(1, 27, 19), stick(-16, 26, -20, 14, 5)), (x, y) => 24 - y + (x > 4 ? 6 : -6)), '#33284a');
  ink(b, melt(4, oval(0, 40, 19, 9), circle(-2, 44, 8)), '#6a6fa0'); ink(b, rect(12, 34, 24, 5, 2), '#6a6fa0', 2.6);
  if (open) { b.fill(circle(9, 21, 2.8), LINE); b.fill(circle(17, 21, 2.5), LINE); } else { eye(b, 9, 20, false, 2); eye(b, 17, 20, false, 2); } b.fill(oval(5, 14, 4, 2.6), BLUSH, { alpha: 0.7 });
  ink(b, melt(4, oval(1, 6, 17, 6.5), arm === 'out' ? stick(-14, 6, -20, -12, 4) : stick(-14, 6, -29, 0, 5, 3.4)), '#ff8a3c');
}
/** Hair and blanket of the sleepers. */
const HAIR: Record<string, [string, string]> = { deaf: ['#d9dcea', C.plum], normal: ['#5b3a44', C.blue], light: ['#c4574a', C.teal], child: ['#e2a23c', C.pink], snore: ['#3a2c3f', C.green] };
/** A bed with somebody in it, 150 wide: on the back (a), turned to the wall (b), or sitting up. */
function bed(b: Brush, kind: string, how: 'a' | 'b' | 'up'): void {
  const [hair, cover] = HAIR[kind], size = kind === 'child' ? 0.82 : kind === 'snore' ? 1.12 : 1;
  ink(b, rect(-70, -22, 9, 52, 3), C.brown); ink(b, rect(70, -30, 9, 36, 3), C.brown); ink(b, rect(0, -36, 138, 13, 3), C.brown); ink(b, rect(0, -22, 134, 16, 7), C.cream); ink(b, oval(-48, -10, 20, 8), '#ffffff');
  const face = (x: number, y: number, how2: 'a' | 'b' | 'up'): void => {
    if (kind === 'deaf') ink(b, circle(x - (how2 === 'up' ? 0 : 15), y + (how2 === 'up' ? 18 : 6), 7), hair, 2.6); ink(b, circle(x, y, 14 * size), SKIN);
    ink(b, both(circle(x, y + 1, 15.5 * size), how2 === 'up' ? (_x, v) => y + 5 - v : how2 === 'b' ? (u) => x - u - 5 : (u, v) => u - x + 4 - (v - y) * 0.4), hair, 2.6);
    if (kind === 'normal' && how2 !== 'b') b.fill(join(stick(x + 4, y - 5, x + 10, y - 6, 2.2), stick(x + 1, y - 5, x - 4, y - 6, 2.2)), hair); if (kind === 'snore' && how2 !== 'b') b.fill(oval(x + 4, y - 9, 9, 5), hair);
  };
  if (how === 'up') {
    ink(b, melt(6, rect(-34, 4, 30, 36, 10), oval(-34, -6, 19, 14)), C.steel); face(-32, 36, 'up'); for (const x of [-37, -26]) { b.fill(circle(x, 36, 5.4), LINE); b.fill(circle(x, 36, 4), '#ffffff'); b.fill(circle(x + 1, 36, 1.9), LINE); } b.fill(oval(-31, 28, 3, 2.4), LINE);
    ink(b, melt(10, rect(16, -12, 104, 20, 9), oval(6, -6, 34, 12)), cover);
  } else {
    face(-46, 2, how); if (how === 'a') { eye(b, -41, 4, false, 2.2); if (kind === 'snore') b.fill(oval(-37, -5, 3.6, 4.4), LINE); b.fill(oval(-47, -3, 3.4, 2.4), BLUSH, { alpha: 0.7 }); }
    ink(b, melt(12, rect(14, -12, 108, 20, 9), oval(how === 'b' ? 0 : 16, -4, 42 * size, how === 'b' ? 18 : 14)), cover);
  }
  for (let i = 0; i < 4; i++) b.fill(both(rect(-22 + i * 27, -14, 5, 14), rect(14, -12, 104, 18, 8)), C.cream, { alpha: 0.45 });
}
/** Somebody who walks about at night with a candle: 0 white cap, 1 dark uniform, 2 nurse, 3 watchman. */
function walker(b: Brush, a: number, n: number): void {
  const [coat, cap] = [[C.cream, '#ffffff'], [C.blue, C.navy], [C.teal, '#ffffff'], [C.brown, C.dark]][n], s = Math.sin(a) * 12; ink(b, stick(-3, -28, -4 + s, -50, 6), C.dark); ink(b, stick(4, -28, 4 - s, -50, 6), C.dark); ink(b, melt(6, poly([-14, 10, 14, 10, 19, -34, -19, -34]), circle(0, 4, 15)), coat); ink(b, circle(2, 30, 16), SKIN);
  ink(b, n === 0 ? melt(5, rect(1, 44, 30, 14, 4), circle(-7, 54, 9), circle(8, 55, 9)) : n === 2 ? rect(1, 44, 30, 12, 4) : melt(2, oval(1, 44, 19, 7), rect(14, 41, 18, 4, 2)), cap);
  if (n === 3) { eye(b, 8, 29, false); eye(b, 16, 29, false, 2.3); } else { eye(b, 8, 29); eye(b, 16, 29, true, 2.3); } if (n === 1 || n === 3) b.fill(join(stick(10, 21, 17, 20, 2.4), stick(8, 21, 3, 20, 2.4)), '#4a3344');
  ink(b, stick(4, 4, 26, 2, 5), coat); ink(b, rect(33, 10, 6, 14, 1), C.cream, 2.2); b.fill(melt(3, circle(33, 23, 4), stick(33, 22, 33, 31, 2.6, 0.8)), C.amber); ink(b, circle(29, 2, 4.6), SKIN, 2.4);
}
/** A dog looking to the right; bark: head up and mouth open. */
function dog(b: Brush, bark: boolean): void {
  const c = '#c98a4e', y = bark ? 4 : 0; ink(b, stick(-36, -8, -50, 18, 4), c); for (const x of [-26, -14, 14, 24]) ink(b, stick(x, -14, x, -31, 4.4), c); ink(b, melt(9, oval(-4, -8, 32, 15), circle(26, 6, 14)), c); ink(b, circle(31, 18 + y, 14), c);
  if (bark) { ink(b, turn(oval(42, 14, 9, 4.4), -14, 42, 14), C.cream, 2.6); ink(b, turn(oval(43, 25, 11, 6), 18, 43, 25), C.cream, 2.6); b.fill(circle(52, 29, 3.4), LINE); } else { ink(b, oval(43, 13, 10, 7), C.cream, 2.6); b.fill(circle(50, 16, 3.4), LINE); }
  ink(b, turn(oval(21, 19 + y, 6, 12), bark ? 40 : 18, 21, 19 + y), C.dark, 2.6); eye(b, 34, 22 + y);
}
const slats = (xs: number[], w: number, y: number, h: number): Shape => join(...xs.map((x) => rect(x, y, w, h)));
const p100 = (draw: (b: Brush) => void): Pic => ({ size: [100, 124], draw: draw }), sized = (w: number, h: number, draw: (b: Brush) => void, sharp?: number): Pic => ({ size: [w, h], draw: draw, sharp: sharp });
const PICS: Record<string, Pic> = {
  'h-tip0': p100((b) => hero(b, 0.9, 'tip', 2)), 'h-tip1': p100((b) => hero(b, 4.1, 'tip', 5)), 'h-jump': p100((b) => hero(b, 1.3, 'hold', 4)), 'h-fall': p100((b) => hero(b, 2.2, 'out', 4)), 'h-climb0': p100((b) => hero(b, 0.8, 'up')), 'h-climb1': p100((b) => hero(b, 3.9, 'up', 3)), 'h-give': p100((b) => hero(b, 0.3, 'give')), 'h-stand': p100((b) => hero(b, 0.25, 'hold')),
  // Looked at, he pretends to be a coat stand.
  'h-freeze': p100((b) => hero(b, 0, 'out', 0, false)),
  bag: sized(100, 100, (b) => { ink(b, melt(12, circle(0, -8, 36), stick(8, 10, 22, 34, 12, 7)), '#d8a566', 4); ink(b, turn(rect(17, 26, 24, 8, 4), -28, 17, 26), C.red, 3); b.fill(both(rim(circle(-14, -14, 30), 3), circle(0, -8, 32)), LINE, { alpha: 0.25 }); ink(b, turn(rect(-12, -18, 17, 15, 2), 10, -12, -18), C.teal, 2.2); }),
  dog: sized(116, 80, (b) => dog(b, false)), 'dog-bark': sized(116, 80, (b) => dog(b, true)),
  'dog-sleep': sized(116, 80, (b) => { ink(b, oval(0, -28, 46, 9), C.red); ink(b, melt(10, oval(-6, -16, 34, 15), circle(26, -14, 13)), '#c98a4e'); ink(b, oval(38, -19, 10, 6), C.cream, 2.6); b.fill(circle(46, -17, 3), LINE); ink(b, turn(oval(20, -8, 6, 12), 40, 20, -8), C.dark, 2.6); eye(b, 29, -11, false); }),
  cat: sized(84, 70, (b) => { ink(b, both(rim(circle(-22, 2, 13), 6), (x) => x + 20), C.navy); for (const x of [-12, -4, 10, 17]) ink(b, stick(x, -12, x, -28, 3.6), C.navy, 2.8); ink(b, oval(2, -8, 21, 12), C.navy); ink(b, join(poly([12, 14, 14, 29, 23, 18]), poly([34, 14, 33, 29, 24, 18])), C.navy); ink(b, circle(23, 9, 13), C.navy); for (const x of [18, 28]) { b.fill(oval(x, 10, 3.4, 4.4), C.gold); b.fill(oval(x, 10, 1.2, 4), LINE); } b.fill(circle(23, 4, 1.8), C.pink); }),
  'cat-sit': sized(84, 70, (b) => { ink(b, oval(0, -18, 25, 14), C.navy); ink(b, join(poly([5, 0, 6, 13, 15, 4]), poly([27, 0, 26, 13, 17, 4])), C.navy); ink(b, circle(16, -7, 13), C.navy); for (const x of [11, 21]) b.fill(both(rim(circle(x, -5, 4), 2), (_x, y) => y + 6), C.gold); }),
  bird: sized(40, 36, (b) => { ink(b, join(melt(5, oval(-2, -4, 12, 9), circle(8, 5, 8)), poly([-10, -2, -20, 4, -18, -8])), C.gold, 2.8); ink(b, poly([15, 6, 21, 4, 15, 1]), C.red, 1.6); eye(b, 9, 6, true, 1.8); }),
  ladder: sized(60, 240, (b) => { ink(b, join(stick(-19, -116, -19, 116, 4), stick(19, -116, 19, 116, 4), ...[-90, -54, -18, 18, 54, 90].map((y) => rect(0, y, 38, 8, 2))), C.amber, 3.4); }),
  chest: sized(150, 150, (b) => { ink(b, rect(0, -6, 136, 130, 5), '#a8563c', 4); for (const s of [-1, 1]) { ink(b, rect(s * 32, -8, 54, 104, 3), '#c26a48', 2.6); ink(b, circle(s * 10, -8, 4), C.gold, 2); } ink(b, rect(0, 64, 142, 12, 3), '#c26a48', 3.4); }),
  hatch: sized(150, 26, (b) => { ink(b, rect(0, 0, 138, 11, 2), C.amber, 3); for (const s of [-1, 0, 1]) flat(b, rect(s * 34, 0, 3, 11), LINE, 0.6); }),
  shelf: sized(84, 26, (b) => { ink(b, rect(0, 4, 72, 8, 2), '#a8563c', 3); for (const s of [-1, 1]) ink(b, poly([s * 26, 0, s * 18, 0, s * 26, -9]), '#a8563c', 2.4); }),
  lampion: sized(70, 90, (b) => { b.fill(stick(0, 45, 0, 18, 1.4), LINE); ink(b, poly([-12, 18, 12, 18, 26, -8, -26, -8]), C.red); b.fill(both(circle(0, -8, 11), (_x, y) => y + 8), '#fff6c8'); }),
  light: sized(300, 200, (b) => { b.fill(poly([-14, 100, 14, 100, 125, -92, -125, -92]), '#ffe39a', { soft: 34, alpha: 0.34 }); }, 0.5),
  glow: sized(200, 200, (b) => { b.fill(circle(0, 0, 45), '#ffffff', { soft: 90, alpha: 0.9 }); }, 0.5),
  window: sized(96, 110, (b) => { ink(b, rect(0, 0, 80, 94, 4), C.cream, 3.6); flat(b, rect(0, 0, 66, 80), '#27306e'); flat(b, circle(14, 18, 9), C.cream); for (const [x, y] of [[-18, 24], [-8, -6], [22, -14]]) flat(b, circle(x, y, 1.8), C.cream); flat(b, join(rect(0, 0, 5, 82), rect(0, 0, 68, 5)), C.cream); }),
  frame: sized(70, 60, (b) => { ink(b, rect(0, 0, 56, 44, 2), C.gold); flat(b, rect(0, 0, 44, 32), '#e8d3b0'); flat(b, both(circle(0, -16, 18), rect(0, 0, 44, 32)), C.teal); }),
  leafpot: sized(70, 100, (b) => { for (const a of [-50, -20, 20, 50]) ink(b, turn(oval(0, 24, 8, 22), a, 0, -4), C.green); ink(b, poly([-19, -6, 19, -6, 14, -44, -14, -44]), C.blue); }),
  sofa: sized(150, 80, (b) => { ink(b, rect(0, 4, 120, 50, 14), C.plum); ink(b, rect(0, -18, 116, 24, 8), '#a55fae'); for (const s of [-1, 1]) ink(b, rect(s * 60, -14, 22, 42, 10), C.plum); }),
  desk: sized(140, 80, (b) => { for (const s of [-1, 1]) { ink(b, rect(s * 46, -14, 28, 44, 2), '#a8563c'); for (const y of [-4, -22]) ink(b, circle(s * 46, y, 2.6), C.gold, 1.8); } ink(b, rect(0, 14, 128, 11, 3), '#c26a48'); }),
  barrel: sized(76, 80, (b) => { ink(b, melt(6, oval(0, -4, 30, 24), rect(0, -4, 46, 60, 8)), '#c26a48'); flat(b, join(rect(0, 14, 52, 5), rect(0, -22, 52, 5)), C.navy); }),
  door: sized(90, 170, (b) => { ink(b, rect(0, 0, 74, 156, 4), C.teal, 4); ink(b, rect(0, 34, 48, 56, 3), '#247f79', 2.6); ink(b, rect(0, -36, 48, 56, 3), '#247f79', 2.6); ink(b, circle(24, -2, 5), C.gold, 2.4); }),
  sheet: sized(140, 150, (b) => { ink(b, stick(-68, 62, 68, 62, 1.6), C.cream, 1.6); ink(b, melt(4, rect(0, -2, 120, 124, 3), oval(-30, -62, 30, 8), oval(32, -62, 28, 7)), '#eef2ff', 3.6); flat(b, slats([-24, 20], 3, -4, 96), '#c9d3ea'); }),
  lasts: sized(90, 90, (b) => { for (const [x, y] of [[-20, -32], [6, -32], [30, -32], [-8, -14], [18, -14], [4, 4]]) ink(b, melt(4, oval(x, y, 13, 6), circle(x - 8, y + 3, 7)), C.wood, 2.8); }),
  'lasts-x': sized(130, 40, (b) => { for (const [x, y, a] of [[-46, -8, 20], [-16, -10, -10], [14, -9, 40], [44, -10, 0]]) ink(b, turn(melt(4, oval(x, y, 13, 6), circle(x - 8, y + 3, 7)), a, x, y), C.wood, 2.8); }),
  sensor: sized(50, 70, (b) => { ink(b, rect(0, 24, 26, 8, 2), C.steel); ink(b, circle(0, 6, 15), '#5d6496'); }), 'sensor-on': sized(50, 70, (b) => { ink(b, rect(0, 24, 26, 8, 2), C.steel); ink(b, circle(0, 6, 15), '#fff2a8'); }),
  tallclock: sized(90, 230, (b) => { ink(b, rect(0, -20, 60, 170, 4), C.brown, 4); ink(b, rect(0, -34, 32, 96, 3), C.dark, 2.6); ink(b, circle(0, 74, 34), C.brown, 4); ink(b, circle(0, 74, 26), C.cream, 2.4); flat(b, join(stick(0, 74, 0, 94, 2.4), stick(0, 74, 12, 68, 2.4)), LINE); ink(b, rect(0, -106, 74, 14, 3), C.brown, 3.4); }),
  bob: sized(30, 160, (b) => { b.fill(stick(0, 0, 0, -50, 1.6), C.gold); ink(b, circle(0, -58, 9), C.gold, 2.2); }),
  lift: sized(150, 150, (b) => { ink(b, rim(rect(0, 0, 124, 136, 5), 7), C.gold, 3); flat(b, slats([-36, -12, 12, 36], 2.4, 6, 124), C.gold, 0.55); ink(b, rect(0, -66, 136, 12, 3), C.gold, 3.2); }),
  chute: sized(90, 70, (b) => { ink(b, rect(0, 0, 74, 54, 4), C.steel); flat(b, rect(0, 0, 58, 38, 2), LINE); ink(b, rect(0, 21, 60, 8, 3), C.red, 2.4); }),
  drops: sized(90, 30, (b) => { for (const [x, y, r] of [[-26, 0, 6], [-4, -4, 8], [22, 2, 5]]) ink(b, oval(x, y, r * 1.6, r * 0.7), C.blue, 2); }),
  scenery: sized(90, 240, (b) => { ink(b, rect(0, 0, 76, 228, 2), '#e8d3b0'); flat(b, join(stick(-16, -108, -16, 104, 3), stick(16, -108, 16, 104, 3), ...[-86, -54, -22, 10, 42, 74].map((y) => rect(0, y, 32, 5))), C.dark, 0.7); }),
  rabbit: sized(110, 110, (b) => { b.fill(circle(0, 0, 52), C.amber, { alpha: 0.85 }); b.fill(melt(8, circle(0, -18, 22), turn(oval(-11, 16, 7, 23), 12, -11, 16), turn(oval(10, 18, 7, 23), -10, 10, 18)), LINE); b.fill(circle(6, -13, 3), C.cream); }),
  z: sized(30, 30, (b) => { ink(b, join(rect(0, 8, 15, 3.4), rect(0, -8, 15, 3.4), stick(6, 7, -6, -7, 2)), C.cream, 2.4); }), bang: sized(50, 60, (b) => { ink(b, melt(2, circle(0, 4, 20), poly([-10, -12, 6, -14, -10, -28])), '#ffffff', 3); flat(b, join(stick(0, 14, 0, 2, 3), circle(0, -7, 3)), C.red); }),
  ring: sized(256, 256, (b) => { b.fill(rim(circle(0, 0, 122), 5), '#ffffff'); }, 1), dot: sized(24, 24, (b) => { b.fill(circle(0, 0, 9), '#ffffff'); }),
  moon: sized(150, 150, (b) => { b.fill(circle(0, 0, 50), C.cream, { soft: 50, alpha: 0.25 }); ink(b, circle(0, 0, 44), C.cream, 0, 0.4); for (const [x, y, r] of [[-14, 10, 9], [12, -12, 7], [16, 16, 4]]) flat(b, circle(x, y, r), '#efd9a8'); }),
  sun: sized(150, 150, (b) => { ink(b, circle(0, 0, 46), C.red, 4); }),
  rooster: sized(110, 120, (b) => { ink(b, join(turn(oval(-30, 2, 9, 26), 40, -30, 2), turn(oval(-36, -8, 8, 22), 70, -36, -8)), C.teal); for (const x of [-6, 8]) ink(b, stick(x, -34, x, -52, 2), C.gold, 2.4); ink(b, join(circle(12, 46, 6), circle(21, 48, 6), circle(29, 42, 5)), C.red); ink(b, melt(9, oval(0, -14, 27, 21), stick(10, 0, 18, 28, 14, 10)), C.cream); ink(b, circle(20, 32, 13), C.cream); ink(b, poly([31, 36, 46, 30, 31, 27]), C.gold, 2.6); ink(b, oval(27, 18, 5, 8), C.red, 2.4); eye(b, 22, 35); }),
  sleep: sized(60, 60, (b) => { ink(b, circle(0, 0, 24), C.gold, 4); eye(b, -8, 2, false); eye(b, 8, 2, false); b.fill(both(rim(circle(0, -4, 7), 2.6), (_x, y) => y + 7), LINE); }),
  stamp: sized(64, 64, (b) => { ink(b, circle(0, 0, 25), C.red, 3.4); flat(b, rim(circle(0, 0, 20), 2), C.cream); }), 'stamp-off': sized(64, 64, (b) => { b.fill(rim(circle(0, 0, 25), 3), '#8f95c4', { alpha: 0.8 }); }),
  's-dark': sized(44, 44, (b) => { flat(b, without(circle(0, 0, 13), circle(6, 5, 11)), C.cream); }), 's-quiet': sized(44, 44, (b) => { flat(b, join(rect(0, 8, 17, 4), rect(0, -8, 17, 4), stick(7, 7, -7, -7, 2.2)), C.cream); }), 's-neat': sized(44, 44, (b) => { flat(b, join(stick(-9, 0, -2, -8, 2.6), stick(-2, -8, 11, 9, 2.6)), C.cream); }),
  lock: sized(50, 60, (b) => { ink(b, both(rim(circle(0, 10, 12), 6), (_x, y) => 6 - y), '#8f95c4', 3); ink(b, rect(0, -8, 34, 28, 5), '#8f95c4', 3); flat(b, circle(0, -7, 4), LINE); }),
};
for (let i = 0; i < 6; i++) PICS['h-walk' + i] = p100((b) => hero(b, (i / 6) * 6.283, 'hold', 1 - Math.abs(Math.sin((i / 6) * 6.283)) * 2));
for (const k of Object.keys(HAIR)) for (const w of ['a', 'b', 'up'] as const) PICS[`bed-${k}-${w}`] = sized(170, 124, (b) => bed(b, k, w));
for (let n = 0; n < 4; n++) for (let i = 0; i < 4; i++) PICS[`walk${n}-${i}`] = p100((b) => walker(b, (i / 4) * 6.283, n));
/** The ten skills. */
const SK: Record<string, (b: Brush) => void> = {
  soles: (b) => THING.boot[0](b, C.pink), rope: (b) => THING.rope[0](b, C.straw), cotton: (b) => { ink(b, stick(0, -14, 0, -28, 2.4), C.brown, 2.4); for (const [x, y] of [[-10, -6], [10, -6], [0, 9]]) ink(b, circle(x, y, 13), '#ffffff'); }, strap: (b) => { ink(b, rim(oval(0, 0, 22, 27), 8), C.brown); ink(b, rect(0, -24, 16, 12, 2), C.gold); },
  knees: (b) => { ink(b, rect(0, 0, 38, 46, 12), C.blue); ink(b, oval(0, 2, 13, 15), C.steel); }, gloves: (b) => { ink(b, melt(4, rect(0, -10, 28, 30, 6), ...[-10, -3, 4, 11].map((x) => stick(x, 0, x, 19, 4.2)), stick(-13, -10, -23, 4, 4.6)), C.red); flat(b, rect(0, -21, 28, 5), C.cream); }, memory: (b) => { ink(b, melt(6, circle(-9, 8, 13), circle(9, 8, 13), oval(0, -6, 18, 13)), C.pink); flat(b, stick(0, 18, 0, -14, 1.4), LINE); },
  tiptoe: (b) => { ink(b, melt(6, stick(-14, 20, -2, -6, 8, 7), stick(-2, -6, 20, -20, 7, 5)), SKIN); }, shadow: (b) => { ink(b, circle(0, 0, 27), C.amber); b.fill(melt(6, circle(2, -10, 12), turn(oval(-6, 8, 4.2, 13), 14, -6, 8), turn(oval(6, 9, 4.2, 13), -10, 6, 9)), LINE); }, still: (b) => { ink(b, melt(8, oval(0, -18, 26, 9), rect(0, -6, 20, 18, 6)), C.grey); ink(b, circle(0, 12, 12), SKIN); eye(b, -4, 12, false, 1.8); eye(b, 5, 12, false, 1.8); },
};
for (const k of Object.keys(SK)) PICS['k-' + k] = sized(64, 64, SK[k]);
/** Everything that was stolen. */
for (const h of HOUSES) for (const i of h.items) PICS['i-' + i.what] ??= sized(70, 70, (b) => { const [draw, c] = thing(i.what); draw(b, c); });

export const IMAGES = FILES;
const made: Record<string, boolean> = {}, look = (n: string): Pic => { if (PICS[n]) return PICS[n]; if (n.startsWith('big-')) return { ...look(n.slice(4)), sharp: 5 }; const [draw, c] = thing(n.slice(2)); return sized(70, 70, (b) => draw(b, c)); };
/** Leaves of a picture only the pale mark that a thing leaves on a wall. */
function pale(b: Brush): void {
  const { px, pw, ph } = b, a = new Float32Array(pw * ph); for (let i = 0; i < a.length; i++) a[i] = px[i * 4 + 3]; const at = (x: number, y: number): number => (x < 0 || y < 0 || x >= pw || y >= ph ? 0 : a[y * pw + x]);
  for (let y = 0; y < ph; y++) for (let x = 0; x < pw; x++) { const n = (y * pw + x) * 4, inner = Math.min(at(x - 5, y), at(x + 5, y), at(x, y - 5), at(x, y + 5), at(x - 4, y - 4), at(x + 4, y + 4), at(x + 4, y - 4), at(x - 4, y + 4)); px[n] = 255; px[n + 1] = 246; px[n + 2] = 220; px[n + 3] = a[y * pw + x] * (inner > 0.5 ? 0.26 : 0.95); }
}
/** Makes a picture ready to be used by its name. 'i-…' a thing, 'm-…' the mark it left, 'big-…' the same picture for a large size. */
export function ready(ctx: Ctx, name: string): string {
  if (FILES[name] || made[name]) return name; if (name.startsWith('big-') && FILES[name.slice(4)]) return name.slice(4);
  const p = look(name), b = new Brush(p.size[0], p.size[1], p.sharp ?? 2); p.draw(b); if (name.startsWith('m-')) pale(b);
  paint(ctx).write(name, b.done(), { width: p.size[0], height: p.size[1] }); made[name] = true; return name;
}
export function pic(ctx: Ctx, name: string, x: number, y: number, layer: number, scale = 1): Actor { const s = look(name).size; return ctx.world.spawn({ x: x, y: y, image: ready(ctx, name), size: { width: s[0] * scale, height: s[1] * scale }, layer: layer }); }
export { look, pale, PICS };

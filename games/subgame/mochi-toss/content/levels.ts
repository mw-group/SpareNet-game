// Mochi Toss, the 15 levels. The platform keeps them; they are not in the game.
// A road is written by the two ends of its upper edge, so slopes are easy to read.
// After any change here or in rules.ts run check-levels.mjs again.
import type { Aim, Level, Piece } from '../rules';

/** The height of the grass, as in rules.ts. */
const GRASS = -236;

const RAD = Math.PI / 180;
const road = (x1: number, y1: number, x2: number, y2: number, t = 16): Piece => {
  const a = Math.atan2(y2 - y1, x2 - x1), w = Math.hypot(x2 - x1, y2 - y1);
  return { look: 'road', x: (x1 + x2) / 2 + (Math.sin(a) * t) / 2, y: (y1 + y2) / 2 - (Math.cos(a) * t) / 2, w, h: t, angle: a / RAD, fixed: true };
};
/** A post from the grass up to a height. */
const post = (x: number, top: number, w = 24): Piece => ({ look: 'post', x, y: (top + GRASS) / 2, w, h: top - GRASS, fixed: true });
const peg = (x: number, y: number, r = 7): Piece => ({ look: 'peg', x, y, r, fixed: true });
/** A loose board, by its middle and its lower edge. */
const plank = (x: number, bottom: number, w: number, more: Partial<Piece> = {}): Piece => ({ look: 'plank', x, y: bottom + 6, w, h: 12, density: 0.8, ...more });
const box = (x: number, bottom: number, w: number, h = w, more: Partial<Piece> = {}): Piece => ({ look: 'box', x, y: bottom + h / 2, w, h, density: 0.6, ...more });
const stone = (x: number, y: number, r: number, more: Partial<Piece> = {}): Piece => ({ look: 'stone', x, y, r, density: 1.6, ...more });
/** A board that turns around one of its points: `at` pixels from its left end. */
const swing = (px: number, py: number, w: number, at: number, angle: number, more: Partial<Piece> = {}): Piece => {
  const d = w / 2 - at;
  return { look: 'plank', x: px + Math.cos(angle * RAD) * d, y: py + Math.sin(angle * RAD) * d, w, h: 12, angle, density: 0.8, pin: { x: px, y: py }, ...more };
};
/** A lantern on a rope from the middle of the piece before it. */
const lantern = (x: number, y: number, rope: number, more: Partial<Piece> = {}): Piece => ({ look: 'lantern', x, y, r: 20, density: 0.8, gravity: -1, rope, ...more });
/** A small hook under the end of a board, for a rope. */
const hook = (x: number, y: number, more: Partial<Piece> = {}): Piece => ({ look: 'peg', x, y, r: 6, density: 5, tied: true, ...more });
const high = (x: number, y: number): Aim => ({ x, y, high: true });
const low = (x: number, y: number): Aim => ({ x, y, high: false });

const levels: Level[] = [
  { // 1 A board balanced on one post tips as soon as the rice ball comes.
    mochi: 2, ball: { x: -280, y: 77 }, goal: { x: 370, y: -60 }, aims: [high(50, 24)],
    pieces: [road(-310, 62, -70, 32), post(50, 12, 34), plank(50, 12, 226), road(170, 22, 320, 0)],
  },
  { // 2 A slippery board that slides away.
    mochi: 2, ball: { x: -290, y: 141 }, goal: { x: 390, y: -125 }, aims: [high(-58, 65)],
    pieces: [road(-310, 126, -80, 86), post(-200, 96), post(-62, 60, 26), { ...road(-72, 72, 172, 29.4, 12), look: 'plank', fixed: false, density: 0.8, friction: 0.02 }, post(156, 18, 20), road(180, 0, 345, -64), post(270, -46)],
  },
  { // 3 A seesaw with a heavy left end.
    mochi: 2, ball: { x: -290, y: 169 }, goal: { x: 370, y: -120 }, aims: [high(155, 79)],
    pieces: [road(-310, 154, -105, 118), post(50, 26, 20), swing(50, 40, 270, 135, 20), box(-60, -40, 26, 26, { density: 0.7, tied: true }), peg(-86, -34), road(168, -30, 320, -58)],
  },
  { // 4 Stones on the ramps above fall into the lunch box first.
    mochi: 3, ball: { x: -300, y: 41 }, goal: { x: 390, y: -130 }, aims: [high(-46, 124), high(237, 130)],
    pieces: [road(-320, 26, 150, -40), road(150, -40, 345, -92), post(-80, -26), post(250, -84), road(-40, 120, 60, 100), stone(-10, 139, 23, { density: 2 }), road(180, 100, 270, 80), stone(210, 118, 23, { density: 2 })],
  },
  { // 5 A bridge held up by a lantern.
    mochi: 2, ball: { x: -290, y: 111 }, goal: { x: 390, y: -40 }, aims: [high(31, 135)],
    pieces: [road(-310, 96, -95, 56), post(-110, 38), swing(-76, 44, 230, 12, 40), hook(77, 157), lantern(77, 242, 86, { r: 22, density: 1.2 }), peg(-42, 90), road(126, 36, 345, 0), post(250, 8)],
  },
  { // 6 A pillar of boxes that leans.
    mochi: 2, ball: { x: -290, y: 111 }, goal: { x: 390, y: -60 }, aims: [high(165, 17)],
    pieces: [road(-310, 96, -70, 50), post(-180, 56), post(60, -110, 60), box(60, -110, 38, 40), box(76, -70, 38, 40), box(62, -30, 38, 40), plank(54, 10, 240), road(182, 14, 340, -14), post(260, -16)],
  },
  { // 7 A barrier across the road.
    mochi: 2, ball: { x: -290, y: 61 }, goal: { x: 390, y: -100 }, aims: [low(-49, 175), low(-54, 184)],
    pieces: [road(-310, 46, 345, -58), post(-200, 14), post(200, -52), peg(0, 110, 9), peg(-66, 97), swing(0, 110, 200, 100, -62), box(64, 14, 26, 26, { density: 1, tied: true })],
  },
  { // 8 A windmill sail for a bridge.
    mochi: 2, ball: { x: -290, y: 101 }, goal: { x: 390, y: -60 }, aims: [high(-73, 42)],
    pieces: [road(-310, 86, -70, 46), post(-180, 48), swing(50, 32, 226, 113, 0), post(18, 6, 18), post(82, 6, 18), road(172, 30, 345, -8), post(260, -6)],
  },
  { // 9 A bridge that falls past its end: something has to catch it.
    mochi: 2, ball: { x: -290, y: 121 }, goal: { x: 390, y: -60 }, aims: [high(124, 57)],
    pieces: [road(-310, 106, -95, 66), post(-200, 68), swing(-78, 54, 212, 8, 70, { density: 0.5 }), post(151, 18, 26), road(138, 28, 345, -6)],
  },
  { // 10 A board that floats away on its lanterns.
    mochi: 2, ball: { x: -290, y: 111 }, goal: { x: 390, y: -60 }, aims: [high(-82, 46)],
    pieces: [road(-310, 96, -76, 50), post(-190, 56), plank(40, 32, 230, { density: 0.5 }), hook(-30, 27), lantern(-30, 122, 95, { r: 25, density: 1.2 }), hook(110, 27, { back: 3 }), lantern(110, 122, 95, { r: 25, density: 1.2 }), post(-60, 32, 20), post(140, 32, 20), road(158, 38, 345, -4), post(260, 0)],
  },
  { // 11 One rope is left of a hanging bridge.
    mochi: 2, ball: { x: -290, y: 111 }, goal: { x: 390, y: -60 }, aims: [high(-82, 46)],
    pieces: [road(-310, 96, -76, 50), post(-190, 56), plank(40, 34, 224), hook(110, 28), { ...peg(110, 200, 6), rope: 172 }, road(158, 32, 345, -4), post(260, -2)],
  },
  { // 12 A balanced board, then a barrier.
    mochi: 4, ball: { x: -300, y: 131 }, goal: { x: 400, y: -120 }, aims: [high(-114, 81), high(66, 230), high(77, 233)],
    pieces: [road(-320, 116, -180, 94), post(-90, 74, 30), plank(-90, 74, 168), road(2, 82, 355, -76), post(290, -64), peg(115, 134, 9), peg(46, 121), swing(115, 134, 220, 110, -62), box(184, 46, 26, 26, { density: 0.9, tied: true })],
  },
  { // 13 A leaning pillar, and a stone waiting above.
    mochi: 3, ball: { x: -300, y: 91 }, goal: { x: 400, y: -110 }, aims: [high(79, 17), high(115, 135)],
    pieces: [road(-320, 76, -130, 44), post(-230, 44), post(-20, -120, 60), box(-20, -120, 38, 40), box(-4, -80, 38, 40), box(-18, -40, 38, 40), plank(-26, 0, 200), road(82, 6, 355, -66), post(280, -60), road(120, 130, 220, 112), stone(150, 146, 20)],
  },
  { // 14 A falling bridge to catch, then a board that floats.
    mochi: 4, ball: { x: -300, y: 161 }, goal: { x: 400, y: -70 }, aims: [high(5, 69), high(88, 81), high(108, 54)],
    pieces: [road(-320, 146, -200, 122), post(-260, 118), swing(-184, 110, 196, 8, 70, { density: 0.5 }), post(28, 74, 26), road(15, 84, 86, 74), plank(178, 54, 172, { density: 0.5 }), hook(128, 48), lantern(128, 142, 94, { r: 24, density: 1.2 }), hook(228, 48, { back: 3 }), lantern(228, 142, 94, { r: 24, density: 1.2 }), post(102, 54, 16), post(254, 54, 16), road(270, 58, 355, -20)],
  },
  { // 15 Everything on one table.
    mochi: 5, ball: { x: -300, y: 161 }, goal: { x: 400, y: -70 }, aims: [high(-136, 107), high(67, 79), high(296, 206)],
    pieces: [road(-320, 146, -200, 122), post(-260, 118), post(-116, 104, 26), plank(-116, 104, 154), road(-34, 112, 60, 94), post(20, 88), plank(149, 66, 166, { density: 0.5 }), hook(100, 60), lantern(100, 154, 94, { r: 24, density: 1.2 }), hook(196, 60, { back: 3 }), lantern(196, 154, 94, { r: 24, density: 1.2 }), post(74, 66, 14), post(224, 66, 14), road(238, 68, 355, -20), post(290, 10), road(250, 190, 324, 176), stone(270, 211, 23, { density: 2 })],
  },
];
export default levels;

/** The menu shows how many mochi a level gives before it is opened. */
export const index = levels.map((l) => ({ mochi: l.mochi }));
/** Levels open one after another, but one may be left out for later. */
export const open = 'line';
export const ahead = 2;
/** One mochi and one roll are the best there is (main.ts). */
export const limits = levels.map((l) => ({ score: 1000 + (l.mochi - 1) * 500 + 400, seconds: 2, rank: 'sum' }));

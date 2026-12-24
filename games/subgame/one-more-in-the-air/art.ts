// Every picture of One More in the Air, one name and one function each: glass tubes full of light on a dark brick wall.
// A picture of the same name in PICTURES (made later by a painter) takes the place of the drawn one.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { Pic, blob, box, mix, oval } from './draw';

/** name → file in assets, for pictures that no longer need to be drawn. */
export const PICTURES: Record<string, string> = {};
export const C = { night: '#120b24', wall: '#1f1440', plum: '#33205c', white: '#fff6ec', pink: '#ff4f9a', red: '#ff4a4a', gold: '#ffc93d', mint: '#3dffc0', sky: '#45c8ff', violet: '#a779ff', green: '#6dff5e', orange: '#ff8b3d', dim: '#5d4b86' };
type Draw = { width: number; height: number; k?: number; draw: (p: Pic) => void };
const list: Record<string, Draw> = {};
const add = (name: string, width: number, height: number, draw: (p: Pic) => void, k = 2): void => { list[name] = { width, height, draw, k }; };
let seed = 5; const rnd = (): number => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };

/** A glass tube full of light: a wide glow, the coloured glass, a white heart. */
const tube = (p: Pic, d: string, c: string, w = 5, glow = 1): void => { p.line(d, c, w * 2.4, { a: 0.34 * glow, blur: w * 2.2 }); p.line(d, c, w * 1.3, { a: 0.6 * glow, blur: w * 0.7 }); p.line(d, c, w); p.line(d, mix(c, '#ffffff', 0.82), w * 0.42); };
/** The same tube without power. */
const dead = (p: Pic, d: string, w = 5): void => { p.line(d, '#0a0616', w * 1.5, { a: 0.6, dy: 2 }); p.line(d, '#57487a', w); p.line(d, '#8879ab', w * 0.35, { dy: -w * 0.16 }); };
/** A thing made of tinted glass with a tube around it. */
const glass = (p: Pic, d: string, c: string, w = 5): void => { p.fill(d, mix(c, C.night, 0.62)); p.fill(d, { from: [0, -40], to: [0, 40], stops: [[0, c + '66'], [1, c + '10']] }); tube(p, d, c, w); };

// ───────── The seven things, 100 by 100 ─────────
type Thing = (p: Pic) => void;
const THINGS: Record<string, Thing> = {
  apple: (p) => { glass(p, 'M0 -16C10 -26 34 -24 34 2C34 24 18 36 6 33C2 32 -2 32 -6 33C-18 36 -34 24 -34 2C-34 -24 -10 -26 0 -16Z', C.red); tube(p, 'M0 -18Q0 -30 6 -36', C.orange, 4); tube(p, 'M8 -30Q18 -40 28 -34Q20 -24 8 -30Z', C.green, 3.4); p.line('M-22 -4Q-22 -12 -14 -15', '#ffffff', 4, { a: 0.8 }); },
  pan: (p) => { glass(p, oval(-12, 6, 28), C.sky); tube(p, 'M12 -12L38 -34', C.orange, 9); p.fill(blob([[-28, 4], [-18, -8], [-4, -6], [4, 6], [-4, 18], [-16, 16], [-26, 16]]), '#fff6ec'); p.fill(oval(-11, 5, 7.5), C.gold); p.line('M-30 2Q-28 -10 -18 -14', '#ffffff', 4, { a: 0.8 }); },
  umbrella: (p) => { glass(p, 'M-40 4C-38 -26 -16 -38 0 -38C16 -38 38 -26 40 4Q34 -3 27 4Q20 -3 13 4Q7 -3 0 4Q-7 -3 -13 4Q-20 -3 -27 4Q-34 -3 -40 4Z', C.violet); tube(p, 'M0 -38L0 -44M-13 2Q-12 -24 0 -36Q12 -24 13 2', C.violet, 3); tube(p, 'M0 6L0 30Q0 40 9 40Q17 40 17 31', C.gold, 5); },
  clock: (p) => { tube(p, 'M-26 -24Q-34 -38 -20 -38Q-13 -38 -11 -30M26 -24Q34 -38 20 -38Q13 -38 11 -30', C.gold, 5); tube(p, 'M-18 30L-25 40M18 30L25 40', C.gold, 5); glass(p, oval(0, 4, 30), C.gold); p.line('M0 -11L0 4L11 10', '#ffffff', 5); p.line('M0 -18l0.1 0M0 26l0.1 0M-22 4l0.1 0M22 4l0.1 0', C.gold, 4); },
  fish: (p) => { glass(p, 'M24 0C12 -24 -20 -26 -40 0C-20 26 12 24 24 0L42 -18Q34 0 42 18Z', C.mint); tube(p, 'M-14 -14Q-6 0 -14 14M2 -10Q8 0 2 10', C.mint, 3); p.fill(oval(-25, -4, 4), '#ffffff'); },
  pillow: (p) => { glass(p, 'M-36 -24Q0 -16 36 -24Q28 0 36 24Q0 16 -36 24Q-28 0 -36 -24Z', C.pink); tube(p, 'M-9 -5Q0 5 9 -5', C.pink, 3); p.line('M-24 -14Q-10 -10 0 -10', '#ffffff', 3.4, { a: 0.7 }); tube(p, 'M-36 -24L-42 -30M36 -24L42 -30M36 24L42 30M-36 24L-42 30', C.pink, 3.4); },
  melon: (p) => { glass(p, oval(0, 2, 38, 34), C.green); tube(p, 'M-20 -26Q-32 2 -20 30M0 -32Q-7 2 0 36M20 -26Q32 2 20 30', '#2fd06a', 4); tube(p, 'M0 -32Q2 -42 12 -40', C.gold, 4); },
};
for (const n in THINGS) add(n, 100, 100, THINGS[n]);

// ───────── People: painted wood in the light of the tubes, a thin tube around them ─────────
const solid = (p: Pic, d: string, fill: string, c: string, w = 3): void => { p.fill(d, fill, { rim: 0.35, reach: 8 }); tube(p, d, c, w, 0.7); };
const face = (p: Pic, x: number, y: number, k: number, mood: 'glad' | 'calm' | 'oh' | 'flat' | 'up', ink = C.night): void => void p.at(x, y, 0, k, k, () => {
  const up = mood === 'up' || mood === 'oh' ? -3 : 0; if (mood === 'glad') p.line('M-15 -3Q-11 -9 -7 -3M7 -3Q11 -9 15 -3', ink, 3.4); else { p.fill(oval(-11, -4 + up, 3.6, 4.4), ink); p.fill(oval(11, -4 + up, 3.6, 4.4), ink); }
  if (mood === 'oh') p.fill(oval(0, 12, 5, 7), '#8c1f3f'); else if (mood === 'flat') p.line('M-6 11L6 11', ink, 3); else p.line(mood === 'glad' ? 'M-10 8Q0 21 10 8' : 'M-7 10Q0 15 7 10', mood === 'glad' ? '#8c1f3f' : ink, 3.4); p.fill(oval(-18, 5, 5, 3.4), C.pink, { a: 0.4 }); p.fill(oval(18, 5, 5, 3.4), C.pink, { a: 0.4 });
});
const SKIN = '#f5b98f';
const bowler = (p: Pic, x: number, y: number, turn = 0): void => void p.at(x, y, turn, 1, 1, () => { solid(p, 'M-26 0C-28 -34 28 -34 26 0Z', '#2d1a4d', C.gold); solid(p, 'M-40 2Q0 12 40 2Q38 -5 26 -3Q0 4 -26 -3Q-38 -5 -40 2Z', '#2d1a4d', C.gold); p.line('M-26 -6Q0 1 26 -6', C.pink, 5); });
/** The performer from the waist up, 260 by 250; the palm is 60 to the right and 92 above the middle. */
function me(p: Pic, pose: 'hold' | 'toss' | 'wave' | 'oops' | 'bow' | 'wait'): void {
  const bow = pose === 'bow', arm = (d: string): void => { p.line(d, C.gold, 27, { a: 0.3, blur: 7 }); p.line(d, C.gold, 24); p.line(d, '#fff0dc', 19); };
  if (pose === 'oops') arm('M-46 62Q-78 60 -66 6'); else arm(bow ? 'M-46 62Q-80 84 -34 98' : 'M-46 62Q-84 82 -52 116');
  solid(p, 'M-50 130L-54 66Q-50 42 -18 38L18 38Q50 42 54 66L50 130Z', '#fff0dc', C.gold); solid(p, 'M-32 130L-34 50Q-26 40 -16 40L0 74L16 40Q26 40 34 50L32 130Z', '#c62a56', C.pink); p.fill(oval(0, 90, 4), C.gold); p.fill(oval(0, 110, 4), C.gold); p.fill(box(0, 32, 22, 22, 6), mix(SKIN, '#7a3a4a', 0.25));
  p.at(bow ? 6 : 0, bow ? 22 : 0, bow ? 14 : pose === 'oops' ? -5 : 0, 1, 1, () => {
    p.fill('M-37 6C-42 -40 42 -40 37 6Q34 20 26 22L-26 22Q-34 20 -37 6Z', '#5a2c1c'); solid(p, blob([[-32, -8], [-22, -30], [0, -36], [22, -30], [32, -8], [27, 16], [0, 32], [-27, 16]]), SKIN, C.gold); p.fill('M-33 -10C-32 -40 32 -40 33 -10Q18 -25 0 -22Q-20 -20 -33 -10Z', '#5a2c1c'); face(p, 3, 0, 1, pose === 'oops' ? 'oh' : pose === 'toss' || bow ? 'glad' : pose === 'hold' || pose === 'wait' ? 'up' : 'calm'); p.line('M-14 9Q-7 4 2 8Q10 4 18 9', '#5a2c1c', 5);
    if (pose !== 'wave' && !bow) bowler(p, 0, -28, pose === 'oops' ? -10 : 0);
  });
  p.fill('M0 42L-20 32L-20 54ZM0 42L20 32L20 54Z', C.sky); tube(p, 'M0 42L-20 32L-20 54ZM0 42L20 32L20 54Z', C.sky, 2.6);
  const hand = (x: number, y: number): void => { p.fill(oval(x, y, 15, 12), SKIN); p.line(oval(x, y, 15, 12), C.gold, 3); };
  if (pose === 'oops') { hand(-62, 2); arm('M46 62Q78 60 66 6'); hand(64, 2); } else if (bow) { arm('M46 62Q78 82 86 46'); hand(86, 40); bowler(p, 84, 30, 18); } else if (pose === 'wave') { arm('M46 62Q82 38 70 -44'); hand(68, -54); bowler(p, 76, -66, 26); } else { const y = pose === 'toss' ? -86 : -62; arm(`M46 62Q88 34 62 ${y + 12}`); p.fill(blob([[40, y - 4], [60, y + 2], [82, y - 6], [80, y + 8], [60, y + 15], [44, y + 8]]), SKIN); p.line(`M40 ${y - 4}Q60 ${y + 4} 82 ${y - 6}`, C.gold, 3); }
}
for (const q of ['hold', 'toss', 'wave', 'oops', 'bow', 'wait'] as const) add('me-' + q, 260, 260, (p) => me(p, q));

/** Those who watch, 110 by 140: 0 ticket seller, 1 the child in the front row, 2 grandmother, 3 the uncle, 4 another performer, 5 the cat, then passers-by. */
interface Fan { coat: string; tube: string; hair: string; hat?: 'cap' | 'scarf' | 'beanie' | 'top' | 'bow' | 'bun' | 'long' | 'bald' | 'helmet' | 'chef' | 'veil'; skin?: string; more?: 'beard' | 'glasses' | 'basket' | 'moustache' }
export const FANS: Fan[] = [
  { coat: '#27406e', tube: C.sky, hair: '#2b1c1c', hat: 'cap' }, { coat: '#c98a1c', tube: C.gold, hair: '#7a3b1e', hat: 'beanie' }, { coat: '#6d3a7c', tube: C.violet, hair: '#e8e2ee', hat: 'scarf', more: 'basket' }, { coat: '#2f6b4d', tube: C.mint, hair: '#2b1c1c', hat: 'bald', more: 'moustache' }, { coat: '#7c1f3f', tube: C.pink, hair: '#1b1226', hat: 'top', skin: '#c98a62' }, { coat: '#3a3350', tube: C.orange, hair: '#fff' },
  { coat: '#2a5c74', tube: C.sky, hair: '#a04a22', hat: 'long' }, { coat: '#7a2f2f', tube: C.red, hair: '#1b1226', hat: 'bun', skin: '#dca077' }, { coat: '#4b6b2c', tube: C.green, hair: '#c9a24a', more: 'glasses' }, { coat: '#5b4b9c', tube: C.violet, hair: '#3a2320', hat: 'bow' }, { coat: '#92511f', tube: C.orange, hair: '#4a2d22', more: 'beard', skin: '#b97a55' }, { coat: '#1f6f6a', tube: C.mint, hair: '#f1ece0', hat: 'beanie', more: 'glasses' },
  { coat: '#e8e2ee', tube: C.white, hair: '#2b1c1c', hat: 'chef' }, { coat: '#2d5f8a', tube: C.sky, hair: '#5a4632', hat: 'scarf', more: 'beard', skin: '#d99a70' }, { coat: '#d8628c', tube: C.pink, hair: '#5a2c1c', hat: 'bun' }, { coat: '#22202e', tube: C.gold, hair: '#1b1226', more: 'moustache' },
];
function fan(p: Pic, n: number, glad: boolean): void {
  const f = FANS[n], s = f.skin ?? SKIN;
  if (n === 5) { solid(p, 'M-30 68C-36 34 -22 14 0 14C22 14 36 34 30 68Z', '#4a3a66', C.orange); solid(p, 'M-30 -4L-32 -36L-14 -24Q0 -28 14 -24L32 -36L30 -4Q28 22 0 22Q-28 22 -30 -4Z', '#4a3a66', C.orange); for (const x of [-12, 12]) { p.fill(oval(x, -6, 7, 8), C.gold); p.fill(oval(x, glad ? -8 : -5, 2.6, 6), C.night); } p.fill('M-4 5L4 5L0 9Z', C.pink); p.line('M-22 6L-38 3M-22 10L-37 13M22 6L38 3M22 10L37 13', '#ffffff', 1.8, { a: 0.8 }); return; }
  const small = n === 1 ? 14 : 0; p.at(0, small, 0, n === 1 ? 0.86 : 1, n === 1 ? 0.86 : 1, () => {
    if (f.hat === 'long') p.fill('M-32 -14C-34 -50 34 -50 32 -14L36 34L-36 34Z', f.hair); if (glad) { for (const x of [-1, 1]) { p.line(`M${x * 34} 44Q${x * 54} 26 ${x * 44} -6`, f.tube, 17); p.line(`M${x * 34} 44Q${x * 54} 26 ${x * 44} -6`, f.coat, 13); p.fill(oval(x * 44, -10, 9), s); } }
    solid(p, 'M-42 72Q-46 30 -18 24L18 24Q46 30 42 72Z', f.coat, f.tube); p.fill(box(0, 20, 18, 16, 5), mix(s, '#7a3a4a', 0.25)); p.fill(oval(0, -10, 28, 30), s, { rim: 0.3, reach: 8 }); p.line(oval(0, -10, 28, 30), f.tube, 2.4, { a: 0.85 });
    if (f.hat !== 'bald') p.fill('M-30 -10C-32 -48 32 -48 30 -10Q16 -28 0 -27Q-16 -28 -30 -10Z', f.hair); else p.line('M-28 -8Q-33 2 -27 8M28 -8Q33 2 27 8', f.hair, 6);
    face(p, 0, -8, 0.82, glad ? 'glad' : 'up'); if (f.more === 'glasses') p.line(oval(-10, -13, 9) + oval(10, -13, 9), C.night, 2.6); if (f.more === 'moustache') p.line('M-13 2Q-5 -4 0 1Q5 -4 13 2', f.hair, 5); if (f.more === 'beard') p.fill('M-27 -4Q-24 26 0 28Q24 26 27 -4Q14 6 0 2Q-14 6 -27 -4Z', f.hair); if (f.more === 'beard') p.line('M-6 9Q0 13 6 9', '#8c1f3f', 3);
    switch (f.hat) {
      case 'cap': solid(p, 'M-30 -24C-30 -50 30 -50 30 -24Z', f.coat, f.tube, 2.4); p.line('M-30 -23Q0 -14 32 -23', C.gold, 5); break;
      case 'beanie': solid(p, 'M-30 -22C-30 -56 30 -56 30 -22Q0 -30 -30 -22Z', f.tube, f.tube, 2.4); p.fill(oval(0, -52, 8), '#ffffff'); break;
      case 'scarf': solid(p, 'M-34 8C-40 -56 40 -56 34 8Q28 -26 0 -28Q-28 -26 -34 8Z', f.tube, f.tube, 2.4); break;
      case 'top': solid(p, 'M-22 -32L-24 -66L24 -66L22 -32Z', C.night, f.tube, 2.4); p.line('M-36 -30Q0 -24 36 -30', f.tube, 6); break;
      case 'chef': solid(p, 'M-24 -30L-26 -46Q-40 -62 -18 -64Q0 -76 18 -64Q40 -62 26 -46L24 -30Z', '#ffffff', C.white, 2.4); break;
      case 'bow': p.fill('M0 -40L-20 -52L-20 -30ZM0 -40L20 -52L20 -30Z', f.tube); break;
      case 'bun': p.fill(oval(0, -46, 14), f.hair); p.line(oval(0, -46, 14), f.tube, 2.2); break;
      default: break;
    }
    if (f.more === 'basket') { solid(p, 'M-16 48L16 48L12 70L-12 70Z', '#8a5a24', C.gold, 2.4); p.line('M-8 46Q-10 34 -2 32M6 46Q4 36 12 34', C.green, 5); }
  });
}
FANS.forEach((_, n) => { add('fan-' + n, 110, 144, (p) => fan(p, n, false)); add('glad-' + n, 110, 144, (p) => fan(p, n, true)); });

// ───────── The signs of the fourteen places, 150 by 120 ─────────
const SIGNS: [string, string, number?][][] = [
  [['M-46 34L-46 -18Q-46 -36 -28 -36L28 -36Q46 -36 46 -18L46 34Z', C.sky], ['M-32 -20L-6 -20L-6 2L-32 2ZM6 -20L32 -20L32 2L6 2Z', C.gold, 4], ['M-28 20l0.1 0M28 20l0.1 0', C.red, 8], ['M-60 46L60 46', C.sky, 4]],
  [['M-50 10C-58 -30 58 -30 50 10Q48 26 36 26L-36 26Q-48 26 -50 10Z', C.orange], ['M-24 -14L-14 8M-2 -18L6 6M20 -16L28 6', C.gold, 5], ['M-16 -36Q-24 -44 -16 -52M10 -38Q2 -46 10 -54', C.white, 3.6]],
  [['M-52 14L52 14M-52 0L52 0M-52 -14L52 -14', C.orange, 5], ['M-40 14L-40 40M40 14L40 40', C.sky, 5], ['M-62 -30Q-66 -52 -46 -50Q-34 -60 -26 -46Q-14 -42 -24 -30Z', C.green, 4]],
  [['M-34 20Q-26 10 -26 -10C-26 -46 26 -46 26 -10Q26 10 34 20Z', C.gold], ['M-8 28Q0 40 8 28M0 -38L0 -48', C.gold, 5], ['M-46 -20Q-54 -8 -46 4M46 -20Q54 -8 46 4', C.pink, 4]],
  [['M-64 16L64 16M-64 28L64 28', C.sky, 4], ['M-64 16Q-32 -46 0 16Q32 -46 64 16', C.pink, 5], ['M-48 14L-48 -4M-32 14L-32 -12M-16 14L-16 -4M16 14L16 -4M32 14L32 -12M48 14L48 -4', C.pink, 3], ['M-50 44Q-40 38 -30 44Q-20 50 -10 44Q0 38 10 44Q20 50 30 44Q40 38 50 44', C.mint, 4]],
  [['M-46 0L46 0L34 38L-34 38Z', C.gold], ['M-32 14L32 14M-28 26L28 26', C.gold, 3], ['M-28 -2Q-36 -34 -16 -30Q-6 -28 -10 -2', C.green, 5], ['M4 -2L16 -40L28 -2', C.orange, 5], ['M16 -40L10 -52M16 -40L22 -52', C.green, 4]],
  [[oval(-4, 0, 38), C.violet], [oval(-4, -18, 8) + oval(-4, 18, 8) + oval(-22, 0, 8) + oval(14, 0, 8), C.white, 3.4], ['M20 30Q40 44 62 34', C.violet, 5]],
  [['M0 -26L0 42M-20 -14L20 -14', C.sky], [oval(0, -36, 9), C.sky], ['M-42 12Q-36 42 0 42Q36 42 42 12M-50 22L-42 10L-32 20M50 22L42 10L32 20', C.sky]],
  [['M-58 -8Q-54 -46 0 -48Q54 -46 58 -8', C.mint], ['M-58 -8L58 -8', C.mint, 4], ['M-40 8L-46 24M-14 8L-20 24M12 8L6 24M38 8L32 24M-26 30L-32 46M0 30L-6 46M26 30L20 46', C.sky, 4]],
  [['M-34 -8Q-34 -36 -8 -36Q12 -36 14 -16Q30 -18 44 -30Q50 10 30 26Q0 40 -28 22Q-42 10 -34 -8Z', C.gold], ['M-34 -12L-52 -6L-34 0', C.orange, 5], ['M-14 -20l0.1 0', C.white, 7], ['M2 4Q14 14 28 2', C.gold, 4]],
  [[oval(-17, 8, 27), C.gold], [oval(17, 8, 27), C.white], ['M17 -20L8 -34L17 -46L26 -34Z', C.sky, 4]],
  [['M-28 -26C-44 -10 -44 16 -28 32L28 32C44 16 44 -10 28 -26Z', C.red], ['M-18 -36L18 -36M-18 42L18 42', C.gold, 6], ['M-14 -26Q-24 2 -14 32M14 -26Q24 2 14 32', C.red, 3], ['M0 44L0 56', C.gold, 4]],
  [[oval(0, 0, 40), C.white], ['M0 -16L16 -5L10 14L-10 14L-16 -5Z', C.sky, 4], ['M0 -16L0 -40M16 -5L38 -12M10 14L24 32M-10 14L-24 32M-16 -5L-38 -12', C.white, 3.6]],
  [['M0 -52L13 -18L50 -16L21 6L32 42L0 21L-32 42L-21 6L-50 -16L-13 -18Z', C.pink, 6], ['M0 -28L7 -9L27 -8L11 4L17 23L0 12L-17 23L-11 4L-27 -8L-7 -9Z', C.gold, 4]],
];
SIGNS.forEach((s, n) => { add('sign-' + n, 160, 130, (p) => { for (const [d, c, w] of s) tube(p, d, c, w ?? 5.5); }); add('off-' + n, 160, 130, (p) => { for (const [d, , w] of s) dead(p, d, w ?? 5.5); }); });

// ───────── Walls ─────────
const brick = (p: Pic, w: number, h: number, base: string): void => { p.fill(box(0, 0, w + 2, h + 2), base); for (let r = 0, y = -h / 2; y < h / 2 + 26; y += 26, r++) for (let x = -w / 2 - (r % 2) * 30; x < w / 2 + 60; x += 60) { const v = rnd(); p.fill(box(x + 28, y + 11, 55, 21, 3), mix(base, v < 0.5 ? '#000000' : '#8a6bd0', 0.05 + 0.09 * v), { a: 0.9 }); } };
const WALLS = [['#1d1442', C.sky], ['#26123c', C.orange], ['#10203c', C.mint], ['#2a1038', C.pink]];
/** The wall behind the show; its light comes from the sign above and changes from district to district. */
WALLS.forEach(([b, c], n) => add('wall-' + n, 700, 1000, (p) => { seed = 9 + n; brick(p, 700, 1000, b); p.fill(oval(0, -420, 360, 300), c, { a: 0.2, blur: 120 }); p.fill(box(0, 70, 320, 620, 90), '#07040f', { a: 0.5, blur: 60 }); p.fill(box(0, 420, 700, 260), { from: [0, 290], to: [0, 500], stops: [[0, '#07040f00'], [0.5, '#07040fcc'], [1, '#07040f']] }); for (const x of [-318, 318]) { p.line(`M${x} -500L${x} 340`, '#0a0616', 13); p.line(`M${x - 3} -500L${x - 3} 340`, mix(b, '#ffffff', 0.22), 3); } }, 1));
/** The street with the signs. */
add('street', 700, 1000, (p) => { seed = 3; brick(p, 700, 1000, '#191038'); p.fill(oval(0, -140, 330, 420), C.violet, { a: 0.12, blur: 140 }); p.line('M-300 -500L-300 500M300 -500L300 500', '#0a0616', 12); }, 1);
/** The first page: the wall, a round stage light, the pavement. */
add('front', 700, 1000, (p) => { seed = 21; brick(p, 700, 1000, '#1c1140'); p.fill(oval(0, -60, 330, 330), C.pink, { a: 0.26, blur: 130 }); p.fill(oval(0, 60, 250, 260), C.violet, { a: 0.25, blur: 90 }); p.fill(box(0, 440, 700, 240), '#0c0719'); p.line('M-350 322L350 322', '#3a2a63', 4); for (let i = 0; i < 16; i++) p.fill(oval(-330 + rnd() * 660, 350 + rnd() * 120, 40 + rnd() * 60, 3), [C.pink, C.sky, C.gold][i % 3], { a: 0.16, blur: 3 }); }, 1);
/** The arc on the first page along which the things fly. */
add('arc', 520, 420, (p) => { tube(p, 'M-170 190C-250 -90 -110 -190 0 -190C110 -190 250 -90 170 190', C.pink, 5); p.line('M-120 190C-190 -40 -80 -130 0 -130C80 -130 190 -40 120 190', C.violet, 3, { a: 0.5 }); });

// ───────── Rows and small things ─────────
const RUNG = box(0, 0, 380, 60, 30);
add('rung', 420, 90, (p) => { p.fill(RUNG, '#0b0618', { a: 0.72 }); p.line(RUNG, '#4a3a72', 2.6); }); add('rung-on', 420, 90, (p) => { p.fill(RUNG, '#0d3a36', { a: 0.85 }); tube(p, RUNG, C.mint, 4.4); }); add('rung-aim', 440, 100, (p) => tube(p, box(0, 0, 398, 74, 36), C.gold, 5));
add('hat', 90, 70, (p) => p.at(0, 16, -8, 0.95, 0.95, () => bowler(p, 0, 0)));
add('bulb', 34, 34, (p) => { p.fill(oval(0, 0, 9), '#3a2c5c'); p.line(oval(0, 0, 9), '#5d4b86', 2.4); }); add('bulb-on', 34, 34, (p) => { p.fill(oval(0, 0, 12), C.gold, { a: 0.6, blur: 6 }); p.fill(oval(0, 0, 9), C.gold); p.fill(oval(-2, -2, 4.4), '#fffbe0'); });
add('slip', 44, 44, (p) => dead(p, 'M-10 -10L10 10M10 -10L-10 10', 6)); add('slip-on', 44, 44, (p) => tube(p, 'M-10 -10L10 10M10 -10L-10 10', C.red, 6));
add('lamp', 60, 100, (p) => { p.line('M0 46L0 -14', '#3a2c5c', 7); p.fill(oval(0, -26, 22), C.gold, { a: 0.5, blur: 12 }); glass(p, 'M-12 -12L-15 -34L15 -34L12 -12Z', C.gold, 3.4); });
add('star', 60, 60, (p) => tube(p, 'M0 -20L6 -6L20 0L6 6L0 20L-6 6L-20 0L-6 -6Z', C.gold, 4)); add('here', 60, 60, (p) => tube(p, 'M-14 -8L0 10L14 -8', C.gold, 6)); add('left', 60, 60, (p) => tube(p, 'M8 -14L-10 0L8 14', C.gold, 6)); add('right', 60, 60, (p) => tube(p, 'M-8 -14L10 0L-8 14', C.gold, 6));
add('finger', 90, 110, (p) => { const d = 'M-10 6L-10 -34Q-10 -44 0 -44Q10 -44 10 -34L10 -8Q30 -8 34 6L30 36Q26 46 6 46Q-10 46 -18 34L-32 14Q-28 0 -10 6Z'; p.fill(d, '#3a1230'); tube(p, d, C.white, 4.4); });
add('b-pause', 76, 76, (p) => { p.fill(oval(0, 0, 30), '#0b0618'); tube(p, oval(0, 0, 30), C.violet, 3.4); tube(p, 'M-7 -10L-7 10M7 -10L7 10', C.white, 5, 0.5); }); add('b-back', 76, 76, (p) => { p.fill(oval(0, 0, 30), '#0b0618'); tube(p, oval(0, 0, 30), C.violet, 3.4); tube(p, 'M6 -12L-8 0L6 12', C.white, 5, 0.5); });
/** The picture for the list of games: no words. */
add('cover', 836, 470.5, (p) => {
  seed = 21; brick(p, 836, 472, '#1c1140'); p.fill(oval(0, -20, 380, 220), C.pink, { a: 0.28, blur: 120 }); p.fill(oval(0, 90, 240, 180), C.violet, { a: 0.3, blur: 80 }); tube(p, 'M-250 240C-330 -110 -160 -205 0 -205C160 -205 330 -110 250 240', C.pink, 6); const put = (n: string, x: number, y: number, t: number, k = 1.05): void => { p.at(x, y, t, k, k, () => THINGS[n](p)); };
  p.at(-300, 176, 0, 0.95, 0.95, () => fan(p, 2, true)); p.at(-205, 190, 0, 0.95, 0.95, () => fan(p, 0, false)); p.at(300, 176, 0, 0.95, 0.95, () => fan(p, 4, true)); p.at(212, 192, 0, 0.95, 0.95, () => fan(p, 1, true)); p.at(0, 142, 0, 0.92, 0.92, () => me(p, 'toss')); put('apple', 57, 10, 8); put('umbrella', 118, -92, 24); put('fish', 20, -158, -20); put('melon', -98, -132, 14, 1.12); put('clock', -178, -34, -12); put('pan', 208, 2, 30);
});

export const PICTURE_NAMES = Object.keys(list);
export function drawing(name: string): Pic { const l = list[name], p = new Pic(l.width, l.height, l.k); l.draw(p); return p; }
export const sizeOf = (name: string): { width: number; height: number } => ({ width: list[name].width, height: list[name].height });
const made = new Set<string>();
/** Makes sure that these pictures exist; draws the ones that no painter has made. */
export function need(ctx: Ctx, names: string[]): void { const tool = paint(ctx); for (const n of names) if (list[n] && !PICTURES[n] && !made.has(n)) { tool.write(n, drawing(n).bytes(), sizeOf(n)); made.add(n); } }

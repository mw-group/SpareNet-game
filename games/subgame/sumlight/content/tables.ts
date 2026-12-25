// Weapons, foes, the three ways to play, pillars, and the lists the questions are drawn from.
import type { Tables } from '../tables';

const weapons: Tables['weapons'] = {
  pointer: { stars: 0, hurt: 10, every: 0.46, reach: 82, arc: 130, way: 'swing', push: 120 },
  ruler: { stars: 1, hurt: 14, every: 0.56, reach: 100, arc: 100, way: 'swing', push: 170 },
  chalk: { stars: 1, hurt: 9, every: 0.42, reach: 250, arc: 0, way: 'throw', push: 60 },
  square: { stars: 2, hurt: 15, every: 0.95, reach: 210, arc: 0, way: 'return', push: 60 },
  fan: { stars: 2, hurt: 19, every: 0.56, reach: 90, arc: 190, way: 'swing', push: 240 },
  compass: { stars: 3, hurt: 26, every: 0.6, reach: 108, arc: 360, way: 'swing', push: 210 },
  abacus: { stars: 3, hurt: 11, every: 0.72, reach: 300, arc: 0, way: 'beads', push: 50 },
  nib: { stars: 3, hurt: 30, every: 0.68, reach: 330, arc: 0, way: 'line', push: 90 },
};

const foes: Tables['foes'] = {
  blot: { hp: 22, r: 20, speed: 165, score: 10 },
  quill: { hp: 18, r: 18, speed: 85, score: 15 },
  smear: { hp: 32, r: 23, speed: 55, score: 20 },
  seal: { hp: 40, r: 25, speed: 62, score: 40 },
  twin: { hp: 44, r: 30, speed: 135, score: 25 },
  boss: { hp: 260, r: 54, speed: 70, score: 200 },
};

const modes: Tables['modes'] = {
  // foe and pace on the first floor; grow and rush say how much stronger and faster they are on each floor after it.
  calm: { hearts: 5, hurt: 1, foe: 0.8, grow: 0.3, pace: 0.8, rush: 0 }, usual: { hearts: 4, hurt: 1, foe: 1, grow: 0.45, pace: 1, rush: 0.03 }, brave: { hearts: 4, hurt: 2, foe: 1.2, grow: 0.77, pace: 1.1, rush: 0.07 },
};

// The middle column stays free so that every door can be reached.
const plans: Tables['plans'] = [
  [],
  [[-120, 60, 30], [120, 60, 30], [-120, -230, 30], [120, -230, 30]],
  [[0, -90, 40]],
  [[-120, 50, 34], [120, 50, 34]],
  [[-90, 70, 28], [90, -240, 28]],
  [[-110, -20, 30], [110, -150, 30], [-110, -280, 30]],
];

const ladder = ('add10 larger make10 sub10 three add20 sub20 half times factor add100 sub100 timesplus fracsame div tenths rest add1000 mul1 rect hundredths straight order mixed mul2 div3 '
  + 'reduce percent divisor triangle mean decmul fracadd ratio findx speed fracmul fracdiv circle negadd subst negmul linear negpow collect powers slope polygon median linfun dice system '
  + 'expand parabola rootout factorize quadratic rootadd pythagoras special choose vertex inequality identity cosine sequence dot fracpow log radian sigma derive integral '
  + 'ipower modulus limitsin complex limitinf chain areas product endless').split(' ');

const deep = [
  ['-5', '-frac(1,2)', '-2^2', '(-3)^2', '2^3', '0', 'frac(7,2)', '(-2)^3', '-1.5', '6'],
  ['root(5)', '2', '3', 'root(11)', '2root(3)', '4', 'root(2)', '1', 'root(29)', '3root(2)', '5', 'frac(root(2),2)'],
  ['sin(deg(30))', 'cos(deg(30))', 'tan(deg(60))', '0', 'cos(deg(120))', 'tan(deg(45))', 'abs(-3)', 'comb(4,2)', '-1', 'root(6)'],
  ['log(2,8)', 'log(3,3)', '4^(frac(1,2))', '2^(-1)', 'log(10,1)', 'log(2,30)', '27^(frac(2,3))', 'log(2,frac(1,2))', 'root(2)', '2^3'],
  ['e', 'pi', 'ln(e)', 'e^2', 'ln(1)', 'frac(1,e)', 'root(3)', 'ln(frac(1,e))', 'e^0+1', 'frac(pi,2)', '6'],
];
const parts = ['frac(1,2)', 'frac(1,3)', 'frac(2,3)', 'frac(1,4)', 'frac(3,4)', 'frac(1,5)', 'frac(2,5)', 'frac(4,5)', '0.3', '0.6', '0.45', '0.9', '0.7', '0.15', 'pct(35)', 'pct(55)', 'pct(85)'];

export default { weapons, foes, modes, plans, ladder, parts, deep } satisfies Tables;

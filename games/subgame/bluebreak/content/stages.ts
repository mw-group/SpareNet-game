// Bluebreak, the eight places: which machines come and when, and the big machine at each end. The platform hands a
// place out when the one before is blue. How a machine flies and shoots stands in ../stages.ts, by name.
// Speeds are pixels per second, angles radians. After a change: node check-stages.mjs, node check-limits.mjs.

import type { Kind, Stage, Wave, Way } from '../stages';

/** Rows of the sheet (see bullets.ts) and the colours in them. */
const BEAD = 0, RING = 4, SEED = 8, ROSE = 0, AMBER = 1, VIOLET = 2;
const w = (at: number, kind: string, way: Way, x: number, more: Partial<Wave> = {}): Wave => ({ at: at, kind: kind, way: way, x: x, ...more });

/** The machines: life, size, speed, points, seconds to the first attack and between attacks, and how many there are at most. */
const K: Record<string, Kind> = {
  brolly: { hp: 3, r: 32, speed: 150, points: 200, first: 0.9, every: 2.4, times: 2 },
  can: { hp: 15, r: 40, speed: 120, points: 700, first: 1.1, every: 1.7 },
  buoy: { hp: 10, r: 36, speed: 85, points: 500, first: 1, every: 2.3 },
  gull: { hp: 4, r: 34, speed: 190, points: 300, first: 0.5, every: 0.75 },
  pinwheel: { hp: 9, r: 38, speed: 95, points: 500, first: 0.7, every: 0.34 },
  kite: { hp: 16, r: 40, speed: 120, points: 800, first: 1, every: 1.5 },
  flake: { hp: 9, r: 36, speed: 100, points: 500, first: 0.9, every: 2 },
  blower: { hp: 22, r: 42, speed: 110, points: 900, first: 1, every: 1.5 },
  lens: { hp: 14, r: 38, speed: 120, points: 800, first: 1, every: 1.8 },
  scarab: { hp: 16, r: 40, speed: 110, points: 800, first: 0.8, every: 1.9 },
  coil: { hp: 17, r: 38, speed: 120, points: 900, first: 1, every: 1.4 },
  cloud: { hp: 28, r: 46, speed: 100, points: 1100, first: 1, every: 0.46 },
  ray: { hp: 18, r: 46, speed: 125, points: 1000, first: 0.5, every: 0.24 },
  shell: { hp: 18, r: 40, speed: 85, points: 1000, first: 0.7, every: 0.12 },
  clockbird: { hp: 14, r: 38, speed: 165, points: 1000, first: 0.7, every: 1.6 },
  vane: { hp: 30, r: 42, speed: 110, points: 1300, first: 1, every: 0.36 },
  bellows: { hp: 170, r: 64, speed: 100, points: 5000, first: 1.4, every: 1.15 },
  balloon: { hp: 9, r: 46, speed: 75, points: 500 },
};
const kinds = (...names: string[]): Record<string, Kind> => Object.fromEntries(names.map((n) => [n, K[n]]));

const stages: Stage[] = [
  {
    until: 78, mark: 41,
    news: ['It has rained for forty days.\nThe rice cannot breathe.', '雨はもう四十日。\n苗が息をできずにいる。', '雨下了四十天，\n稻苗喘不过气来。'],
    kinds: kinds('brolly', 'balloon', 'can', 'bellows'),
    waves: [
      w(2.5, 'brolly', 'fall', -200, { n: 5, gap: 0.6, dx: 40 }), w(6.5, 'brolly', 'fall', 200, { n: 5, gap: 0.6, dx: -40 }), w(11, 'balloon', 'drop', -120, { gift: 'badge' }),
      w(12, 'brolly', 'fall', -260, { n: 8, gap: 0.45, mirror: true, dx: 25 }), w(17, 'can', 'hover', 0, { y: 400, hold: 8 }), w(20, 'brolly', 'dive', -240, { n: 6, gap: 0.5, dx: 96 }),
      w(26, 'can', 'hover', -170, { n: 2, gap: 0.3, dx: 340, y: 420, hold: 8 }), w(30, 'brolly', 'arc', -430, { n: 7, gap: 0.35, y: 360 }), w(34, 'balloon', 'drop', 150, { gift: 'badge' }),
      w(35, 'brolly', 'arc', 430, { n: 7, gap: 0.35, y: 300 }), w(41, 'brolly', 'fall', 0, { n: 9, gap: 0.4, dx: 32, mirror: true }), w(45, 'can', 'hover', -200, { n: 3, gap: 0.5, dx: 200, y: 440, dy: -30, hold: 9 }),
      w(53, 'balloon', 'drop', 0, { gift: 'bomb' }), w(54, 'bellows', 'hover', 0, { y: 380, hold: 16, gift: 'badge' }), w(60, 'brolly', 'arc', -430, { n: 5, gap: 0.5, y: 260 }), w(65, 'brolly', 'arc', 430, { n: 5, gap: 0.5, y: 260 }),
      w(71, 'brolly', 'dive', 260, { n: 7, gap: 0.35, dx: -86 }),
    ],
    boss: { r: 128, phases: [{ hp: 560, attacks: [['taps'], ['sway', 110]] }, { hp: 620, attacks: [['sprinkler'], ['aimed', SEED + AMBER, 3, 0.3, 230, 1.6]] }, { hp: 700, attacks: [['curtain'], ['aimed', BEAD + ROSE, 7, 1.1, 150, 1.7], ['sway', 80, 3]] }] },
  },
  {
    until: 82, mark: 40,
    news: ['No ship has come in for a week.\nSomebody keeps making fog.', '船が一週間入ってこない。\n誰かが霧を作りつづけている。', '一星期没有船进港，\n有东西一直在造雾。'],
    kinds: kinds('gull', 'buoy', 'balloon', 'can', 'brolly', 'bellows'),
    waves: [
      w(2.5, 'gull', 'arc', -430, { n: 6, gap: 0.45, y: 420 }), w(6, 'gull', 'arc', 430, { n: 6, gap: 0.45, y: 360 }), w(10, 'buoy', 'fall', -180, { n: 2, gap: 0.5, dx: 360 }), w(12, 'balloon', 'drop', 60, { gift: 'badge' }),
      w(15, 'buoy', 'fall', 0, { n: 3, gap: 1.6, dx: 130, mirror: true }), w(21, 'gull', 'arc', -430, { n: 9, gap: 0.35, y: 450, mirror: true }), w(25, 'can', 'hover', -190, { n: 2, gap: 0.3, dx: 380, y: 410, hold: 9 }),
      w(31, 'buoy', 'fall', -240, { n: 4, gap: 0.7, dx: 160 }), w(35, 'balloon', 'drop', -160, { gift: 'badge' }), w(40, 'brolly', 'dive', -250, { n: 8, gap: 0.3, dx: 70 }), w(44, 'gull', 'arc', 430, { n: 8, gap: 0.4, y: 440 }),
      w(48, 'balloon', 'drop', 180, { gift: 'bomb' }), w(49, 'bellows', 'hover', -110, { y: 400, hold: 15, gift: 'badge' }), w(54, 'buoy', 'fall', 220, { n: 3, gap: 2.4, dx: -60 }), w(63, 'can', 'hover', -210, { n: 3, gap: 0.4, dx: 210, y: 430, hold: 9 }),
      w(68, 'gull', 'arc', -430, { n: 10, gap: 0.35, y: 400, mirror: true }), w(74, 'buoy', 'fall', -120, { n: 3, gap: 0.4, dx: 120 }),
    ],
    boss: { r: 130, phases: [{ hp: 640, attacks: [['lamp'], ['horns', 11, 1.7]] }, { hp: 700, attacks: [['horns', 24, 0.72], ['sway', 130]] }, { hp: 800, attacks: [['fog'], ['aimed', SEED + AMBER, 3, 0.4, 215, 1.6]] }] },
  },
  {
    until: 84, mark: 42,
    news: ['The wind has taken the washing,\nthe roofs and two goats.', '洗濯物も屋根も、ヤギ二匹も、\n風が持っていった。', '大风卷走了衣服、屋顶，\n还有两只山羊。'],
    kinds: kinds('pinwheel', 'gull', 'balloon', 'kite', 'bellows'),
    waves: [
      w(2.5, 'pinwheel', 'fall', -160, { n: 2, gap: 0.8, dx: 320 }), w(7, 'gull', 'arc', 430, { n: 7, gap: 0.4, y: 400 }), w(11, 'pinwheel', 'fall', 0, { n: 3, gap: 1, dx: 140, mirror: true }), w(13, 'balloon', 'drop', -200, { gift: 'badge' }),
      w(17, 'kite', 'hover', -180, { n: 2, gap: 0.4, dx: 360, y: 420, hold: 9 }), w(22, 'pinwheel', 'fall', -60, { n: 2, gap: 2, dx: 120 }), w(28, 'kite', 'hover', -220, { n: 3, gap: 0.5, dx: 220, y: 440, dy: -20, hold: 9 }),
      w(35, 'gull', 'arc', -430, { n: 10, gap: 0.3, y: 380, mirror: true }), w(38, 'balloon', 'drop', 100, { gift: 'badge' }), w(42, 'pinwheel', 'fall', -240, { n: 5, gap: 0.8, dx: 120 }), w(50, 'balloon', 'drop', -60, { gift: 'bomb' }),
      w(51, 'bellows', 'hover', 120, { y: 410, hold: 15, gift: 'badge' }), w(53, 'kite', 'hover', -220, { y: 440, hold: 10 }), w(60, 'pinwheel', 'fall', -200, { n: 3, gap: 1.6, dx: 60 }), w(68, 'kite', 'hover', -240, { n: 4, gap: 0.3, dx: 160, y: 430, hold: 9 }),
      w(75, 'gull', 'arc', 430, { n: 9, gap: 0.3, y: 440 }),
    ],
    boss: { r: 120, phases: [{ hp: 700, attacks: [['arms', 4, SEED + ROSE, 185, 0.062, 0.075]] }, { hp: 780, attacks: [['petals', 11, BEAD + ROSE, 1.25], ['sway', 120]] }, { hp: 860, attacks: [['gust'], ['arms', 5, BEAD + AMBER, 145, 0.17, 0.13]] }] },
  },
  {
    until: 86, mark: 43,
    news: ['Winter was over in March.\nThe pass did not hear of it.', '冬は三月に終わったはず。\n峠には知らせが届いていない。', '冬天三月就过去了，\n山口好像没接到通知。'],
    kinds: kinds('flake', 'blower', 'balloon', 'pinwheel', 'bellows', 'kite'),
    waves: [
      w(2.5, 'flake', 'fall', -200, { n: 4, gap: 0.8, dx: 130 }), w(8, 'blower', 'hover', 0, { y: 430, hold: 9 }), w(12, 'flake', 'fall', 200, { n: 3, gap: 1, dx: -200 }), w(14, 'balloon', 'drop', 160, { gift: 'badge' }),
      w(18, 'blower', 'hover', -200, { n: 2, gap: 0.5, dx: 400, y: 440, hold: 10 }), w(24, 'pinwheel', 'fall', 0, { n: 2, gap: 2, dx: 90, mirror: true }), w(30, 'flake', 'arc', -430, { n: 5, gap: 0.8, y: 420 }), w(36, 'balloon', 'drop', -160, { gift: 'badge' }),
      w(37, 'flake', 'arc', 430, { n: 5, gap: 0.8, y: 360 }), w(43, 'blower', 'hover', -210, { n: 3, gap: 0.4, dx: 210, y: 450, dy: -20, hold: 10 }), w(50, 'balloon', 'drop', 0, { gift: 'heart' }), w(53, 'bellows', 'hover', 0, { y: 400, hold: 16, gift: 'bomb' }),
      w(57, 'flake', 'fall', -260, { n: 4, gap: 2, dx: 520, mirror: false }), w(66, 'kite', 'hover', -190, { n: 2, gap: 0.3, dx: 380, y: 420, hold: 9 }), w(70, 'flake', 'fall', -160, { n: 5, gap: 0.6, dx: 80 }), w(77, 'pinwheel', 'fall', -200, { n: 3, gap: 0.3, dx: 200 }),
    ],
    boss: { r: 130, phases: [{ hp: 760, attacks: [['snowfall', 0.042], ['aimed', SEED + ROSE, 5, 0.7, 220, 1.3], ['sway', 120]] }, { hp: 840, attacks: [['crystal']] }, { hp: 940, attacks: [['snowfall', 0.1], ['blowers'], ['sway', 60, 3]] }] },
  },
  {
    until: 88, mark: 44,
    news: ['The sun stands at noon\nand will not go home.', 'お日さまが正午で止まったまま、\n帰ろうとしない。', '太阳停在正午，\n怎么也不肯回家。'],
    kinds: kinds('scarab', 'lens', 'balloon', 'flake', 'blower', 'bellows'),
    waves: [
      w(2.5, 'scarab', 'fall', -170, { n: 3, gap: 0.8, dx: 170 }), w(8, 'lens', 'hover', -200, { n: 2, gap: 0.6, dx: 400, y: 430, hold: 9 }), w(13, 'balloon', 'drop', 0, { gift: 'badge' }), w(15, 'scarab', 'arc', -430, { n: 5, gap: 0.8, y: 400 }),
      w(21, 'lens', 'hover', -220, { n: 3, gap: 0.5, dx: 220, y: 450, dy: -20, hold: 9 }), w(27, 'flake', 'fall', -120, { n: 3, gap: 1, dx: 120 }), w(32, 'scarab', 'arc', 430, { n: 6, gap: 0.7, y: 440 }), w(37, 'balloon', 'drop', -190, { gift: 'badge' }),
      w(39, 'blower', 'hover', 0, { y: 430, hold: 8 }), w(44, 'lens', 'hover', -260, { n: 4, gap: 0.4, dx: 173, y: 440, hold: 10 }), w(51, 'balloon', 'drop', 200, { gift: 'bomb' }), w(53, 'bellows', 'hover', -150, { n: 2, gap: 6, dx: 300, y: 410, hold: 15, gift: 'badge' }),
      w(66, 'scarab', 'fall', -240, { n: 5, gap: 0.6, dx: 120 }), w(73, 'lens', 'hover', -150, { n: 3, gap: 0.3, dx: 150, y: 430, hold: 8 }), w(79, 'scarab', 'arc', -430, { n: 6, gap: 0.5, y: 380, mirror: true }),
    ],
    boss: { r: 132, phases: [{ hp: 820, attacks: [['walls'], ['burn']] }, { hp: 900, attacks: [['sunflower', 0.042, 135]] }, { hp: 1000, attacks: [['flares'], ['sunflower', 0.085, 120], ['aimed', SEED + ROSE, 3, 0.24, 300, 1.5]] }] },
  },
  {
    until: 90, mark: 45,
    news: ['Nobody in the city has slept.\nThe thunder plays all night.', '都では誰も眠れない。\n雷が一晩じゅう鳴らしている。', '全城的人都没睡好，\n雷声响了一整夜。'],
    kinds: kinds('coil', 'gull', 'cloud', 'balloon', 'scarab', 'bellows', 'lens'),
    waves: [
      w(2.5, 'coil', 'hover', -180, { n: 2, gap: 0.5, dx: 360, y: 430, hold: 8 }), w(7, 'gull', 'arc', -430, { n: 8, gap: 0.3, y: 420, mirror: true }), w(11, 'cloud', 'hover', 0, { y: 440, hold: 9 }), w(14, 'balloon', 'drop', -120, { gift: 'badge' }),
      w(17, 'coil', 'fall', -200, { n: 3, gap: 1.2, dx: 200 }), w(23, 'cloud', 'hover', -200, { n: 2, gap: 0.5, dx: 400, y: 430, hold: 10 }), w(28, 'scarab', 'arc', 430, { n: 4, gap: 0.9, y: 360 }), w(34, 'coil', 'hover', -230, { n: 3, gap: 0.4, dx: 230, y: 450, dy: -25, hold: 9 }),
      w(39, 'balloon', 'drop', 170, { gift: 'badge' }), w(45, 'cloud', 'hover', -230, { n: 3, gap: 0.6, dx: 230, y: 440, hold: 10 }), w(52, 'balloon', 'drop', 0, { gift: 'bomb' }), w(54, 'bellows', 'hover', 0, { y: 390, hold: 17, gift: 'badge' }),
      w(58, 'coil', 'hover', -250, { n: 2, gap: 0.4, dx: 500, y: 460, hold: 11 }), w(70, 'lens', 'hover', -120, { n: 2, gap: 0.3, dx: 240, y: 430, hold: 8 }), w(74, 'cloud', 'fall', -200, { n: 3, gap: 0.8, dx: 200 }), w(81, 'coil', 'fall', -120, { n: 3, gap: 0.5, dx: 120 }),
    ],
    boss: { r: 132, phases: [{ hp: 880, attacks: [['pipes'], ['aimed', BEAD + ROSE, 5, 0.9, 170, 1.8]] }, { hp: 960, attacks: [['lightning'], ['sway', 100]] }, { hp: 1080, attacks: [['bursts', 18, 0.62], ['pipes']] }] },
  },
  {
    until: 92, mark: 46,
    news: ['A typhoon that turns on one spot.\nSomething sits in its eye.', 'ひとつ所で回りつづける台風。\n目の中に、何かがいる。', '台风在原地打转，\n风眼里坐着什么东西。'],
    kinds: kinds('ray', 'shell', 'balloon', 'cloud', 'coil', 'bellows'),
    waves: [
      w(2.5, 'ray', 'arc', -430, { n: 3, gap: 1.6, y: 430 }), w(8, 'shell', 'fall', 0, { n: 2, gap: 2, dx: 160, mirror: true }), w(14, 'balloon', 'drop', -200, { gift: 'badge' }), w(15, 'ray', 'arc', 430, { n: 4, gap: 1.3, y: 400 }),
      w(22, 'shell', 'fall', -180, { n: 3, gap: 1.2, dx: 180 }), w(29, 'cloud', 'hover', -200, { n: 2, gap: 0.4, dx: 400, y: 440, hold: 9 }), w(33, 'ray', 'arc', -430, { n: 4, gap: 1.2, y: 360, mirror: true }), w(40, 'balloon', 'drop', 120, { gift: 'badge' }),
      w(41, 'coil', 'hover', -160, { n: 2, gap: 0.4, dx: 320, y: 430, hold: 8 }), w(46, 'shell', 'fall', -240, { n: 4, gap: 1, dx: 160 }), w(54, 'balloon', 'drop', 0, { gift: 'heart' }), w(56, 'bellows', 'hover', -160, { n: 2, gap: 1, dx: 320, y: 420, hold: 18, gift: 'bomb' }),
      w(64, 'ray', 'arc', 430, { n: 3, gap: 2, y: 300 }), w(74, 'shell', 'fall', -120, { n: 3, gap: 0.6, dx: 120 }), w(80, 'ray', 'arc', -430, { n: 5, gap: 0.9, y: 430, mirror: true }),
    ],
    boss: { r: 130, phases: [{ hp: 940, attacks: [['whirl', 1, SEED + ROSE, 0.14, 7]] }, { hp: 1020, attacks: [['whirl', 1, BEAD + ROSE, 0.22, 6], ['whirl', -1, BEAD + AMBER, 0.22, 6]] }, { hp: 1140, attacks: [['doors'], ['aimed', SEED + AMBER, 3, 0.35, 250, 1.6]] }] },
  },
  {
    until: 94, mark: 47,
    news: ['Above the clouds the great clock\nstill orders weather for everyone.', '雲の上では大時計が、\nみんなの天気を注文しつづけている。', '云层上面，那座大钟\n还在给所有人安排天气。'],
    kinds: kinds('clockbird', 'vane', 'balloon', 'flake', 'coil', 'bellows', 'shell'),
    waves: [
      w(2.5, 'clockbird', 'arc', -430, { n: 5, gap: 0.7, y: 430 }), w(8, 'vane', 'hover', 0, { y: 430, hold: 9 }), w(12, 'clockbird', 'arc', 430, { n: 6, gap: 0.6, y: 380 }), w(15, 'balloon', 'drop', 200, { gift: 'badge' }),
      w(19, 'vane', 'hover', -200, { n: 2, gap: 0.6, dx: 400, y: 440, hold: 10 }), w(26, 'flake', 'fall', -200, { n: 5, gap: 0.6, dx: 100 }), w(31, 'coil', 'hover', -220, { n: 3, gap: 0.4, dx: 220, y: 440, hold: 9 }), w(38, 'clockbird', 'arc', -430, { n: 8, gap: 0.5, y: 420, mirror: true }),
      w(41, 'balloon', 'drop', -100, { gift: 'badge' }), w(47, 'vane', 'hover', -230, { n: 3, gap: 0.6, dx: 230, y: 440, hold: 11 }), w(55, 'balloon', 'drop', 80, { gift: 'bomb' }), w(57, 'bellows', 'hover', -170, { n: 2, gap: 0.6, dx: 340, y: 420, hold: 18, gift: 'badge' }),
      w(66, 'shell', 'fall', 0, { n: 3, gap: 1.6, dx: 110, mirror: true }), w(76, 'clockbird', 'arc', 430, { n: 8, gap: 0.45, y: 440, mirror: true }), w(80, 'coil', 'hover', -120, { n: 2, gap: 0.3, dx: 240, y: 440, hold: 8 }), w(84, 'balloon', 'drop', 0, { gift: 'bomb' }),
    ],
    boss: { r: 135, phases: [
      { hp: 800, attacks: [['curtain'], ['aimed', BEAD + ROSE, 9, 1.4, 160, 1.5]] }, { hp: 860, attacks: [['petals', 10, BEAD + ROSE, 1.2], ['sway', 110]] }, { hp: 900, attacks: [['crystal'], ['snowfall', 0.16]] },
      { hp: 980, attacks: [['sunflower', 0.045, 140], ['aimed', SEED + ROSE, 3, 0.2, 310, 1.5]] }, { hp: 1150, attacks: [['hands']] }, { hp: 1200, attacks: [['hours'], ['aimed', SEED + VIOLET, 5, 0.6, 210, 1.7]] } ] },
  },
];
export default stages;

/** One place at a time. */
export const batch = 1;
/** The most that can be scored in each place, two planes included: what check-limits.mjs counts, rounded up. */
const SCORES = [1_050_000, 1_350_000, 1_650_000, 1_500_000, 1_600_000, 1_500_000, 2_000_000, 3_100_000];
/** The ranking holds the running total of one flight from place to place. Whoever goes on after losing begins right before the big machine. */
export const limits = SCORES.map((score, i) => ({ score: score, seconds: 10, rank: SCORES.slice(0, i + 1).reduce((a, b) => a + b) }));

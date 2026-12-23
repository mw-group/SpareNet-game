// Bluebreak, the eight places: the machines and how they attack, when they come, and the big machine at each end.
// Speeds are pixels per second, angles radians (down is -PI/2). The level changes counts, speeds and waits: see sim.ts.

import { BEAD, DROP, RING, SEED } from './bullets';
import type { Attack, Foe, Sim } from './sim';

const PI = Math.PI, DOWN = -PI / 2, TAU = PI * 2;
/** Colours on the sheet. */
const ROSE = 0, AMBER = 1, VIOLET = 2, RED = 3;

/**
 * How a machine flies: 'fall' sinks in a slow wave, 'drop' straight down, 'dive' rushes at the end towards the plane,
 * 'arc' crosses the sky from side to side, 'hover' comes to a height, stays for `hold` seconds and leaves upwards.
 */
export type Way = 'fall' | 'drop' | 'dive' | 'arc' | 'hover';
export interface Kind {
  hp: number; r: number; speed: number; points: number;
  /** Seconds to the first attack and between attacks, and how many there are at most. */
  first?: number; every?: number; times?: number;
  attack?: (s: Sim, f: Foe) => void;
}
export interface Wave {
  /** Seconds since the beginning of the stage. */
  at: number; kind: string; way: Way; x: number;
  /** How many, how far apart in time and place; `mirror` puts every second one on the other side. */
  n?: number; gap?: number; dx?: number; dy?: number; mirror?: boolean;
  /** Height at which it hovers or crosses. */
  y?: number; hold?: number; side?: number;
  /** What the last one leaves behind. */
  gift?: string;
}

export const KINDS: Record<string, Kind> = {
  // Terraces
  brolly: { hp: 3, r: 32, speed: 150, points: 200, first: 0.9, every: 2.4, times: 2, attack: (s, f) => s.one(BEAD + ROSE, f.x, f.y, s.aim(f.x, f.y), 190) },
  can: { hp: 15, r: 40, speed: 120, points: 700, first: 1.1, every: 1.7, attack: (s, f) => s.fan(DROP + VIOLET, f.x, f.y - 30, DOWN, 5, 0.9, 120, { push: 120, to: 300 }) },
  // Harbour
  buoy: { hp: 10, r: 36, speed: 85, points: 500, first: 1, every: 2.3, attack: (s, f) => s.ring(RING + AMBER, f.x, f.y, 10, 120, f.shots * 0.3) },
  gull: { hp: 4, r: 34, speed: 190, points: 300, first: 0.5, every: 0.75, attack: (s, f) => s.one(SEED + ROSE, f.x, f.y - 16, DOWN + f.side * 0.12, 210) },
  // Hills
  pinwheel: { hp: 9, r: 38, speed: 95, points: 500, first: 0.7, every: 0.34, attack: (s, f) => { f.spin += 0.42; s.ring(BEAD + VIOLET, f.x, f.y, 3, 135, f.spin); } },
  kite: { hp: 16, r: 40, speed: 120, points: 800, first: 1, every: 1.5, attack: (s, f) => { const a = s.aim(f.x, f.y); for (const k of [-1, 1]) s.row(SEED + ROSE, f.x, f.y, a + k * 0.7, 3, 150, 220, { turn: -k * 0.62, turns: 2.1 }); } },
  // Pass
  flake: { hp: 9, r: 36, speed: 100, points: 500, first: 0.9, every: 2, attack: (s, f) => { s.ring(BEAD + AMBER, f.x, f.y, 6, 105, f.shots * 0.5); s.ring(BEAD + ROSE, f.x, f.y, 6, 155, f.shots * 0.5); } },
  blower: { hp: 22, r: 42, speed: 110, points: 900, first: 1, every: 1.5, attack: (s, f) => { const a = s.aim(f.x, f.y); for (let i = s.level === 0 ? 4 : 7; i > 0; i--) s.one(BEAD + VIOLET, f.x, f.y - 20, a + s.range(-0.55, 0.55), s.range(110, 230)); } },
  // Desert
  lens: { hp: 14, r: 38, speed: 120, points: 800, first: 1, every: 1.8, attack: (s, f) => s.row(SEED + RED, f.x, f.y, s.aim(f.x, f.y), 7, 170, 340) },
  scarab: { hp: 16, r: 40, speed: 110, points: 800, first: 0.8, every: 1.9, attack: (s, f) => { s.ring(RING + AMBER, f.x, f.y, 9, 60, f.shots * 0.35, { push: 90, to: 210 }); } },
  // City
  coil: { hp: 17, r: 38, speed: 120, points: 900, first: 1, every: 1.4, attack: (s, f) => { const a = s.aim(f.x, f.y); for (const k of [-1, 1]) for (let i = 0; i < 3; i++) s.one(SEED + VIOLET, f.x, f.y, a + k * 0.5 + i * k * 0.08, 190 + i * 25, { turn: -k * 1.1, turns: 0.9 }); } },
  cloud: { hp: 28, r: 46, speed: 100, points: 1100, first: 1, every: 0.46, attack: (s, f) => { if (f.shots % 7 > 4) return; for (const k of [-1, 0, 1]) s.one(DROP + AMBER, f.x + k * 30, f.y - 34, DOWN, 170, { push: 160, to: 330 }); } },
  // Sea
  ray: { hp: 18, r: 46, speed: 125, points: 1000, first: 0.5, every: 0.24, attack: (s, f) => { f.spin += 0.3; for (const k of [-1, 1]) s.one(SEED + ROSE, f.x + k * 40, f.y, DOWN + k * Math.sin(f.spin) * 0.9, 170); } },
  shell: { hp: 18, r: 40, speed: 85, points: 1000, first: 0.7, every: 0.12, attack: (s, f) => { f.spin += 0.52; if (s.level > 0 || f.shots % 2) s.one(BEAD + AMBER, f.x, f.y, f.spin, 130); } },
  // Weather Office
  clockbird: { hp: 14, r: 38, speed: 165, points: 1000, first: 0.7, every: 1.6, attack: (s, f) => s.ring(BEAD + ROSE, f.x, f.y, 12, 140, f.shots * 0.13) },
  vane: { hp: 30, r: 42, speed: 110, points: 1300, first: 1, every: 0.36, attack: (s, f) => { f.spin += 0.23; s.ring(SEED + VIOLET, f.x, f.y, 4, 175, f.spin); } },
  // Everywhere
  bellows: { hp: 170, r: 64, speed: 100, points: 5000, first: 1.4, every: 1.15, attack: (s, f) => {
    if (f.shots % 4 < 3) for (const k of [-1, 1]) s.fan(BEAD + ROSE, f.x + k * 44, f.y - 50, DOWN + k * 0.25, 5, 0.9 - (f.shots % 4) * 0.2, 150 + (f.shots % 4) * 25);
    else s.ring(RING + VIOLET, f.x, f.y, 20, 125, s.random());
  } },
  balloon: { hp: 9, r: 46, speed: 75, points: 500 },
};

const w = (at: number, kind: string, way: Way, x: number, more: Partial<Wave> = {}): Wave => ({ at: at, kind: kind, way: way, x: x, ...more });
/** `until`: when the waves are over. `mark`: where one goes on after losing in the second half. */
export const STAGES: { until: number; mark: number; waves: Wave[] }[] = [
  { until: 78, mark: 41, waves: [
    w(2.5, 'brolly', 'fall', -200, { n: 5, gap: 0.6, dx: 40 }), w(6.5, 'brolly', 'fall', 200, { n: 5, gap: 0.6, dx: -40 }), w(11, 'balloon', 'drop', -120, { gift: 'badge' }),
    w(12, 'brolly', 'fall', -260, { n: 8, gap: 0.45, mirror: true, dx: 25 }), w(17, 'can', 'hover', 0, { y: 400, hold: 8 }), w(20, 'brolly', 'dive', -240, { n: 6, gap: 0.5, dx: 96 }),
    w(26, 'can', 'hover', -170, { n: 2, gap: 0.3, dx: 340, y: 420, hold: 8 }), w(30, 'brolly', 'arc', -430, { n: 7, gap: 0.35, y: 360 }), w(34, 'balloon', 'drop', 150, { gift: 'badge' }),
    w(35, 'brolly', 'arc', 430, { n: 7, gap: 0.35, y: 300 }), w(41, 'brolly', 'fall', 0, { n: 9, gap: 0.4, dx: 32, mirror: true }), w(45, 'can', 'hover', -200, { n: 3, gap: 0.5, dx: 200, y: 440, dy: -30, hold: 9 }),
    w(53, 'balloon', 'drop', 0, { gift: 'bomb' }), w(54, 'bellows', 'hover', 0, { y: 380, hold: 16, gift: 'badge' }), w(60, 'brolly', 'arc', -430, { n: 5, gap: 0.5, y: 260 }), w(65, 'brolly', 'arc', 430, { n: 5, gap: 0.5, y: 260 }),
    w(71, 'brolly', 'dive', 260, { n: 7, gap: 0.35, dx: -86 }) ] },
  { until: 82, mark: 40, waves: [
    w(2.5, 'gull', 'arc', -430, { n: 6, gap: 0.45, y: 420 }), w(6, 'gull', 'arc', 430, { n: 6, gap: 0.45, y: 360 }), w(10, 'buoy', 'fall', -180, { n: 2, gap: 0.5, dx: 360 }), w(12, 'balloon', 'drop', 60, { gift: 'badge' }),
    w(15, 'buoy', 'fall', 0, { n: 3, gap: 1.6, dx: 130, mirror: true }), w(21, 'gull', 'arc', -430, { n: 9, gap: 0.35, y: 450, mirror: true }), w(25, 'can', 'hover', -190, { n: 2, gap: 0.3, dx: 380, y: 410, hold: 9 }),
    w(31, 'buoy', 'fall', -240, { n: 4, gap: 0.7, dx: 160 }), w(35, 'balloon', 'drop', -160, { gift: 'badge' }), w(40, 'brolly', 'dive', -250, { n: 8, gap: 0.3, dx: 70 }), w(44, 'gull', 'arc', 430, { n: 8, gap: 0.4, y: 440 }),
    w(48, 'balloon', 'drop', 180, { gift: 'bomb' }), w(49, 'bellows', 'hover', -110, { y: 400, hold: 15, gift: 'badge' }), w(54, 'buoy', 'fall', 220, { n: 3, gap: 2.4, dx: -60 }), w(63, 'can', 'hover', -210, { n: 3, gap: 0.4, dx: 210, y: 430, hold: 9 }),
    w(68, 'gull', 'arc', -430, { n: 10, gap: 0.35, y: 400, mirror: true }), w(74, 'buoy', 'fall', -120, { n: 3, gap: 0.4, dx: 120 }) ] },
  { until: 84, mark: 42, waves: [
    w(2.5, 'pinwheel', 'fall', -160, { n: 2, gap: 0.8, dx: 320 }), w(7, 'gull', 'arc', 430, { n: 7, gap: 0.4, y: 400 }), w(11, 'pinwheel', 'fall', 0, { n: 3, gap: 1, dx: 140, mirror: true }), w(13, 'balloon', 'drop', -200, { gift: 'badge' }),
    w(17, 'kite', 'hover', -180, { n: 2, gap: 0.4, dx: 360, y: 420, hold: 9 }), w(22, 'pinwheel', 'fall', -60, { n: 2, gap: 2, dx: 120 }), w(28, 'kite', 'hover', -220, { n: 3, gap: 0.5, dx: 220, y: 440, dy: -20, hold: 9 }),
    w(35, 'gull', 'arc', -430, { n: 10, gap: 0.3, y: 380, mirror: true }), w(38, 'balloon', 'drop', 100, { gift: 'badge' }), w(42, 'pinwheel', 'fall', -240, { n: 5, gap: 0.8, dx: 120 }), w(50, 'balloon', 'drop', -60, { gift: 'bomb' }),
    w(51, 'bellows', 'hover', 120, { y: 410, hold: 15, gift: 'badge' }), w(53, 'kite', 'hover', -220, { y: 440, hold: 10 }), w(60, 'pinwheel', 'fall', -200, { n: 3, gap: 1.6, dx: 60 }), w(68, 'kite', 'hover', -240, { n: 4, gap: 0.3, dx: 160, y: 430, hold: 9 }),
    w(75, 'gull', 'arc', 430, { n: 9, gap: 0.3, y: 440 }) ] },
  { until: 86, mark: 43, waves: [
    w(2.5, 'flake', 'fall', -200, { n: 4, gap: 0.8, dx: 130 }), w(8, 'blower', 'hover', 0, { y: 430, hold: 9 }), w(12, 'flake', 'fall', 200, { n: 3, gap: 1, dx: -200 }), w(14, 'balloon', 'drop', 160, { gift: 'badge' }),
    w(18, 'blower', 'hover', -200, { n: 2, gap: 0.5, dx: 400, y: 440, hold: 10 }), w(24, 'pinwheel', 'fall', 0, { n: 2, gap: 2, dx: 90, mirror: true }), w(30, 'flake', 'arc', -430, { n: 5, gap: 0.8, y: 420 }), w(36, 'balloon', 'drop', -160, { gift: 'badge' }),
    w(37, 'flake', 'arc', 430, { n: 5, gap: 0.8, y: 360 }), w(43, 'blower', 'hover', -210, { n: 3, gap: 0.4, dx: 210, y: 450, dy: -20, hold: 10 }), w(50, 'balloon', 'drop', 0, { gift: 'heart' }), w(53, 'bellows', 'hover', 0, { y: 400, hold: 16, gift: 'bomb' }),
    w(57, 'flake', 'fall', -260, { n: 4, gap: 2, dx: 520, mirror: false }), w(66, 'kite', 'hover', -190, { n: 2, gap: 0.3, dx: 380, y: 420, hold: 9 }), w(70, 'flake', 'fall', -160, { n: 5, gap: 0.6, dx: 80 }), w(77, 'pinwheel', 'fall', -200, { n: 3, gap: 0.3, dx: 200 }) ] },
  { until: 88, mark: 44, waves: [
    w(2.5, 'scarab', 'fall', -170, { n: 3, gap: 0.8, dx: 170 }), w(8, 'lens', 'hover', -200, { n: 2, gap: 0.6, dx: 400, y: 430, hold: 9 }), w(13, 'balloon', 'drop', 0, { gift: 'badge' }), w(15, 'scarab', 'arc', -430, { n: 5, gap: 0.8, y: 400 }),
    w(21, 'lens', 'hover', -220, { n: 3, gap: 0.5, dx: 220, y: 450, dy: -20, hold: 9 }), w(27, 'flake', 'fall', -120, { n: 3, gap: 1, dx: 120 }), w(32, 'scarab', 'arc', 430, { n: 6, gap: 0.7, y: 440 }), w(37, 'balloon', 'drop', -190, { gift: 'badge' }),
    w(39, 'blower', 'hover', 0, { y: 430, hold: 8 }), w(44, 'lens', 'hover', -260, { n: 4, gap: 0.4, dx: 173, y: 440, hold: 10 }), w(51, 'balloon', 'drop', 200, { gift: 'bomb' }), w(53, 'bellows', 'hover', -150, { n: 2, gap: 6, dx: 300, y: 410, hold: 15, gift: 'badge' }),
    w(66, 'scarab', 'fall', -240, { n: 5, gap: 0.6, dx: 120 }), w(73, 'lens', 'hover', -150, { n: 3, gap: 0.3, dx: 150, y: 430, hold: 8 }), w(79, 'scarab', 'arc', -430, { n: 6, gap: 0.5, y: 380, mirror: true }) ] },
  { until: 90, mark: 45, waves: [
    w(2.5, 'coil', 'hover', -180, { n: 2, gap: 0.5, dx: 360, y: 430, hold: 8 }), w(7, 'gull', 'arc', -430, { n: 8, gap: 0.3, y: 420, mirror: true }), w(11, 'cloud', 'hover', 0, { y: 440, hold: 9 }), w(14, 'balloon', 'drop', -120, { gift: 'badge' }),
    w(17, 'coil', 'fall', -200, { n: 3, gap: 1.2, dx: 200 }), w(23, 'cloud', 'hover', -200, { n: 2, gap: 0.5, dx: 400, y: 430, hold: 10 }), w(28, 'scarab', 'arc', 430, { n: 4, gap: 0.9, y: 360 }), w(34, 'coil', 'hover', -230, { n: 3, gap: 0.4, dx: 230, y: 450, dy: -25, hold: 9 }),
    w(39, 'balloon', 'drop', 170, { gift: 'badge' }), w(45, 'cloud', 'hover', -230, { n: 3, gap: 0.6, dx: 230, y: 440, hold: 10 }), w(52, 'balloon', 'drop', 0, { gift: 'bomb' }), w(54, 'bellows', 'hover', 0, { y: 390, hold: 17, gift: 'badge' }),
    w(58, 'coil', 'hover', -250, { n: 2, gap: 0.4, dx: 500, y: 460, hold: 11 }), w(70, 'lens', 'hover', -120, { n: 2, gap: 0.3, dx: 240, y: 430, hold: 8 }), w(74, 'cloud', 'fall', -200, { n: 3, gap: 0.8, dx: 200 }), w(81, 'coil', 'fall', -120, { n: 3, gap: 0.5, dx: 120 }) ] },
  { until: 92, mark: 46, waves: [
    w(2.5, 'ray', 'arc', -430, { n: 3, gap: 1.6, y: 430 }), w(8, 'shell', 'fall', 0, { n: 2, gap: 2, dx: 160, mirror: true }), w(14, 'balloon', 'drop', -200, { gift: 'badge' }), w(15, 'ray', 'arc', 430, { n: 4, gap: 1.3, y: 400 }),
    w(22, 'shell', 'fall', -180, { n: 3, gap: 1.2, dx: 180 }), w(29, 'cloud', 'hover', -200, { n: 2, gap: 0.4, dx: 400, y: 440, hold: 9 }), w(33, 'ray', 'arc', -430, { n: 4, gap: 1.2, y: 360, mirror: true }), w(40, 'balloon', 'drop', 120, { gift: 'badge' }),
    w(41, 'coil', 'hover', -160, { n: 2, gap: 0.4, dx: 320, y: 430, hold: 8 }), w(46, 'shell', 'fall', -240, { n: 4, gap: 1, dx: 160 }), w(54, 'balloon', 'drop', 0, { gift: 'heart' }), w(56, 'bellows', 'hover', -160, { n: 2, gap: 1, dx: 320, y: 420, hold: 18, gift: 'bomb' }),
    w(64, 'ray', 'arc', 430, { n: 3, gap: 2, y: 300 }), w(74, 'shell', 'fall', -120, { n: 3, gap: 0.6, dx: 120 }), w(80, 'ray', 'arc', -430, { n: 5, gap: 0.9, y: 430, mirror: true }) ] },
  { until: 94, mark: 47, waves: [
    w(2.5, 'clockbird', 'arc', -430, { n: 5, gap: 0.7, y: 430 }), w(8, 'vane', 'hover', 0, { y: 430, hold: 9 }), w(12, 'clockbird', 'arc', 430, { n: 6, gap: 0.6, y: 380 }), w(15, 'balloon', 'drop', 200, { gift: 'badge' }),
    w(19, 'vane', 'hover', -200, { n: 2, gap: 0.6, dx: 400, y: 440, hold: 10 }), w(26, 'flake', 'fall', -200, { n: 5, gap: 0.6, dx: 100 }), w(31, 'coil', 'hover', -220, { n: 3, gap: 0.4, dx: 220, y: 440, hold: 9 }), w(38, 'clockbird', 'arc', -430, { n: 8, gap: 0.5, y: 420, mirror: true }),
    w(41, 'balloon', 'drop', -100, { gift: 'badge' }), w(47, 'vane', 'hover', -230, { n: 3, gap: 0.6, dx: 230, y: 440, hold: 11 }), w(55, 'balloon', 'drop', 80, { gift: 'bomb' }), w(57, 'bellows', 'hover', -170, { n: 2, gap: 0.6, dx: 340, y: 420, hold: 18, gift: 'badge' }),
    w(66, 'shell', 'fall', 0, { n: 3, gap: 1.6, dx: 110, mirror: true }), w(76, 'clockbird', 'arc', 430, { n: 8, gap: 0.45, y: 440, mirror: true }), w(80, 'coil', 'hover', -120, { n: 2, gap: 0.3, dx: 240, y: 440, hold: 8 }), w(84, 'balloon', 'drop', 0, { gift: 'bomb' }) ] },
];

// ───────── The big machines ─────────
// Every attack is a loop that says how long to wait. Several of them run side by side.

/** Glides from side to side. */
const sway = (wide: number, pause = 2.2, high = 390): Attack => function* (s, f) { for (let i = 0; ; i++) { f.pace = 0.7; f.tx = (i % 2 ? -1 : 1) * wide * (0.6 + 0.4 * s.random()); f.ty = high + s.range(-30, 30); yield pause; } };
const DEEP = 60;

/** Water runs from five taps; one gap wanders along. */
const taps: Attack = function* (s, f) { for (let i = 0; ; i++) { const open = 2 + Math.round(2 * Math.sin(i * 0.23)); for (let t = 0; t < 5; t++) if (t !== open) s.one(DROP + VIOLET, f.x + (t - 2) * 58, f.y - 110, DOWN + (t - 2) * 0.13, 110, { push: 150, to: 300 }); yield 0.17; } };
const sprinkler: Attack = function* (s, f) { for (let a = 0; ; a += 0.19) { s.ring(BEAD + ROSE, f.x, f.y - 40, 5, 135, a); yield 0.15; } };
const aimed = (look: number, n: number, arc: number, speed: number, pause: number): Attack => function* (s, f) { for (;;) { yield pause; s.tell('spray', f.x, f.y); s.fan(look, f.x, f.y - DEEP, s.aim(f.x, f.y - DEEP), n, arc, speed); } };
/** A curtain of rain over the whole width with a wandering gap. */
const curtain: Attack = function* (s) { let gap = 0; for (;;) { gap = Math.max(-250, Math.min(250, gap + s.range(-120, 120))); for (let r = 0; r < 4; r++) { for (let x = -340; x <= 340; x += 44) if (Math.abs(x - gap) > (s.level === 0 ? 92 : 72)) s.one(DROP + VIOLET, x, 660, DOWN, 160); yield 0.16; } yield 1.25; } };

/** The lamp of the lighthouse swings over the sea. */
const lamp: Attack = function* (s, f) { for (let i = 0; ; i++) { const a = DOWN + Math.sin(i * 0.052) * 1.15; for (const k of [-0.1, 0, 0.1]) s.one(SEED + AMBER, f.x, f.y, a + k, 280); yield 0.085; } };
/** The horns in turn: wide slow waves. */
const horns = (n: number, pause: number): Attack => function* (s, f) { for (let i = 0; ; i++) { const k = i % 2 ? 1 : -1; s.tell('spray', f.x, f.y); s.ring(RING + ROSE, f.x + k * 120, f.y - 100, n, 125, i * 0.11); yield pause; } };
/** Fog: slow at first, then it comes. */
const fog: Attack = function* (s, f) { for (let a = 0; ; a += 0.27) { for (const k of [-1, 1]) s.ring(BEAD + VIOLET, f.x + k * 110, f.y - 60, 3, 45, k * a, { push: 55, to: 170 }); yield 0.17; } };

/** The arms of the mill, turning one way and then the other. */
const arms = (n: number, look: number, speed: number, pause: number, turn: number): Attack => function* (s, f) { for (let i = 0; ; i++) { f.spin += turn * Math.cos(i * 0.014); s.ring(look, f.x, f.y, n, speed, f.spin); yield pause; } };
/** Petals that bend in the wind. */
const petals = (n: number, look: number, pause: number): Attack => function* (s, f) { for (let i = 0; ; i++) { const k = i % 2 ? 1 : -1; s.tell('spray', f.x, f.y); for (let r = 0; r < 4; r++) s.ring(look + (k > 0 ? 0 : 2), f.x, f.y, n, 120 + r * 22, i * 0.4 + r * 0.05 * k, { turn: k * 0.5, turns: 2.4 }); yield pause; } };
/** A gust blows in from the side. */
const gust: Attack = function* (s) { for (let i = 0; ; i++) { const k = i % 2 ? 1 : -1; for (let r = 0; r < 9; r++) { s.one(SEED + VIOLET, k * 372, 560 - r * 95 + s.range(-20, 20), k > 0 ? PI + 0.35 : -0.35, 170, { turn: k * 0.12, turns: 3 }); if (s.level > 0) s.one(SEED + VIOLET, k * 372, 512 - r * 95, k > 0 ? PI + 0.5 : -0.5, 140); yield 0.12; } yield 1.5; } };

const snowfall = (pause: number): Attack => function* (s) { for (;;) { const k = s.random() < 0.5 ? 1 : -1; s.one(BEAD + AMBER, s.range(-370, 370), 670, DOWN + s.range(-0.25, 0.25), s.range(85, 150), { turn: k * s.range(0, 0.16), turns: 5 }); yield pause; } };
/** Crystals: six arms at once that grow longer as they fly. */
const crystal: Attack = function* (s, f) { for (let i = 0; ; i++) { const x = f.x + ((i % 3) - 1) * 120, a = s.random(); s.tell('spray', x, f.y); for (let r = 0; r < 6; r++) for (const k of r === 3 ? [-0.14, 0, 0.14] : [0]) for (let q = 0; q < 6; q++) s.one(BEAD + (i % 2 ? ROSE : VIOLET), x, f.y - 50, a + (q * TAU) / 6 + k, 95 + r * 21); yield 0.85; } };
const blowers: Attack = function* (s, f) { for (;;) { for (const k of [-1, 1]) for (let i = 0; i < 12; i++) { s.one(BEAD + VIOLET, f.x + k * 130, f.y - 60, DOWN - k * 0.35 + s.range(-0.42, 0.42), s.range(130, 240)); yield 0.055; } yield 0.7; } };

/** Burning lines towards the plane, between two walls. */
const burn: Attack = function* (s, f) { for (let i = 0; ; i++) { s.tell('spray', f.x, f.y); for (const k of [-1, 0, 1]) s.row(SEED + RED, f.x + k * 90, f.y - 70, s.aim(f.x + k * 90, f.y - 70), 7, 160, 310); yield 1.35; } };
const walls: Attack = function* (s) { for (let i = 0; ; i++) { const x = 255 + 60 * Math.sin(i * 0.07); for (const k of [-1, 1]) s.one(DROP + AMBER, k * x, 670, DOWN, 250); yield 0.15; } };
/** The seeds of a sunflower. */
const sunflower = (pause: number, speed: number): Attack => function* (s, f) { for (let i = 0; ; i++) { s.one(RING + AMBER, f.x, f.y, i * 2.39996, speed); if (s.level > 0) s.one(BEAD + RED, f.x, f.y, -i * 2.39996 + 1, speed * 0.8); yield pause; } };
const flares: Attack = function* (s, f) { for (let i = 0; ; i++) { s.tell('spray', f.x, f.y); s.ring(DROP + RED, f.x, f.y, 26, 70, i * 0.12, { push: 130, to: 270 }); yield 1.7; } };

/** The pipes play a run up and down. */
const pipes: Attack = function* (s, f) { for (let i = 0; ; i++) { const n = i % 14, p = n < 8 ? n : 14 - n, a = DOWN + (p - 3.5) * 0.24; for (let r = 0; r < 3; r++) s.one(DROP + VIOLET, f.x + (p - 3.5) * 44, f.y - 110, a + (r - 1) * 0.07, 150, { push: 120, to: 290 }); yield 0.13; } };
/** Lightning: a line that bends twice on its way down. */
const lightning: Attack = function* (s, f) { for (let i = 0; ; i++) { const x = f.x + (i % 2 ? 165 : -165), k = i % 4 < 2 ? 1 : -1, a = s.aim(x, f.y) - k * 0.55; s.tell('spray', x, f.y); for (let r = 0; r < 12; r++) { s.one(SEED + AMBER, x, f.y - 30, a, 330, { turn: k * 1.7, turns: 0.65 }); if (s.level > 0) s.one(SEED + AMBER, x, f.y - 30, a + k * 0.5, 330, { turn: k * 1.7, turns: 0.65 }); yield 0.04; } yield 0.55; } };
/** Balls that burst into rings on the way. */
const bursts = (n: number, pause: number): Attack => function* (s, f) { for (let i = 0; ; i++) { const x0 = f.x, y0 = f.y - 60, a = DOWN + s.range(-0.9, 0.9), v = 230, t = 1.1; for (const k of [-0.05, 0, 0.05]) s.one(RING + RED, x0, y0, a + k, v, { push: -190, to: 40 }); s.after(t, () => { const d = v * t - 95 * t * t; s.tell('spray', x0, y0); s.ring(BEAD + ROSE, x0 + Math.cos(a) * d, y0 + Math.sin(a) * d, n, 125, a); }); yield pause; } };

/** Whirls: everything leaves the rim sideways and bends inwards. */
const whirl = (k: number, look: number, pause: number, n: number): Attack => function* (s, f) { for (let a = 0; ; a += 0.16 * k) { for (let q = 0; q < n; q++) { const b = a + (q * TAU) / n; s.one(look, f.x + Math.cos(b) * 190, f.y + Math.sin(b) * 190, b + k * 0.95, 160, { turn: -k * 0.33, turns: 2.6 }); } yield pause; } };
/** Rings with a door in them; the door wanders round. */
const doors: Attack = function* (s, f) { let d = DOWN; for (let i = 0; ; i++) { d = DOWN + Math.sin(i * 0.55) * 0.85; const n = 54, half = s.level === 0 ? 0.3 : 0.2; s.tell('spray', f.x, f.y); for (let q = 0; q < n; q++) { const b = (q / n) * TAU, off = Math.atan2(Math.sin(b - d), Math.cos(b - d)); if (Math.abs(off) > half) s.one(RING + VIOLET, f.x, f.y, b, 135); } yield 1; } };

/** The two hands of the clock, and a ring on every hour. */
const hands: Attack = function* (s, f) { for (let i = 0; ; i++) { f.spin -= 0.02; const long = f.spin, short = f.spin * -0.62; for (const a of [long, long + PI]) s.one(SEED + ROSE, f.x, f.y, a, 235); for (const a of [short, short + PI]) for (const k of [-0.05, 0.05]) s.one(SEED + AMBER, f.x, f.y, a + k, 210); if (i % 24 === 0) { s.tell('spray', f.x, f.y); s.ring(RING + VIOLET, f.x, f.y, 12, 115, i * 0.07); } yield 0.11; } };
const hours: Attack = function* (s, f) { for (let i = 0; ; i++) { const a = PI / 2 - (i * TAU) / 12, x = f.x + Math.cos(a) * 215, y = f.y + Math.sin(a) * 215; s.ring(BEAD + (i % 2 ? ROSE : AMBER), x, y, 12, 130, a); yield 0.42; } };

export interface Phase { hp: number; attacks: Attack[] }
export const BOSSES: { r: number; phases: Phase[] }[] = [
  { r: 128, phases: [{ hp: 560, attacks: [taps, sway(110)] }, { hp: 620, attacks: [sprinkler, aimed(SEED + AMBER, 3, 0.3, 230, 1.6)] }, { hp: 700, attacks: [curtain, aimed(BEAD + ROSE, 7, 1.1, 150, 1.7), sway(80, 3)] }] },
  { r: 130, phases: [{ hp: 640, attacks: [lamp, horns(11, 1.7)] }, { hp: 700, attacks: [horns(24, 0.72), sway(130)] }, { hp: 800, attacks: [fog, aimed(SEED + AMBER, 3, 0.4, 215, 1.6)] }] },
  { r: 120, phases: [{ hp: 700, attacks: [arms(4, SEED + ROSE, 185, 0.062, 0.075)] }, { hp: 780, attacks: [petals(11, BEAD + ROSE, 1.25), sway(120)] }, { hp: 860, attacks: [gust, arms(5, BEAD + AMBER, 145, 0.17, 0.13)] }] },
  { r: 130, phases: [{ hp: 760, attacks: [snowfall(0.042), aimed(SEED + ROSE, 5, 0.7, 220, 1.3), sway(120)] }, { hp: 840, attacks: [crystal] }, { hp: 940, attacks: [snowfall(0.1), blowers, sway(60, 3)] }] },
  { r: 132, phases: [{ hp: 820, attacks: [walls, burn] }, { hp: 900, attacks: [sunflower(0.042, 135)] }, { hp: 1000, attacks: [flares, sunflower(0.085, 120), aimed(SEED + ROSE, 3, 0.24, 300, 1.5)] }] },
  { r: 132, phases: [{ hp: 880, attacks: [pipes, aimed(BEAD + ROSE, 5, 0.9, 170, 1.8)] }, { hp: 960, attacks: [lightning, sway(100)] }, { hp: 1080, attacks: [bursts(18, 0.62), pipes] }] },
  { r: 130, phases: [{ hp: 940, attacks: [whirl(1, SEED + ROSE, 0.14, 7)] }, { hp: 1020, attacks: [whirl(1, BEAD + ROSE, 0.22, 6), whirl(-1, BEAD + AMBER, 0.22, 6)] }, { hp: 1140, attacks: [doors, aimed(SEED + AMBER, 3, 0.35, 250, 1.6)] }] },
  { r: 135, phases: [
    { hp: 800, attacks: [curtain, aimed(BEAD + ROSE, 9, 1.4, 160, 1.5)] }, { hp: 860, attacks: [petals(10, BEAD + ROSE, 1.2), sway(110)] }, { hp: 900, attacks: [crystal, snowfall(0.16)] },
    { hp: 980, attacks: [sunflower(0.045, 140), aimed(SEED + ROSE, 3, 0.2, 310, 1.5)] }, { hp: 1150, attacks: [hands] }, { hp: 1200, attacks: [hours, aimed(SEED + VIOLET, 5, 0.6, 210, 1.7)] } ] },
];

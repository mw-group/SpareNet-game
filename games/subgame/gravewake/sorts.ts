// Gravewake, everybody the test subject meets: per house three kinds of soldiers, two elites, a small head and the
// founder; the king behind the last gate; and a few that belong to nobody. All of them were people once, and each
// keeps something of that: a head, a face, a way to hold a tool.
//
// A sort is rules only (see rules.ts). How it is drawn is in LOOK, by the same name.

import type { Move, Sort, Tier } from './rules';

export type Race = 'debt' | 'graft' | 'name' | 'sleep' | 'ascend' | 'upload';
export const RACES: Race[] = ['debt', 'graft', 'name', 'sleep', 'ascend', 'upload'];

const blow = (name: string, windup: number, recover: number, reach: number, arc: number, damage: number, weight: number, lunge = 0, more: Partial<Move> = {}): Move =>
  ({ name, windup, recover, reach, arc, damage, weight, lunge, ...more });

// The blows everybody shares, by how hard the one who gives them hits (1 = a soldier of the first house).
const swipe = (k: number, next?: string): Move => blow('swipe', 0.55, 0.7, 2.3, 70, Math.round(15 * k), 22, 0.8, { next });
const back = (k: number): Move => blow('back', 0.4, 0.8, 2.3, 70, Math.round(13 * k), 20, 0.6);
const thrust = (k: number, next?: string): Move => blow('thrust', 0.7, 0.8, 3.1, 25, Math.round(19 * k), 28, 1.6, { next });
const slam = (k: number): Move => blow('slam', 1.05, 1.1, 3.0, 50, Math.round(30 * k), 45, 1.0);
const sweep = (k: number): Move => blow('sweep', 0.9, 1.0, 3.6, 150, Math.round(22 * k), 34, 0.4);
const quick = (k: number, next?: string): Move => blow('quick', 0.34, 0.45, 2.1, 60, Math.round(10 * k), 14, 0.7, { next });
const grab = (k: number): Move => blow('grab', 0.95, 1.2, 2.3, 40, Math.round(34 * k), 0, 1.2, { grab: true });
const shot = (k: number, speed = 13): Move => blow('shot', 0.8, 0.9, 26, 10, Math.round(14 * k), 14, 0, { shot: speed });
const leap = (k: number): Move => blow('leap', 1.2, 1.2, 3.2, 180, Math.round(28 * k), 40, 5);

function sort(tier: Tier, hp: number, radius: number, speed: number, soil: number, moves: Move[], opens: string[][], more: Partial<Sort> = {}): Sort {
  const table: Record<string, Move> = {};
  for (const m of moves) table[m.name] = m;
  const elite = tier !== 'soldier';
  return { tier, hp, radius, speed, sight: elite ? 13 : 11, near: 1.7, pause: tier === 'soldier' ? [0.9, 1.9] : tier === 'elite' ? [0.6, 1.4] : [0.4, 1.0], guard: 0, moves: table, opens, soil, lives: 1, ...more };
}
const soldier = (hp: number, speed: number, soil: number, moves: Move[], more: Partial<Sort> = {}): Sort => sort('soldier', hp, 0.45, speed, soil, moves, [moves.filter((m) => !/^(back|two|three)$/.test(m.name)).map((m) => m.name)], more);
const elite = (hp: number, speed: number, soil: number, moves: Move[], opens: string[], more: Partial<Sort> = {}): Sort => sort('elite', hp, 0.62, speed, soil, moves, [opens], more);
const head = (tier: Tier, hp: number, radius: number, speed: number, soil: number, lives: number, moves: Move[], opens: string[][], more: Partial<Sort> = {}): Sort => sort(tier, hp, radius, speed, soil, moves, opens, { lives, ...more });
const named = (m: Move, name: string, next?: string): Move => ({ ...m, name, next });

export const SORTS: Record<string, Sort> = {
  // ── The market that never sleeps: those who bought other people's years ──
  husk: soldier(55, 2.7, 20, [swipe(1), blow('lunge', 0.8, 0.9, 2.6, 35, 18, 26, 2.2)]),
  collector: soldier(95, 2.9, 45, [thrust(1.1), swipe(1.1, 'back'), back(1.1), grab(1)], { guard: 0.2 }),
  elder: soldier(130, 1.7, 60, [slam(1), sweep(0.9)], { radius: 0.7 }),
  broker: elite(190, 3.2, 150, [quick(1.2, 'two'), named(quick(1.2), 'two', 'three'), named(thrust(1.2), 'three'), grab(1.1), swipe(1.2)], ['quick', 'grab', 'swipe'], { guard: 0.3 }),
  creditor: elite(260, 2.4, 190, [slam(1.2), sweep(1.2), grab(1.3)], ['slam', 'sweep', 'grab']),
  scale: head('mid', 340, 1.0, 3.0, 700, 2, [slam(1.25), swipe(1.3, 'back'), back(1.3), blow('weigh', 1.1, 1.2, 2.8, 45, 44, 0, 1.6, { grab: true }), sweep(1.3)], [['swipe', 'slam', 'weigh'], ['sweep', 'swipe', 'weigh', 'slam']]),
  infant: head('big', 620, 1.5, 2.6, 2400, 2, [slam(1.6), sweep(1.5), blow('reach', 1.2, 1.3, 3.6, 40, 50, 0, 2.0, { grab: true }), leap(1.5), quick(1.6, 'two'), named(quick(1.6), 'two')], [['slam', 'sweep', 'reach'], ['leap', 'quick', 'reach', 'sweep', 'slam']]),

  // ── The garden that overgrew: those who changed their own flesh ──
  sprout: soldier(50, 2.9, 24, [swipe(1.1), quick(1.1)], { twice: true }),
  spore: soldier(45, 0, 26, [shot(1.1, 11)], { rooted: true, sight: 22 }),
  gardener: soldier(110, 2.6, 55, [thrust(1.2), sweep(1.0), swipe(1.2, 'back'), back(1.2)], { guard: 0.15 }),
  sample: elite(210, 3.6, 170, [quick(1.3, 'two'), named(quick(1.3), 'two'), leap(1.1), grab(1.2)], ['quick', 'leap', 'grab'], { twice: true }),
  pollinator: elite(230, 2.6, 200, [shot(1.3, 12), sweep(1.3), slam(1.3)], ['shot', 'sweep', 'slam']),
  rider: head('mid', 400, 1.1, 3.6, 800, 2, [leap(1.3), thrust(1.4, 'two'), named(swipe(1.4), 'two'), sweep(1.4), grab(1.4)], [['thrust', 'sweep', 'leap'], ['leap', 'thrust', 'grab', 'sweep']]),
  rootmother: head('big', 700, 1.7, 0, 2800, 2, [blow('lash', 0.9, 0.9, 7.5, 28, 30, 34), blow('rake', 1.1, 1.0, 6.0, 160, 34, 40), shot(1.6, 10), blow('pull', 1.3, 1.3, 6.5, 30, 50, 0, 0, { grab: true })], [['lash', 'rake', 'shot'], ['rake', 'lash', 'pull', 'shot', 'lash']], { rooted: true, sight: 30, near: 5.5 }),

  // ── The manor of one face: those who made their children into themselves ──
  servant: soldier(75, 2.9, 34, [swipe(1.2), thrust(1.2)], { guard: 0.2 }),
  draft: soldier(60, 3.8, 32, [quick(1.3, 'two'), named(quick(1.3), 'two'), blow('lunge', 0.7, 0.9, 2.8, 35, 24, 26, 2.6)], { sight: 6 }),
  mirror: soldier(95, 2.8, 60, [thrust(1.3), swipe(1.3, 'back'), back(1.3)], { guard: 0.6 }),
  tutor: elite(230, 3.0, 210, [thrust(1.4, 'two'), named(thrust(1.4), 'two'), swipe(1.4, 'back'), back(1.4), quick(1.4)], ['thrust', 'swipe', 'quick'], { guard: 0.45 }),
  heir36: elite(280, 3.2, 240, [swipe(1.5, 'back'), back(1.5), slam(1.4), grab(1.4)], ['swipe', 'slam', 'grab'], { guard: 0.3 }),
  heir39: head('mid', 430, 0.8, 3.8, 900, 2, [quick(1.5, 'two'), named(quick(1.5), 'two', 'three'), named(thrust(1.6), 'three'), swipe(1.6, 'back'), back(1.6), leap(1.3), grab(1.4)], [['quick', 'swipe', 'leap'], ['leap', 'quick', 'grab', 'swipe']], { guard: 0.35 }),
  first: head('big', 380, 1.3, 3.2, 3000, 4, [swipe(1.6, 'back'), back(1.6), thrust(1.7), slam(1.7), sweep(1.6), grab(1.6), leap(1.5)], [['swipe', 'thrust'], ['swipe', 'slam', 'thrust'], ['sweep', 'grab', 'swipe', 'slam'], ['leap', 'sweep', 'grab', 'thrust', 'slam']], { guard: 0.25 }),

  // ── The city asleep in the ice: those who wait for a better age ──
  walker: soldier(85, 2.2, 38, [swipe(1.4), slam(1.1)], { sleeper: true }),
  iced: soldier(120, 0, 44, [blow('clutch', 0.9, 1.1, 2.6, 60, 36, 0, 0, { grab: true }), sweep(1.2)], { rooted: true, sight: 5, radius: 0.6 }),
  giant: soldier(170, 0, 70, [blow('slam', 1.2, 1.2, 4.2, 55, 42, 50)], { rooted: true, sight: 8, radius: 0.9 }),
  watch: elite(260, 2.8, 230, [thrust(1.5), sweep(1.4), shot(1.3, 15)], ['thrust', 'shot', 'sweep'], { guard: 0.3 }),
  early: elite(300, 3.6, 260, [quick(1.5, 'two'), named(quick(1.5), 'two'), leap(1.3), grab(1.5)], ['quick', 'leap', 'grab']),
  dreamgiant: head('mid', 520, 1.4, 2.2, 1000, 2, [slam(1.8), sweep(1.7), leap(1.6), blow('clutch', 1.2, 1.3, 3.4, 45, 52, 0, 1.6, { grab: true })], [['slam', 'sweep'], ['leap', 'slam', 'clutch', 'sweep']]),
  under: head('big', 780, 1.9, 2.4, 3200, 2, [slam(1.9), sweep(1.8), shot(1.6, 12), leap(1.7), blow('swallow', 1.4, 1.4, 4.0, 40, 60, 0, 2.2, { grab: true })], [['sweep', 'slam', 'shot'], ['leap', 'shot', 'swallow', 'sweep', 'slam']]),

  // ── The temple above the clouds: those who wanted to be gods ──
  kneeler: soldier(80, 3.0, 40, [swipe(1.5), quick(1.4)], { calls: true }),
  floater: soldier(60, 2.0, 44, [shot(1.5, 14), swipe(1.2)], { sight: 20 }),
  halfidol: soldier(160, 1.8, 75, [slam(1.5), sweep(1.4)], { radius: 0.75 }),
  warden: elite(290, 3.0, 260, [thrust(1.6, 'two'), named(sweep(1.5), 'two'), slam(1.6), shot(1.4, 15)], ['thrust', 'slam', 'shot'], { guard: 0.35 }),
  fallen: elite(320, 3.4, 290, [leap(1.5), swipe(1.7, 'back'), back(1.7), grab(1.6)], ['leap', 'swipe', 'grab']),
  hands: head('mid', 560, 1.3, 2.4, 1100, 2, [slam(1.9), sweep(1.8), shot(1.6, 13), blow('embrace', 1.2, 1.3, 3.2, 50, 54, 0, 1.4, { grab: true })], [['sweep', 'slam', 'shot'], ['shot', 'sweep', 'embrace', 'slam']]),
  seat: head('big', 820, 1.7, 2.8, 3400, 2, [slam(2.0), sweep(1.9), shot(1.7, 15), named(shot(1.7, 15), 'second'), leap(1.8), blow('bless', 1.3, 1.3, 3.6, 45, 60, 0, 1.8, { grab: true })], [['shot', 'sweep', 'slam'], ['leap', 'shot', 'second', 'bless', 'sweep', 'slam']]),

  // ── The tower in the clouds: those who copied their minds out ──
  shell: soldier(90, 3.0, 46, [swipe(1.6), thrust(1.6)], { guard: 0.2 }),
  noise: soldier(65, 2.2, 48, [shot(1.6, 16)], { sight: 22 }),
  stitched: soldier(150, 2.4, 80, [swipe(1.6, 'back'), back(1.6), slam(1.5), grab(1.4)], { radius: 0.65 }),
  proofreader: elite(300, 3.6, 290, [quick(1.7, 'two'), named(quick(1.7), 'two', 'three'), named(thrust(1.8), 'three'), swipe(1.7), shot(1.5, 17)], ['quick', 'shot', 'swipe'], { guard: 0.5 }),
  admin: elite(340, 2.8, 320, [slam(1.8), sweep(1.8), shot(1.6, 15), grab(1.7)], ['shot', 'slam', 'sweep', 'grab']),
  tracker: head('mid', 580, 1.0, 4.0, 1200, 2, [quick(1.8, 'two'), named(quick(1.8), 'two'), leap(1.7), thrust(1.9), shot(1.6, 18), grab(1.7)], [['quick', 'thrust', 'shot'], ['leap', 'quick', 'grab', 'shot', 'thrust']], { guard: 0.3 }),
  echo: head('big', 860, 1.6, 3.0, 3600, 2, [swipe(2.0, 'back'), back(2.0), thrust(2.0), sweep(2.0), shot(1.8, 17), leap(1.9), blow('copy', 1.2, 1.3, 3.4, 45, 62, 0, 1.8, { grab: true })], [['swipe', 'thrust', 'shot'], ['leap', 'sweep', 'copy', 'shot', 'swipe', 'thrust']], { guard: 0.2 }),

  // ── Those that belong to nobody ──
  tollman: head('stray', 420, 1.3, 2.4, 900, 1, [slam(1.5), sweep(1.4), grab(1.5)], [['slam', 'sweep', 'grab']]),
  wellfish: head('stray', 480, 1.5, 0, 1100, 1, [blow('bite', 0.9, 1.0, 5.0, 45, 38, 40), blow('rake', 1.1, 1.0, 5.5, 160, 34, 40), shot(1.4, 12)], [['bite', 'shot', 'rake']], { rooted: true, sight: 22, near: 4.5 }),
  crowking: head('stray', 460, 1.0, 4.2, 1200, 1, [leap(1.6), quick(1.6, 'two'), named(quick(1.6), 'two'), shot(1.5, 17)], [['leap', 'quick', 'shot']]),

  // ── Behind the last gate: the only one for whom it worked ──
  king: head('king', 560, 0.55, 4.0, 0, 3,
    [quick(1.9, 'two'), named(quick(1.9), 'two', 'three'), named(thrust(2.1), 'three'), swipe(2.0, 'back'), back(2.0), thrust(2.1), sweep(2.0), leap(1.9), shot(1.8, 18), slam(2.2),
      blow('take', 1.1, 1.3, 3.0, 45, 64, 0, 2.0, { grab: true }), blow('weary', 1.3, 1.5, 2.6, 60, 40, 30, 0.6)],
    // A swordsman; then everything his six houses learned; then an old man who is only tired.
    [['swipe', 'thrust', 'quick'], ['leap', 'shot', 'sweep', 'take', 'slam', 'quick'], ['weary', 'swipe', 'weary']], { guard: 0.4, sight: 40 }),
};

export interface Look {
  /** Height against the hero. */
  size: number;
  body: string; head: string; arm: string; blade: string;
  /** Length of what it holds. */
  length: number;
  /** What is left of its house on it. */
  mark?: 'pans' | 'leaves' | 'mask' | 'ice' | 'halo' | 'screen' | 'crown' | 'beak' | 'fins' | 'hump' | 'child' | 'roots' | 'arms';
  glow?: string;
}
const look = (size: number, body: string, head: string, blade: string, length: number, mark?: Look['mark'], glow?: string): Look => ({ size, body, head, arm: body, blade, length, mark, glow });

const GOLD = '#c7a24a', LEAF = '#5f9a4a', BONE = '#e8e2d2', ICE = '#9fd0e8', HALO = '#ffe9a8', WIRE = '#6fe0d0';
export const LOOK: Record<string, Look> = {
  hero: look(1, '#cfc8b2', '#ead9c2', '#e8ecef', 1.15),
  husk: look(0.95, '#6f6657', '#938877', '#4d463c', 0.45), collector: look(1.2, '#2c4a4d', '#8c9a92', GOLD, 1.6, 'pans', GOLD), elder: look(1.35, '#57453a', '#a89684', '#7a6a4a', 1.1, 'hump'),
  broker: look(1.35, '#3a2f4a', '#9a8f92', GOLD, 1.3, 'pans', GOLD), creditor: look(1.6, '#4a2a2a', '#a08a78', '#8f7a3a', 1.5, 'hump'),
  scale: look(2.3, '#5c2e2a', '#a08a78', GOLD, 1.35, 'pans', GOLD), infant: look(3.1, '#b99a8a', '#e0c4b4', '#8f7a3a', 0.9, 'child', GOLD),
  sprout: look(0.9, '#4f6a42', '#9aa884', '#3d5a34', 0.5, 'leaves', LEAF), spore: look(1.0, '#6a5a3a', '#a89a74', '#8fb04a', 0.4, 'roots', LEAF), gardener: look(1.2, '#3f4f3a', '#94a088', '#9aa0a4', 1.5, 'leaves', LEAF),
  sample: look(1.4, '#5a7a4a', '#b0b894', '#3d5a34', 0.9, 'arms', LEAF), pollinator: look(1.5, '#6a6a3a', '#b8b084', '#c8d04a', 1.2, 'leaves', '#d8e04a'),
  rider: look(2.2, '#3f5a34', '#9aa884', '#7a5a3a', 1.6, 'arms', LEAF), rootmother: look(3.3, '#4a3f2a', '#c0b094', '#5f7a3a', 2.6, 'roots', LEAF),
  servant: look(1.0, '#3a3a44', BONE, '#8f9396', 0.9, 'mask'), draft: look(0.85, '#5a5a60', BONE, '#6a6a70', 0.5, 'mask'), mirror: look(1.1, '#2a2a34', BONE, '#c8ccd0', 1.2, 'mask', '#c8ccd0'),
  tutor: look(1.4, '#24242c', BONE, '#c8ccd0', 1.6, 'mask'), heir36: look(1.5, '#4a2a3a', BONE, '#a08a8a', 1.4, 'mask'),
  heir39: look(1.7, '#5a2a3a', BONE, '#d8dce0', 1.7, 'mask'), first: look(2.6, '#2a1a24', BONE, '#d8dce0', 1.8, 'mask', BONE),
  walker: look(1.05, '#5a6a74', '#a8b8c0', '#7a8a94', 0.6, 'ice', ICE), iced: look(1.2, '#6a8a9a', '#b8ccd4', '#9ab0bc', 0.7, 'ice', ICE), giant: look(1.9, '#4a5a64', '#98a8b0', '#6a7a84', 1.2, 'ice', ICE),
  watch: look(1.45, '#2a3a4a', '#a8b8c0', '#c8dce8', 1.8, 'ice', ICE), early: look(1.4, '#7a8a94', '#c8d4d8', '#5a6a74', 0.8, 'arms', ICE),
  dreamgiant: look(2.6, '#4a5a6a', '#a0b0b8', '#6a7a84', 1.4, 'ice', ICE), under: look(3.4, '#2a3a4a', '#8a9aa4', '#4a5a64', 1.6, 'fins', ICE),
  kneeler: look(0.95, '#8a7a5a', '#c8b894', '#6a5a3a', 0.5, 'halo', HALO), floater: look(1.05, '#b0a078', '#d8c8a4', '#ffe9a8', 0.6, 'halo', HALO), halfidol: look(1.5, '#7a7468', '#b0a894', '#8a8478', 1.2, 'hump'),
  warden: look(1.5, '#6a5a3a', '#c8b894', '#e8d8a8', 1.9, 'halo', HALO), fallen: look(1.5, '#3a342a', '#8a7a64', '#5a4a34', 1.3, 'arms'),
  hands: look(2.6, '#8a7a5a', '#c8b894', '#a89868', 1.3, 'arms', HALO), seat: look(3.2, '#a89868', '#e0d0a8', '#ffe9a8', 1.8, 'crown', HALO),
  shell: look(1.05, '#3a4448', '#7a8a8c', '#9ab0b0', 1.0, 'screen', WIRE), noise: look(1.0, '#2a3438', '#6a7a7c', WIRE, 0.4, 'screen', WIRE), stitched: look(1.4, '#4a4a44', '#8a8a80', '#6a6a60', 1.0, 'arms', WIRE),
  proofreader: look(1.4, '#1a2428', '#8a9a9c', '#d0e8e8', 1.5, 'screen', WIRE), admin: look(1.6, '#2a2a34', '#7a8a8c', '#8ab0b0', 1.4, 'screen', WIRE),
  tracker: look(1.9, '#1a2a2c', '#7a9a9c', WIRE, 1.5, 'screen', WIRE), echo: look(3.0, '#2a3a3c', '#9ab8b8', '#d0f0f0', 2.0, 'arms', WIRE),
  tollman: look(2.3, '#4a4438', '#9a9080', '#6a6458', 1.6, 'hump'), wellfish: look(2.8, '#3a4a4a', '#8a9a94', '#5a6a6a', 2.0, 'fins'), crowking: look(1.9, '#1c1c22', '#5a5a64', '#2c2c34', 1.2, 'beak'),
  king: look(1.1, '#e0d8c4', '#f0e2cc', '#f4f6f8', 1.3, 'crown', '#fff2c8'),
};

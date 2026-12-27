// The three foes and the first boss of the first area, as numbers. The platform keeps this file; it is not part of the built game.
// Every move here has to answer three questions: how is it seen coming, how is it avoided, when may one strike back.

import type { Move, Phase, Sort } from '../foes/types';

const move = (id: string, hit: number, miss: number, free: number, reach: number, arc: number, damage: number, more: Partial<Move> = {}): Move =>
  ({ id, hit, miss, free, reach, arc, damage, push: damage, guard: Math.round(damage * 0.6), parry: false, turn: 240, lock: hit - 0.22, force: damage >= 34 ? 3 : 2, stop: damage >= 34 ? 0.09 : 0.06, shove: damage >= 34 ? 1.4 : 0.7, ...more });
const table = (list: Move[]): Record<string, Move> => Object.fromEntries(list.map((m) => [m.id, m]));
const phase = (below: number, speed: number, keep: [number, number], wait: [number, number], more: Partial<Phase> = {}): Phase =>
  ({ below, speed, keep, wait, pace: [1, 1], lift: 0, ...more });

/** 拴脚的. Too light to stay down. Its answer: wait for the stone to fall, strike twice, and leave before it is torn round again. */
const tethered: Sort = {
  id: 'tethered', hp: 50, radius: 0.4, poise: 42, tall: 1.8, firm: 1, mass: 3, taken: 0.4, weight: 2, sight: 13, view: 75, hears: 3, turn: 300,
  phases: [phase(1, 2.4, [3.0, 4.4], [1.0, 2.0], { lift: 0.5 })],
  moves: table([
    // Rises with the stone hanging below it, hangs still, comes down stone first.
    move('stonefall', 1.0, 1.12, 3.0, 1.9, 60, 26, { step: 3.2, from: 0.62, to: 1.0, soft: 1.12, taken: 1.15 }),
    // The stone lies; whoever still stands there is swept off by the rope.
    move('ropewhirl', 0.5, 0.75, 1.5, 2.6, 180, 20, { shape: 'burst', turn: 0, lock: 0, soft: 0.8, taken: 1 }),
  ]),
  // Hacked at in the air it swings away and takes the stone round with it.
  answer: { after: 2, do: 'ropewhirl' },
  choices: [
    { do: 'stonefall', gap: [1.2, 4.6], weight: 1, cool: 2.2, thirst: 3 },
    // With its back to a wall it cannot drift away from one who stands close.
    { do: 'ropewhirl', gap: [0, 1.2], side: [0, 180], weight: 1, cool: 4.5 },
  ],
  links: [
    { after: 'stonefall', at: 1.35, when: 'greedy', struck: 2, do: 'ropewhirl', chance: 1 },
    { after: 'stonefall', at: 2.2, when: 'near', do: 'ropewhirl', chance: 0.5 },
  ],
};

/** 背铅的. Too heavy to stop. Its answer: let it miss. The back is all lead, and it lets itself fall on whoever stands there. */
const leadback: Sort = {
  id: 'leadback', hp: 120, radius: 0.6, poise: 100, tall: 1.6, firm: 2, mass: 0.2, wary: true, taken: 0.6, weight: 4, sight: 11, view: 70, hears: 3, turn: 110,
  plate: { back: 80, taken: 0.1 },
  phases: [phase(1, 1.5, [0.8, 1.6], [0.8, 1.6])],
  moves: table([
    // Both arms far back over one shoulder, a deep breath, then everything forward.
    move('haul', 1.1, 1.28, 2.1, 2.7, 80, 38, { step: 1.3, from: 0.8, to: 1.15, turn: 150, lock: 0.78, shove: 1.8 }),
    // The same with a longer breath: whoever rolls by habit rolls too early.
    move('heave', 1.6, 1.78, 2.6, 2.7, 80, 38, { step: 1.6, from: 1.3, to: 1.65, turn: 120, lock: 1.28, shove: 1.8 }),
    // It hit nothing and follows its own weight to the ground.
    move('topple', 0.5, 0.5, 3.0, 0, 0, 0, { turn: 0, lock: 0, step: 0.6, from: 0, to: 0.4, soft: 0.45, taken: 1.7, open: true }),
    move('backfall', 0.8, 0.95, 2.5, 1.5, 180, 30, { shape: 'burst', at: [0, -0.9], turn: 0, lock: 0 }),
    move('shove', 0.6, 0.72, 1.35, 1.6, 55, 20, { parry: true, shove: 1.6 }),
  ]),
  answer: { after: 2, do: 'shove' },
  choices: [
    { do: 'haul', gap: [0, 2.4], side: [0, 110], weight: 3, cool: 1.2, thirst: 2 },
    { do: 'heave', gap: [0, 2.4], weight: 1.4, cool: 4 },
    { do: 'shove', gap: [0, 0.6], weight: 1.2, cool: 3 },
    { do: 'backfall', gap: [0, 1.2], side: [110, 180], weight: 5, cool: 2.5 },
  ],
  links: [{ after: 'haul', at: 1.3, when: 'missed', do: 'topple', chance: 1 }, { after: 'heave', at: 1.8, when: 'missed', do: 'topple', chance: 1 }],
};

/** 钩秤的. Stands behind the others and brings one to them. Its answer: turn the hook aside, and it is the one who is dragged. */
const hooker: Sort = {
  id: 'hookarm', hp: 75, radius: 0.42, poise: 60, tall: 2.0, firm: 1, taken: 0.8, weight: 3, sight: 15, view: 80, hears: 3, turn: 260, back: true,
  phases: [phase(1, 2.9, [4.6, 6.4], [1.3, 2.4])],
  moves: table([
    // The long arm swings back once, the hook shows its point, then it flies in a straight line.
    move('cast', 0.95, 1.2, 2.2, 7.6, 0, 15, { shape: 'thrust', wide: 0.4, inner: 1.2, pull: 1.6, parry: true, turn: 130, lock: 0.72, guard: 25, shove: 0, soft: 1.25, taken: 1.3 }),
    move('reap', 0.62, 0.78, 1.7, 2.6, 60, 35, { parry: true, lock: 0.42, soft: 0.85, taken: 1.2 }),
    move('rake', 0.55, 0.7, 1.0, 2.5, 85, 20, { parry: true, step: 0.9, from: 0.3, to: 0.55 }),
    move('rake2', 0.42, 0.58, 1.5, 2.5, 85, 20, { parry: true, step: 0.6, from: 0.2, to: 0.42 }),
  ]),
  answer: { after: 1, do: 'rake' },
  choices: [
    { do: 'cast', gap: [2.4, 6.6], weight: 2, cool: 3.4, thirst: 4, seen: 50 },
    { do: 'rake', gap: [0, 2.6], weight: 2, cool: 1.4 },
  ],
  links: [
    { after: 'cast', at: 1.25, when: 'hit', do: 'reap', chance: 1 },
    { after: 'rake', at: 0.72, when: 'any', do: 'rake2', chance: 0.65 },
  ],
};

/** 吞砝码的. It kept back other people's weight and swallowed it. The more it loses, the quicker it gets, until it floats. */
const swallower: Sort = {
  id: 'swallower', hp: 1000, radius: 1.5, poise: 160, calm: 8, tall: 4.2, firm: 3, mass: 0, big: true, wary: true, weight: 60, sight: 16, view: 180, hears: 16, turn: 80, boss: true, sheds: [0.85, 0.68, 0.5, 0.34, 0.17],
  phases: [
    phase(1, 1.7, [0.5, 1.6], [0.9, 1.6], { pace: [1, 1.18] }),
    phase(0.5, 4.2, [3.2, 5.5], [0.7, 1.3], { pace: [1, 1.2], enter: 'retch', lift: 1.1 }),
  ],
  moves: table([
    // ── Heavy ──
    // Stretches up to its full height, hands in the air, and lets the belly fall.
    move('bellyfall', 1.35, 1.5, 3.5, 3.9, 55, 48, { step: 2.4, from: 1.05, to: 1.4, turn: 70, lock: 1.0, guard: 60, soft: 1.55, taken: 1.35 }),
    move('armsweep', 0.95, 1.2, 1.9, 4.2, 100, 38, { shape: 'sweep', path: [100, -100], turn: 80, lock: 0.65 }),
    move('armback', 0.8, 1.05, 2.1, 4.2, 100, 38, { shape: 'sweep', path: [-100, 100], turn: 40, lock: 0.45 }),
    move('stamp', 1.0, 1.12, 2.0, 3.3, 180, 34, { shape: 'burst', turn: 0, lock: 0 }),
    // The belly swells, the head goes back; what comes out flies over whoever stands right in front of the feet.
    move('spew', 1.35, 1.75, 2.9, 8.0, 32, 36, { inner: 2.6, turn: 60, lock: 1.05, guard: 40, soft: 1.8, taken: 1.2 }),
    // It harms nobody much: it picks him up and sets him down on the side he came from.
    move('gulp', 1.2, 1.35, 2.7, 3.6, 32, 12, { grab: true, carry: true, step: 1.0, from: 0.9, to: 1.25, turn: 75, lock: 0.9, soft: 1.4, taken: 1.2 }),
    // Everything comes up at once. Nobody is hurt, nobody can hurt it: time to gather lead or to get one's breath.
    move('retch', 3.4, 3.4, 4.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 0.2 }),
    // ── Light ──
    move('swoop', 0.85, 1.15, 2.2, 2.6, 60, 32, { step: 8, from: 0.7, to: 1.2, turn: 200, lock: 0.62, soft: 1.25, taken: 1.2 }),
    move('drop', 1.75, 1.88, 3.9, 3.1, 180, 44, { shape: 'burst', step: 5, from: 0.5, to: 1.45, turn: 200, lock: 1.45, aloft: [0.45, 1.6], guard: 55, soft: 1.9, taken: 1.4 }),
    move('slap', 0.55, 0.7, 1.05, 3.1, 70, 18, { parry: true, turn: 200, lock: 0.38 }),
    move('slap2', 0.5, 0.65, 1.0, 3.1, 70, 18, { parry: true, turn: 200, lock: 0.28, step: 0.8, from: 0.15, to: 0.45 }),
    // The third one hangs in the air a moment longer than one expects.
    move('slap3', 0.85, 1.0, 2.3, 3.3, 80, 28, { parry: true, turn: 160, lock: 0.6, step: 1.2, from: 0.5, to: 0.85, soft: 1.05, taken: 1.2 }),
    move('billow', 0.9, 1.15, 2.2, 4.3, 180, 26, { shape: 'burst', turn: 0, lock: 0, soft: 1.2, taken: 1.15 }),
  ]),
  choices: [
    { do: 'bellyfall', gap: [0.4, 3.6], weight: 2.4, cool: 5, phase: 0, thirst: 2 },
    { do: 'armsweep', gap: [0, 2.4], side: [0, 80], weight: 3, cool: 2.5, phase: 0 },
    { do: 'stamp', gap: [0, 1.7], side: [75, 180], weight: 4, cool: 2.5, phase: 0 },
    { do: 'spew', gap: [2.6, 7], weight: 2.6, cool: 5, phase: 0, thirst: 3 },
    { do: 'gulp', gap: [0, 2.6], weight: 1.4, cool: 8, phase: 0 },
    { do: 'swoop', gap: [2.6, 9], weight: 3, cool: 2.6, phase: 1, thirst: 3 },
    { do: 'drop', gap: [0, 12], side: [0, 180], weight: 1.8, cool: 6, phase: 1 },
    { do: 'slap', gap: [0, 2.2], weight: 3, cool: 2.5, phase: 1 },
    { do: 'billow', gap: [0, 2.6], side: [0, 180], weight: 1.4, cool: 5, phase: 1 },
  ],
  links: [
    { after: 'armsweep', at: 1.25, when: 'any', do: 'armback', chance: 0.5, phase: 0 },
    { after: 'slap', at: 0.72, when: 'any', do: 'slap2', chance: 0.9 },
    { after: 'slap2', at: 0.67, when: 'any', do: 'slap3', chance: 0.65 },
  ],
};

// ───────── The second area: what fell from the high pan ─────────

/** 关着门的. A wardrobe among wardrobes; only its door stands a hand open. Its answer: it must open to strike, and that is the moment to strike in. */
const shutin: Sort = {
  id: 'shutin', hp: 80, radius: 0.6, poise: 70, tall: 2.6, firm: 2, mass: 0.3, wary: true, taken: 0.7, weight: 5, sight: 3.4, view: 180, hears: 1.6, turn: 130,
  plate: { back: 0, front: 130, taken: 0.08 },
  phases: [phase(1, 1.2, [0.3, 1.1], [0.8, 1.6])],
  moves: table([
    // Both doors swing wide, it is dark in there, then the hands come out and draw him in.
    move('gulp', 1.15, 1.32, 2.6, 2.7, 34, 34, { grab: true, hold: 1.1, step: 0.6, from: 0.95, to: 1.15, turn: 100, lock: 0.9, bare: [0.35, 2.3], soft: 0.35, taken: 1.3 }),
    // One door only, flat, like a slap.
    move('slam', 0.62, 0.78, 1.5, 2.2, 75, 22, { parry: true, shove: 1.6, bare: [0.6, 1.4], soft: 0.62, taken: 1.1 }),
    // The whole wardrobe leans back and lets itself fall; then it has to get up.
    move('tip', 1.3, 1.42, 3.1, 2.9, 42, 40, { step: 1.5, from: 1.05, to: 1.35, turn: 90, lock: 0.95, shove: 1.8, bare: [1.45, 2.9], soft: 1.45, taken: 1.2 }),
    move('fall', 0.65, 0.75, 4.0, 2.2, 38, 18, { turn: 0, lock: 0, bare: [0, 3.8], soft: 0.3, taken: 1.15 }),
    // Whoever creeps round it: both doors fly round once.
    move('whirl', 0.75, 1.0, 1.9, 1.7, 180, 22, { shape: 'burst', turn: 0, lock: 0, bare: [0.7, 1.7], soft: 0.75, taken: 1 }),
  ]),
  fells: { do: 'fall', cool: 12 },
  choices: [
    { do: 'gulp', gap: [0, 2.2], weight: 3, cool: 3, thirst: 2 },
    { do: 'slam', gap: [0, 1.5], side: [0, 60], weight: 2.4, cool: 1.8, waits: true },
    { do: 'tip', gap: [0.8, 3], weight: 2, cool: 4 },
    { do: 'whirl', gap: [0, 1.4], side: [75, 180], weight: 5, cool: 2.6 },
  ],
  links: [{ after: 'slam', at: 0.85, when: 'any', do: 'gulp', chance: 0.3 }],
};

/** 接人的. Waits with its arms open for somebody of its own. It sees nothing. Its answer: be heard where you are not, and strike while it looks at its empty hands. */
const catcher: Sort = {
  id: 'catcher', hp: 110, radius: 0.5, poise: 70, tall: 2.1, firm: 1, mass: 0.6, taken: 0.6, weight: 4, sight: 0, view: 0, hears: 5, turn: 210,
  blind: { catch: 'catch', near: 4.5 },
  phases: [phase(1, 2.0, [0.2, 1.6], [0.7, 1.4])],
  moves: table([
    // Arms wide, quite still, then everything forward to where it heard him.
    move('catch', 1.0, 1.22, 2.0, 2.5, 38, 38, { grab: true, hold: 1.1, wild: true, step: 3.6, from: 0.82, to: 1.18, turn: 170, lock: 0.78 }),
    move('missed', 0.5, 0.5, 3.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0.1, taken: 1.3 }),
    move('crush', 0.9, 0.9, 1.9, 0, 0, 0, { turn: 0, lock: 0 }),
    move('sweep', 0.72, 0.98, 1.7, 2.8, 110, 24, { shape: 'sweep', path: [110, -110], parry: true, turn: 160, lock: 0.5, wild: true, soft: 1.0, taken: 1.1 }),
  ]),
  answer: { after: 1, do: 'sweep' },
  choices: [
    { do: 'catch', gap: [0.8, 5], weight: 3, cool: 1.8, thirst: 1 },
    { do: 'sweep', gap: [0, 1.6], side: [0, 110], weight: 3, cool: 1.8 },
  ],
  links: [
    { after: 'catch', at: 1.25, when: 'missed', do: 'missed', chance: 1 },
    { after: 'catch', at: 1.25, when: 'hit', do: 'crush', chance: 1 },
  ],
};

/** 翻东西的. Looks for one thing and has forgotten which. It never looks at anybody: what it throws over its shoulder hurts. Its answer: chase it and burst its bundle. */
const thrown = (id: string, far: number): Move => move(id, 0.85, 0.95, 1.5, 1.1, 180, 12, { pose: 'throw', parry: true, shape: 'burst', at: [0, -far], turn: 0, lock: 0, shove: 0.5 });
const rummager: Sort = {
  id: 'rummager', hp: 30, radius: 0.36, poise: 25, tall: 1.15, firm: 0, mass: 1.6, wary: true, taken: 0.8, weight: 2, sight: 8, view: 180, hears: 3, turn: 420,
  digs: true, steals: true,
  phases: [phase(1, 3.5, [4.2, 7.5], [0.8, 1.9]), phase(-1, 1.7, [1, 3], [0.8, 1.5])],
  moves: table([
    thrown('throw3', 3), thrown('throw5', 5), thrown('throw7', 7),
    move('swing', 0.62, 0.84, 1.6, 1.9, 180, 16, { parry: true, shape: 'burst', turn: 0, lock: 0, soft: 0.9, taken: 1.2 }),
    // With his lead in the bundle it comes round slower and hits harder.
    move('swing2', 0.85, 1.12, 2.2, 2.4, 180, 34, { shape: 'burst', turn: 0, lock: 0, soft: 1.15, taken: 1.3 }),
    // The bundle has burst: it sits down and sorts everything anew.
    move('scatter', 0.4, 0.4, 3.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.2 }),
  ]),
  answer: { after: 1, do: 'scatter' },
  choices: [
    { do: 'throw3', gap: [1.4, 3.4], side: [150, 180], weight: 2, cool: 1.2, phase: 0, seen: 50, open: true },
    { do: 'throw5', gap: [3.2, 5.4], side: [150, 180], weight: 2, cool: 1.2, phase: 0, seen: 50, open: true },
    { do: 'throw7', gap: [5.2, 7.6], side: [150, 180], weight: 2, cool: 1.2, phase: 0, seen: 50, open: true },
    { do: 'swing', gap: [0, 1.3], side: [0, 180], weight: 3, cool: 2.4, phase: 0 },
    { do: 'swing2', gap: [0, 1.8], side: [0, 180], weight: 3, cool: 1.8, phase: 1 },
  ],
  links: [],
};

/** 一家子. Those for whom nobody came became one house. It counts: six sit there, and one place is empty. Break its legs; then they stand round the table, hand in hand. */
const household: Sort = {
  id: 'household', hp: 1400, radius: 2.3, poise: 170, calm: 8, tall: 5.2, firm: 3, mass: 0, big: true, wary: true, taken: 0.8, weight: 80, sight: 18, view: 180, hears: 18, turn: 70, boss: true,
  stays: true, open: 3.2, legs: 3, sheds: [0.42, 0.28, 0.14], mends: 'relink', edge: { ahead: 60, side: 60, near: 4 },
  gathers: { do: 'catch', heal: 0.05, speed: 3.6 },
  phases: [
    phase(1, 1.9, [0.6, 1.8], [0.9, 1.7], { pace: [1, 1.12] }),
    phase(0.55, 2.7, [0.7, 2.2], [0.7, 1.4], { pace: [1, 1.25], enter: 'collapse', tall: 1.9, radius: 1.85, less: 0.2 }),
  ],
  moves: table([
    // ── The house ──
    // It leans to one side until it nearly falls, and that is how it runs.
    move('lurch', 1.25, 1.6, 3.1, 3.7, 42, 44, { step: 5, from: 1.05, to: 1.6, turn: 75, lock: 0.95, soft: 1.65, taken: 1.25 }),
    move('kick', 0.9, 1.05, 1.8, 3.6, 180, 31, { shape: 'burst', turn: 0, lock: 0 }),
    // The other side stamps too, a moment later than one expects.
    move('kick2', 0.8, 0.95, 2.2, 3.6, 180, 31, { shape: 'burst', turn: 0, lock: 0, soft: 1.0, taken: 1.2 }),
    // The door opens, the arms of all of them come out.
    move('grab', 1.3, 1.46, 2.8, 4.6, 26, 37, { grab: true, hold: 1.2, turn: 80, lock: 1.02, soft: 1.5, taken: 1.25 }),
    move('sit', 1.5, 1.64, 3.7, 4.2, 180, 51, { shape: 'burst', turn: 0, lock: 0, guard: 60, soft: 1.7, taken: 1.35 }),
    move('catch', 0.4, 0.4, 2.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.3 }),
    move('collapse', 3.2, 3.2, 3.8, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 0.2 }),
    // ── The family ──
    move('ring', 0.95, 1.6, 2.2, 2.45, 180, 33, { shape: 'sweep', path: [185, -185], step: 1.8, from: 0.92, to: 1.22, turn: 120, lock: 0.9, soft: 1.65, taken: 1.15 }),
    move('ringback', 0.8, 1.35, 2.3, 2.45, 180, 33, { shape: 'sweep', path: [-185, 185], step: 1.8, from: 0.77, to: 1.05, turn: 120, lock: 0.75, soft: 1.4, taken: 1.2 }),
    // They run up to him and all lean in.
    move('close', 1.15, 1.3, 2.7, 2.4, 180, 42, { shape: 'burst', step: 4, from: 0.6, to: 1.1, turn: 160, lock: 0.75, soft: 1.35, taken: 1.3 }),
    move('fling', 0.8, 1.02, 1.9, 4.7, 60, 29, { shape: 'sweep', path: [56, -18], parry: true, turn: 140, lock: 0.52, soft: 1.05, taken: 1.15 }),
    // Six feet stamp on the boards one after another, 0.35 s apart. Where the seventh is missing it is still for 0.9 s; then they reach for him.
    move('count2', 3.0, 3.16, 4.6, 2.4, 180, 37, { shape: 'burst', grab: true, hold: 1.2, step: 1.5, from: 2.92, to: 3.1, turn: 60, lock: 2.9, soft: 3.2, taken: 1.4 }),
    // A hand is gone; they look for the next one.
    move('relink', 1.0, 1.0, 2.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.2 }),
  ]),
  choices: [
    { do: 'lurch', gap: [1.4, 7], weight: 3, cool: 4, phase: 0, thirst: 3 },
    { do: 'kick', gap: [0, 1.2], side: [0, 180], weight: 2.6, cool: 3, phase: 0 },
    { do: 'grab', gap: [0, 2.2], weight: 2.4, cool: 4.5, phase: 0 },
    { do: 'sit', gap: [0, 1.8], side: [0, 180], weight: 1.6, cool: 7, phase: 0 },
    { do: 'ring', gap: [0, 2.4], side: [0, 180], weight: 3, cool: 3, phase: 1 },
    { do: 'close', gap: [0.8, 4.4], side: [0, 180], weight: 2.4, cool: 4, phase: 1, thirst: 3 },
    { do: 'fling', gap: [0.2, 2.6], weight: 2.6, cool: 2.6, phase: 1 },
    { do: 'count2', gap: [0, 1.8], side: [0, 180], weight: 1.4, cool: 12, phase: 1 },
  ],
  links: [
    { after: 'kick', at: 1.1, when: 'any', do: 'kick2', chance: 0.55 },
    { after: 'ring', at: 1.65, when: 'any', do: 'ringback', chance: 0.55 },
  ],
};

// ───────── The third area: inside the pillar ─────────

/** A line on the ground: an edge that does not turn. It starts `side` metres to the right of the body and runs `yaw` degrees off its nose. */
const line = (side: number, yaw: number, reach: number): Pick<Move, 'shape' | 'path' | 'at' | 'reach'> => ({ shape: 'sweep', path: [yaw, yaw], at: [side, 0], reach });

/** 顶着的. Shoves with its shoulder and cannot stop. Its answer: let it pass. */
const leaner: Sort = {
  id: 'leaner', hp: 110, radius: 0.5, poise: 65, tall: 1.8, firm: 2, mass: 0.4, taken: 0.6, weight: 4, sight: 11, view: 75, hears: 3, turn: 150, wary: true,
  phases: [phase(1, 1.3, [1.2, 3.0], [0.4, 1.1])],
  moves: table([
    // The shoulder goes down, one foot far back; then it runs until something stops it.
    move('lean', 1.1, 2.7, 4.3, 1.25, 50, 34, { step: 9, from: 1.05, to: 2.7, turn: 170, lock: 0.95, shove: 3, heedless: [1.05, 2.9], heft: true, soft: 2.75, taken: 1.3 }),
    // The wall was there: it slides down along it.
    move('slump', 0.3, 0.3, 2.8, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.6, open: true }),
    move('press', 0.7, 0.9, 1.7, 1.2, 60, 20, { step: 0.8, from: 0.5, to: 0.8, shove: 2.4, heft: true, soft: 0.95, taken: 1.1 }),
    move('turn', 0.62, 0.8, 1.8, 1.5, 180, 22, { shape: 'burst', turn: 0, lock: 0, soft: 0.85, taken: 1.1 }),
  ]),
  answer: { after: 2, do: 'press' },
  choices: [
    { do: 'lean', gap: [0.6, 8], side: [0, 14], weight: 3, cool: 2.4, thirst: 3, seen: 60, lane: 40 },
    { do: 'press', gap: [0, 1.5], side: [0, 60], weight: 2, cool: 1.8 },
    { do: 'turn', gap: [0, 1.4], side: [80, 180], weight: 4, cool: 2 },
  ],
  links: [{ after: 'lean', at: 1.15, when: 'blocked', do: 'slump', chance: 1 }],
};

/** 改零的. Draws first, strikes afterwards, always on the line. Its answer: look at the line and not at it; or throw something at its rope. */
const recarver: Sort = {
  id: 'recarver', hp: 60, radius: 0.42, poise: 40, tall: 1.7, firm: 1, mass: 0.8, taken: 0.4, weight: 3, sight: 11, view: 85, hears: 3, turn: 200, wary: true, hangs: true,
  phases: [phase(1, 0, [0, 99], [0.9, 1.8], { lift: 1.5 }), phase(0.45, 2, [1.8, 3.2], [0.8, 1.6], { enter: 'drop' })],
  moves: table([
    move('chisel', 1.4, 1.5, 2.7, 6, 0, 30, { ...line(0, 0, 6), turn: 200, lock: 0.8, soft: 1.5, taken: 1.1 }),
    // The second line crosses the first one a moment later.
    move('cross', 1.4, 1.5, 3.7, 6, 0, 30, { ...line(0, 0, 6), turn: 200, lock: 0.8, soft: 1.9, taken: 1.2, more: [{ ...line(1.9, -28, 6.4), hit: 1.8, miss: 1.9 }] }),
    move('drop', 0.4, 0.4, 3.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.3, open: true }),
    move('peck', 0.95, 1.05, 2.1, 2.9, 0, 24, { ...line(0, 0, 2.9), turn: 200, lock: 0.45, soft: 1.05, taken: 1.2 }),
  ]),
  choices: [
    { do: 'chisel', gap: [0, 5], weight: 2, cool: 1.4, phase: 0, seen: 60 },
    { do: 'cross', gap: [1.4, 4.6], weight: 1.6, cool: 3, phase: 0, seen: 60 },
    { do: 'peck', gap: [0, 2.2], weight: 1, cool: 1.2, phase: 1 },
  ],
  links: [],
};

/** 报数的. Harms nobody; it says it on, and those above turn round. Its answer: from behind, or while it draws breath. */
const caller: Sort = {
  id: 'caller', hp: 30, radius: 0.4, poise: 25, tall: 1.5, firm: 0, mass: 0.6, weight: 2, sight: 13, view: 70, hears: 2.5, turn: 60,
  phases: [phase(1, 0, [0, 99], [0.2, 0.5])],
  moves: table([
    move('call', 1.6, 2.6, 4.6, 0, 0, 0, { turn: 60, lock: 1.5, calls: true, soft: 0, taken: 1.2 }),
  ]),
  choices: [{ do: 'call', gap: [0, 14], side: [0, 100], weight: 1, cool: 14 }],
  links: [],
};

/** 扶正的. It stands straight and as crooked as the needle; it bends everything to be like itself. Its answer: stand between the lines, and on the side to which it cannot reach. Half way it stands up straight, and the side is another. */
const straightener: Sort = {
  id: 'straightener', hp: 1700, radius: 1.0, poise: 190, calm: 8, tall: 4.4, firm: 3, mass: 0.05, big: true, wary: true, taken: 0.75, weight: 60, sight: 18, view: 180, hears: 18, turn: 48, boss: true,
  stays: true, open: 3, edge: { ahead: 60, side: 60, near: 4 }, counts: ['look1', 'look2', 'look3'],
  phases: [
    phase(1, 1.7, [0.6, 2.2], [0.5, 1.2], { pace: [1, 1.12] }),
    phase(0.5, 2.0, [0.6, 2.2], [0.4, 1.0], { pace: [1.04, 1.22], enter: 'stand' }),
  ],
  moves: table([
    // It draws, waits, and the whole ruler falls along the line.
    move('rule', 1.5, 1.6, 2.8, 9.5, 0, 48, { ...line(0, 0, 9.5), turn: 110, lock: 0.92, soft: 1.65, taken: 1.1 }),
    move('rule2', 1.6, 1.7, 3.6, 9.5, 0, 46, { ...line(0, 0, 9.5), turn: 110, lock: 0.95, soft: 2.15, taken: 1.15, more: [{ ...line(2.4, -30, 9.5), hit: 2.05, miss: 2.15 }] }),
    move('rule3', 1.7, 1.8, 4.3, 9.5, 0, 46, { ...line(0, 0, 9.5), turn: 110, lock: 0.95, soft: 2.7, taken: 1.25, more: [{ ...line(-2.4, 30, 9.5), hit: 2.15, miss: 2.25 }, { ...line(2.4, -30, 9.5), hit: 2.6, miss: 2.7 }] }),
    // Leaning to its left it does not reach there: the ruler comes from the right and stops half way.
    move('level', 0.95, 1.15, 2.3, 5.4, 0, 41, { shape: 'sweep', path: [105, -28], turn: 90, lock: 0.7, soft: 1.35, taken: 1.15 }),
    move('level2', 0.95, 1.15, 2.3, 5.4, 0, 41, { shape: 'sweep', path: [-105, 28], turn: 90, lock: 0.7, soft: 1.35, taken: 1.15 }),
    move('plumb', 0.8, 0.98, 1.9, 6.4, 0, 37, { shape: 'thrust', wide: 0.35, parry: true, turn: 120, lock: 0.58, soft: 1.0, taken: 1.1 }),
    move('brace', 0.9, 1.05, 2.6, 2.0, 0, 44, { shape: 'burst', at: [-0.9, 0.3], turn: 0, lock: 0, soft: 1.05, taken: 1.15 }),
    move('brace2', 0.9, 1.05, 2.6, 2.0, 0, 44, { shape: 'burst', at: [0.9, 0.3], turn: 0, lock: 0, soft: 1.05, taken: 1.15 }),
    // The plumb line hangs before its eyes, and for the first time it stands really straight.
    move('stand', 3.0, 3.0, 3.4, 0, 0, 0, { turn: 40, lock: 3, soft: 0, taken: 0.1 }),
    // A number changed. It looks at the needle and says it over.
    move('look1', 4.0, 4.0, 4.1, 0, 0, 0, { turn: 0, lock: 0 }), move('look2', 2.5, 2.5, 2.6, 0, 0, 0, { turn: 0, lock: 0 }), move('look3', 1.2, 1.2, 1.3, 0, 0, 0, { turn: 0, lock: 0 }),
  ]),
  choices: [
    { do: 'rule', gap: [0.6, 8], side: [0, 60], weight: 2.4, cool: 2.4, phase: 0, thirst: 2 },
    { do: 'rule2', gap: [1.2, 8], side: [0, 60], weight: 1.6, cool: 6 , phase: 0 },
    { do: 'rule2', gap: [0.6, 8], side: [0, 60], weight: 2, cool: 4, phase: 1, thirst: 2 },
    { do: 'rule3', gap: [1.2, 8], side: [0, 60], weight: 2, cool: 6, phase: 1 },
    { do: 'level', gap: [0, 4], side: [0, 165], weight: 2.6, cool: 2.4, phase: 0 },
    { do: 'level2', gap: [0, 4], side: [0, 165], weight: 2.6, cool: 2.4, phase: 1 },
    { do: 'plumb', gap: [0.4, 4.8], side: [0, 45], weight: 1.6, cool: 4 },
    { do: 'brace', gap: [0, 1.4], side: [25, 180], flank: -1, weight: 4, cool: 3.4, phase: 0 },
    { do: 'brace2', gap: [0, 1.4], side: [25, 180], flank: 1, weight: 4, cool: 3.4, phase: 1 },
  ],
  links: [{ after: 'stand', at: 3.05, when: 'any', do: 'level2', chance: 1 }],
};

// ───────── The fifth area: the cold foundry ─────────

/** 对锤的. Two who strike the same piece of lead, never both at once and never out of time. Now he is the lead between them. Its answer: roll away from the
 *  other one, never towards it; or turn one hammer aside, and the other one comes down on its back. */
const hammer = (id: string, hit: number, free: number, more: Partial<Move> = {}): Move =>
  move(id, hit, hit + 0.12, free, 2.3, 28, 24, { parry: true, wild: true, step: 0.8, from: hit - 0.26, to: hit, turn: 210, lock: hit - 0.24, soft: hit + 0.15, taken: 1.15, ...more });
const striker: Sort = {
  id: 'striker', hp: 100, radius: 0.45, poise: 65, tall: 1.8, firm: 2, mass: 0.6, taken: 0.6, weight: 5, sight: 11, view: 80, hears: 3.5, turn: 260, wary: true,
  pair: { first: 'first', second: 'second', ring: 'ring', amiss: 'amiss', alone: 'alone', keep: [1.1, 1.9], apart: 92 },
  // The two phases are the first and the second of them.
  phases: [phase(1, 2.3, [1.1, 1.9], [0.7, 1.4]), phase(-1, 2.3, [1.1, 1.9], [0.7, 1.4])],
  moves: table([
    // 0.80, 1.45, 2.10, 2.75 s: one, the other, one, the other.
    hammer('first', 0.8, 2.6), hammer('second', 1.45, 3.1), hammer('again', 0.9, 2.55),
    move('ring', 1.3, 1.42, 3.1, 2.7, 180, 21, { shape: 'burst', turn: 0, lock: 0, soft: 1.45, taken: 1.25 }),
    move('amiss', 0.2, 0.2, 2.1, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.35 }),
    hammer('alone', 0.8, 1.3, { step: 0 }),
  ]),
  // Only for the last one, once it is touched.
  choices: [{ do: 'first', gap: [0, 2.4], weight: 1, cool: 0.6, phase: 0 }, { do: 'first', gap: [0, 2.4], weight: 1, cool: 0.6, phase: 1 }],
  links: [{ after: 'first', at: 1.2, when: 'any', do: 'again', chance: 1 }, { after: 'second', at: 1.85, when: 'any', do: 'again', chance: 1 }],
};

/** 舀铅的. Looks only into its ladle. Its answer: out of the strip to the side, and after it while it carries the empty ladle back to its pool. */
const ladler: Sort = {
  id: 'ladler', hp: 80, radius: 0.45, poise: 50, tall: 1.8, firm: 1, mass: 0.8, taken: 0.7, weight: 4, sight: 12, view: 70, hears: 3, turn: 190, back: true,
  dips: { pour: 'pour', fill: 'fill', far: 8 },
  phases: [phase(1, 1.5, [3, 4.8], [0.6, 1.4]), phase(-1, 2.1, [1, 3], [0.3, 0.8])],
  moves: table([
    // The ladle goes far back, the lead hangs over its rim; then it lies along the ground, white.
    move('pour', 1.1, 1.22, 2.7, 6, 0, 14, { ...line(0, 0, 6), turn: 190, lock: 0.82, push: 10, force: 1, soft: 1.2, taken: 1, pours: { long: 6, wide: 1.2, secs: 8 } }),
    move('scoop', 0.8, 0.92, 1.9, 2.2, 30, 32, { parry: true, step: 0.5, from: 0.6, to: 0.8, turn: 200, lock: 0.56, soft: 0.95, taken: 1 }),
    move('fill', 1.3, 1.3, 1.7, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1 }),
  ]),
  choices: [
    { do: 'pour', gap: [1, 5.2], side: [0, 25], weight: 3, cool: 1, phase: 0, thirst: 2, seen: 60, open: true },
    { do: 'scoop', gap: [0, 1.5], side: [0, 70], weight: 3, cool: 2, phase: 0 },
    { do: 'scoop', gap: [0, 1.4], side: [0, 100], weight: 1, cool: 2.4, phase: 1 },
  ],
  links: [],
};

/** 不成形的. Things that would not become square, crept together. Low it leaps, tall it falls on him, long it sweeps. Blows only shake it apart;
 *  what it is lies bright in the middle for two seconds. Then it is something else. Its answer: look what it is now. */
const miscast: Sort = {
  id: 'miscast', hp: 200, radius: 0.5, poise: 78, tall: 1.0, firm: 3, mass: 0.5, taken: 0.35, weight: 8, sight: 12, view: 90, hears: 3.5, turn: 220, wary: true, open: 2.3, shapes: true,
  phases: [
    phase(1, 2.9, [1.6, 3.4], [0.6, 1.3], { tall: 1.0, radius: 0.55 }),
    phase(-1, 1.5, [0.8, 2.0], [0.6, 1.3], { tall: 2.8, radius: 0.45 }),
    phase(-1, 1.9, [1.8, 3.0], [0.6, 1.3], { tall: 1.5, radius: 0.5 }),
  ],
  moves: table([
    move('pounce', 0.85, 1.1, 2.2, 1.3, 60, 28, { parry: true, step: 3.8, from: 0.72, to: 1.08, turn: 260, lock: 0.66, soft: 1.12, taken: 0.55 }),
    move('snap', 0.5, 0.62, 1.2, 1.7, 45, 18, { parry: true, step: 0.4, from: 0.36, to: 0.5, soft: 0.65, taken: 0.5 }),
    move('topple', 1.25, 1.32, 3.0, 3.3, 18, 40, { turn: 110, lock: 0.98, shove: 1.6, soft: 1.4, taken: 0.6 }),
    move('stamp', 0.9, 1.02, 1.9, 2.1, 180, 24, { shape: 'burst', turn: 0, lock: 0, soft: 1.05, taken: 0.5 }),
    // Longer than one thinks; close to its feet there is nothing.
    move('sweep', 0.95, 1.25, 2.3, 3.9, 0, 28, { shape: 'sweep', path: [100, -100], inner: 1.0, parry: true, turn: 150, lock: 0.66, soft: 1.28, taken: 0.55 }),
    move('lash', 0.75, 0.9, 1.7, 4.3, 0, 22, { shape: 'thrust', wide: 0.25, parry: true, turn: 200, lock: 0.52, soft: 0.95, taken: 0.5 }),
  ]),
  choices: [
    { do: 'pounce', gap: [1.2, 4.4], weight: 3, cool: 1.6, phase: 0, thirst: 3 }, { do: 'snap', gap: [0, 1.3], side: [0, 70], weight: 2, cool: 1.4, phase: 0 },
    { do: 'topple', gap: [0, 2.6], side: [0, 20], weight: 3, cool: 2, phase: 1, thirst: 2 }, { do: 'stamp', gap: [0, 1.3], side: [0, 180], weight: 2.4, cool: 2.4, phase: 1 },
    { do: 'sweep', gap: [0.7, 3.2], side: [0, 70], weight: 3, cool: 1.8, phase: 2 }, { do: 'lash', gap: [1.6, 3.9], weight: 2, cool: 2, phase: 2 }, { do: 'snap', gap: [0, 0.8], side: [0, 90], weight: 2, cool: 2, phase: 2 },
  ],
  links: [],
};

/** 修边的. Whatever sticks out it cuts off: a shield held up, an arm that strikes. Whoever keeps his hands to himself it only walks round. Its answer: strike
 *  at the air, let it come, step aside; or throw a crumb of lead, and it has to pick it up. */
const trimmer: Sort = {
  id: 'trimmer', hp: 70, radius: 0.34, poise: 45, tall: 1.3, firm: 1, mass: 1.4, taken: 0.8, weight: 3, sight: 11, view: 85, hears: 4, turn: 420, wary: false,
  tidies: { do: 'tidy', far: 10, cool: 6 },
  phases: [phase(1, 3.6, [2.1, 2.9], [0.2, 0.5])],
  moves: table([
    // At the shield, twice; behind the lid he has no breath left after the second.
    move('clip', 0.62, 0.72, 1.5, 1.8, 40, 20, { parry: true, guard: 105, step: 1.8, from: 0.36, to: 0.62, turn: 320, lock: 0.44, soft: 0.75, taken: 1, trims: true }),
    move('clip2', 0.45, 0.55, 1.7, 1.8, 40, 20, { parry: true, guard: 105, step: 0.7, from: 0.25, to: 0.45, turn: 320, lock: 0.26, soft: 0.6, taken: 1.1, trims: true }),
    // At the arm that struck: it is there when the arm comes back.
    move('snip', 0.66, 0.76, 1.8, 1.9, 34, 26, { parry: true, step: 2, from: 0.36, to: 0.66, turn: 320, lock: 0.44, soft: 0.8, taken: 1.15, trims: true }),
    move('tidy', 2.0, 2.0, 2.6, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.4 }),
  ]),
  choices: [
    { do: 'clip', gap: [0, 3], side: [0, 60], weight: 4, cool: 1.4, when: 'guard' },
    { do: 'snip', gap: [0, 3.1], side: [0, 60], weight: 4, cool: 1.8, when: 'swing' },
    // It cannot wait for ever.
    { do: 'snip', gap: [0, 3], side: [0, 40], weight: 1, cool: 8, when: 'still', thirst: 5 },
  ],
  links: [{ after: 'clip', at: 0.78, when: 'guarded', do: 'clip2', chance: 1 }],
};

// ───────── The fourth area: the street of the morning weighing ─────────

/** 收早秤的. Goes from door to door and has never handed anything in. It weighs first. Its answers: carry nothing and it nods; lay it down and it bends over the heap;
 *  and whichever end of its beam goes up, the other one comes down. */
const TAKES = { weight: 5, every: 2, most: 3 };
const weigher: Sort = {
  id: 'weigher', hp: 180, radius: 0.5, poise: 75, tall: 2.5, firm: 1, mass: 0.45, taken: 0.8, weight: 6, sight: 11, view: 75, hears: 3.5, turn: 170, wary: true,
  weighs: { weigh: 'weigh', nod: 'nod', bend: 'bend', slower: 0.08 },
  phases: [phase(1, 2.0, [1, 2.2], [0.8, 1.7])],
  moves: table([
    // The pan comes to rest before his feet, and the needle takes its time.
    move('weigh', 1.6, 1.6, 2.2, 0, 0, 0, { turn: 90, lock: 0.8 }),
    move('nod', 0.7, 0.7, 1.4, 0, 0, 0, { turn: 0, lock: 0 }),
    move('bend', 1.6, 1.6, 3.4, 0, 0, 0, { turn: 0, lock: 0, taken: 1.3 }),
    // The back end goes up, the front one falls.
    move('dip', 0.9, 1.02, 2.1, 2.5, 0, 34, { shape: 'thrust', wide: 0.4, parry: true, takes: TAKES, step: 0.5, from: 0.6, to: 0.9, turn: 170, lock: 0.7, soft: 1.05, taken: 1 }),
    // The front end goes up, and it is the back one that falls.
    move('tail', 0.9, 1.02, 2.1, 1.3, 0, 34, { shape: 'burst', at: [0, -1.6], takes: TAKES, turn: 0, lock: 0, soft: 1.05, taken: 1 }),
    move('round', 0.8, 1.05, 2.3, 2.8, 0, 31, { shape: 'sweep', path: [150, -170], takes: TAKES, turn: 60, lock: 0.5, soft: 1.1, taken: 1 }),
    move('kick', 0.6, 0.7, 1.4, 1.3, 50, 18, { parry: true, takes: TAKES, turn: 200, lock: 0.42, shove: 1.8, soft: 0.75, taken: 0.9 }),
  ]),
  choices: [
    { do: 'dip', gap: [0.5, 2.3], side: [0, 30], weight: 3, cool: 1.4, thirst: 2 }, { do: 'round', gap: [0.2, 2.2], side: [0, 110], weight: 2, cool: 2.8 },
    { do: 'kick', gap: [0, 0.8], side: [0, 50], weight: 2, cool: 2.4 }, { do: 'tail', gap: [0, 1.7], side: [130, 180], weight: 5, cool: 2 },
  ],
  links: [{ after: 'weigh', at: 1.62, when: 'always', do: 'nod', chance: 1, passes: true }],
};

/** 压在底下的. Nailed itself and its things in under the boards. Its answers: tread light, and it does not hear; or let the hand miss, and strike the hand. */
const underfloor: Sort = {
  id: 'underfloor', hp: 45, radius: 0.35, poise: 25, tall: 0.5, firm: 0, mass: 0, taken: 1, weight: 3, sight: 5, view: 180, hears: 5, turn: 400, wary: true,
  under: { do: 'clutch', look: 'planks', wakes: 1 },
  phases: [phase(1, 1.9, [0, 0.4], [1.4, 2.4])],
  moves: table([
    // A board lifts by a finger's breadth, then by a hand's.
    move('clutch', 0.75, 0.9, 2.7, 0.8, 180, 8, { shape: 'burst', grab: true, hold: 1.0, turn: 0, lock: 0, soft: 0.8, taken: 1.3 }),
  ]),
  choices: [], links: [],
};

/** 晾着的. Weighed until nothing was left; at home they pegged it to the line so that it should not blow away. Its answer: stand where no line runs. */
const hungout: Sort = {
  id: 'hungout', hp: 30, radius: 0.35, poise: 20, tall: 2.2, firm: 0, mass: 0, taken: 1, weight: 2, sight: 7, view: 180, hears: 3, turn: 30, wary: true,
  line: { above: 2.4 },
  phases: [phase(1, 1.1, [0, 9], [0.7, 1.6])],
  moves: table([
    // It fills from below, as if the wind went into it, and comes down over him.
    move('drop', 0.9, 1.05, 2.7, 1.15, 180, 16, { shape: 'burst', grab: true, hold: 1.1, turn: 0, lock: 0, soft: 1.1, taken: 1.3 }),
    move('slap', 0.65, 0.78, 1.5, 1.7, 70, 12, { parry: true, turn: 300, lock: 0.5, soft: 0.8, taken: 1.1 }),
  ]),
  choices: [{ do: 'drop', gap: [0, 0.75], side: [0, 180], weight: 2.4, cool: 3 }, { do: 'slap', gap: [0, 1.2], side: [0, 180], weight: 2, cool: 1.6 }],
  links: [],
};

// ───────── The sixth area: the low pan ─────────

/** 垫着的. Lay down under the road for a moment, once. Its answer: be heavy and stand still, then it cannot get up; or be gone before it does. */
const paving: Sort = {
  id: 'paving', hp: 120, radius: 0.6, poise: 80, tall: 1.9, firm: 2, mass: 0.2, taken: 0.8, weight: 5, sight: 3, view: 180, hears: 0.5, turn: 130, wary: true,
  paves: { tremble: 'tremble', heave: 'heave', pinned: 'pinned', shell: 'shell', heavy: 2 }, plate: { back: 100, taken: 0.08 },
  phases: [phase(1, 0, [0, 1], [0.1, 0.3], { tall: 0.25, radius: 0.05 }), phase(-1, 1.5, [0.8, 2], [0.8, 1.6], { tall: 1.9, radius: 0.6 })],
  moves: table([
    // The stone shakes twice, dust comes out of the joints. It never bites by itself.
    move('tremble', 0.75, 0.75, 1.2, 0, 0, 0, { turn: 0, lock: 0 }),
    move('heave', 0.12, 0.24, 1.7, 1.2, 180, 26, { shape: 'burst', turn: 0, lock: 0, shove: 2.2, soft: 0.3, taken: 1.1 }),
    move('pinned', 0.1, 0.1, 3.1, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.3, open: true }),
    move('slab', 1.2, 1.34, 3.0, 3, 24, 40, { step: 0.6, from: 0.95, to: 1.2, turn: 110, lock: 0.92, shove: 1.6, soft: 1.36, taken: 1.25 }),
    move('edge', 0.75, 0.9, 1.6, 1.8, 70, 24, { parry: true, turn: 160, lock: 0.5, soft: 0.95, taken: 1 }),
    move('shell', 0.6, 0.6, 0.9, 0, 0, 0, { turn: 0, lock: 0 }),
  ]),
  choices: [{ do: 'slab', gap: [0.3, 2.6], side: [0, 25], weight: 3, cool: 2, phase: 1, thirst: 2 }, { do: 'edge', gap: [0, 1.2], side: [0, 80], weight: 2.4, cool: 1.8, phase: 1 }],
  links: [{ after: 'tremble', at: 0.78, when: 'near', do: 'pinned', chance: 1, load: [2, 3] }, { after: 'tremble', at: 0.8, when: 'always', do: 'heave', chance: 1 }],
};

/** 轮着背的. One carries the other, by turns. Its answer: when they change over, whoever strikes at once has only one of them to fight. */
const turntaker: Sort = {
  id: 'turntaker', hp: 165, radius: 0.5, poise: 65, tall: 2.2, firm: 1, mass: 0.5, taken: 0.75, weight: 6, sight: 11, view: 75, hears: 3, turn: 180, wary: true,
  phases: [phase(1, 2.1, [0.8, 2.2], [0.7, 1.5]), phase(0.42, 1.6, [0.6, 1.8], [0.7, 1.4], { pace: [0.88, 0.88], enter: 'kneel' })],
  moves: table([
    move('bump', 0.8, 0.95, 2.0, 1.4, 50, 28, { parry: true, step: 1.8, from: 0.58, to: 0.88, turn: 190, lock: 0.55, soft: 0.98, taken: 1 }),
    move('swing', 0.9, 1.15, 2.6, 2.7, 0, 32, { shape: 'sweep', path: [170, -190], turn: 0, lock: 0, soft: 1.18, taken: 1.1 }),
    move('bump2', 0.8, 0.95, 2.0, 1.4, 50, 28, { parry: true, step: 1.8, from: 0.58, to: 0.88, turn: 190, lock: 0.55, soft: 0.98, taken: 1 }),
    move('swing2', 0.9, 1.15, 2.6, 2.7, 0, 32, { shape: 'sweep', path: [170, -190], turn: 0, lock: 0, soft: 1.18, taken: 1.1 }),
    // Both lie on the ground nearly at the same height, then the other one gets up under him.
    move('kneel', 3.0, 3.0, 3.6, 0, 0, 0, { turn: 0, lock: 0, soft: 0.2, taken: 1.3, open: true }),
    // Heavier now: it lets itself fall backwards.
    move('sag', 0.9, 1.02, 2.8, 1.5, 0, 36, { shape: 'burst', at: [0, -1.1], turn: 0, lock: 0, soft: 1.05, taken: 1.25 }),
  ]),
  choices: [
    { do: 'bump', gap: [0.4, 2.9], side: [0, 40], weight: 3, cool: 1.4, phase: 0, thirst: 2 }, { do: 'swing', gap: [0, 1.9], side: [0, 180], weight: 2.2, cool: 2.4, phase: 0 },
    { do: 'bump2', gap: [0.4, 2.9], side: [0, 40], weight: 3, cool: 1.4, phase: 1, thirst: 2 }, { do: 'swing2', gap: [0, 1.9], side: [0, 180], weight: 2.2, cool: 2.4, phase: 1 },
    { do: 'sag', gap: [0, 1.4], side: [110, 180], weight: 6, cool: 2.4, phase: 1 },
  ],
  links: [],
};

/** 陷着的. Two hands in the lead that comes over the ground. Light ones it draws down; a heavy one draws it out. */
const sunk: Sort = {
  id: 'sunk', hp: 50, radius: 0.3, poise: 30, tall: 0.5, firm: 0, mass: 0, taken: 1, weight: 3, sight: 7, view: 180, hears: 7, turn: 400, wary: true,
  under: { do: 'reach', look: 'lead' },
  phases: [phase(1, 2.5, [0, 0.4], [0.5, 1.1])],
  moves: table([
    move('reach', 0.6, 0.76, 2.4, 0.85, 180, 4, { shape: 'burst', grab: true, hold: 1.1, turn: 0, lock: 0, soft: 0.6, taken: 1.2 }),
    move('pull', 0.5, 0.6, 1.8, 1.3, 180, 30, { shape: 'burst', turn: 0, lock: 0, soft: 0.65, taken: 1.2 }),
    move('hauled', 0.3, 0.3, 3.4, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.4, open: true }),
  ]),
  choices: [],
  links: [{ after: 'reach', at: 0.82, when: 'hit', do: 'hauled', chance: 1, load: [2, 3] }, { after: 'reach', at: 0.82, when: 'hit', do: 'pull', chance: 1 }],
};

/** 替众人背的. Three streets, one below the other, and he goes through the floor of two of them. He gets heavier, slower and lower, and the room gets smaller. He never
 *  takes anything: he comes to fetch it. Its answers: stand where the shoulder has not sunk; go in to his legs when the back swings; the knee costs him most; carry
 *  nothing, and his hand finds nothing; lay it down, and he turns away to pick it up. */
const allbearer: Sort = {
  id: 'allbearer', hp: 1900, radius: 1.15, poise: 200, calm: 8, tall: 3.6, firm: 3, mass: 0.05, big: true, wary: true, taken: 0.75, weight: 100, sight: 20, view: 180, hears: 20, turn: 60, boss: true,
  stays: true, open: 3, edge: { ahead: 60, side: 60, near: 4 },
  bears: { offer: 'offer', empty: 'empty', gaze: 'gaze', stoop: 'stoop', most: 3, more: 0.06, grown: [1, 1.2, 1.2], shed: 'shed', lump: { r: 0.8, secs: 1, damage: 42, push: 40 }, rush: 'shoulder', stub: 'stub', press: 'press', spare: 'spare' },
  // Bent and then on all fours his head and arms reach farther out: he is thicker to the front then, or whoever strikes stands under them unseen (check/seen.mjs).
  phases: [
    phase(1, 1.9, [0.6, 2.4], [0.4, 1.1], { pace: [1, 1] }), phase(0.65, 1.6, [0.6, 2.2], [0.35, 0.9], { pace: [0.92, 0.92], enter: 'sink', tall: 3.2, radius: 1.15, front: 1.8 }),
    phase(0.3, 1.1, [0.4, 2], [0.3, 0.8], { pace: [0.84, 0.84], enter: 'sink', tall: 2.4, radius: 1.2, front: 2.4 }),
  ],
  moves: table([
    // One shoulder goes down, and then all of him.
    move('shoulder', 1.1, 1.42, 2.9, 1.25, 0, 62, { shape: 'burst', at: [0, 0.8], step: 6, from: 1.0, to: 1.45, turn: 110, lock: 0.9, shove: 1.6, soft: 1.52, taken: 1.5 }),
    move('stub', 0.1, 0.1, 2.8, 0, 0, 0, { turn: 0, lock: 0, soft: 0.1, taken: 1.35 }),
    // He turns away, and what he has on his back comes round. Whoever stands at his legs is under it.
    move('sway', 1.2, 1.45, 2.8, 4.4, 0, 62, { shape: 'sweep', path: [100, -100], inner: 2.1, turn: 80, lock: 0.8, shove: 1.8, soft: 1.5, taken: 1.7 }),
    move('shed', 0.7, 0.7, 1.7, 0, 0, 0, { turn: 60, lock: 0.7 }),
    move('knee', 1.3, 1.42, 3.9, 3.4, 180, 65, { shape: 'burst', turn: 0, lock: 0, shove: 1.8, soft: 1.45, taken: 1.35 }),
    move('press', 1.1, 1.22, 2.5, 1.3, 0, 64, { shape: 'burst', at: [0.2, 2.5], turn: 90, lock: 0.92, step: 0.5, from: 0.8, to: 1.1, soft: 1.25, taken: 1.1 }),
    move('spare', 1.1, 1.1, 4.2, 0, 0, 0, { turn: 90, lock: 0.92, step: 0.5, from: 0.8, to: 1.1, soft: 1.3, taken: 1.2 }),
    // Whoever stands behind him is sat upon.
    move('sit', 0.95, 1.08, 2.5, 1.9, 0, 60, { shape: 'burst', at: [0, -1.5], turn: 0, lock: 0, soft: 1.1, taken: 1.2 }),
    // Give it to me. Nothing keeps the hand off, and it hardly hurts; one step to the side is enough.
    move('offer', 1.6, 1.85, 3.1, 3.1, 0, 3, { arc: 26, grab: true, hold: 0.5, takes: { weight: 99999 }, step: 1.4, from: 0.5, to: 1.6, turn: 50, lock: 1.3, soft: 1.9, taken: 1.1 }),
    // He lays it with the rest, and takes his time over it.
    move('hoist', 0.4, 0.4, 3.0, 0, 0, 0, { turn: 0, lock: 0, taken: 1.35 }),
    move('empty', 1.6, 1.6, 1.8, 0, 0, 0, { step: 1.4, from: 0.5, to: 1.6, turn: 50, lock: 1.3 }),
    move('gaze', 0.1, 0.1, 2.5, 0, 0, 0, { turn: 0, lock: 0, taken: 1.15 }),
    move('stoop', 0.5, 0.5, 3.0, 0, 0, 0, { turn: 0, lock: 0, taken: 1.3 }),
    // Both hands on the ground, and the ground does not hold.
    move('sink', 1.7, 1.7, 2.7, 0, 0, 0, { turn: 0, lock: 0, taken: 0.15 }),
    move('quake', 1.2, 1.4, 3.9, 6, 180, 50, { shape: 'burst', turn: 0, lock: 0, shove: 1.4, soft: 2.2, taken: 1.2, more: [{ shape: 'burst', reach: 6, hit: 2.0, miss: 2.2 }] }),
    move('crawl', 1.4, 1.74, 3.9, 1.3, 0, 65, { shape: 'burst', at: [0, 0.9], step: 5, from: 1.3, to: 1.8, turn: 90, lock: 1.15, shove: 1.8, soft: 1.82, taken: 1.3 }),
  ]),
  choices: [
    { do: 'shoulder', gap: [1.6, 8], side: [0, 40], weight: 3, cool: 4, phase: 0, thirst: 2 }, { do: 'shoulder', gap: [1.8, 8], side: [0, 40], weight: 2.4, cool: 5, phase: 1, thirst: 2 },
    { do: 'sway', gap: [0, 3.6], side: [0, 100], weight: 2.6, cool: 3, phase: 0 }, { do: 'sway', gap: [0, 4], side: [0, 100], weight: 2.4, cool: 3, phase: 1 },
    { do: 'press', gap: [0, 3], side: [0, 35], weight: 2.4, cool: 2 }, { do: 'sit', gap: [0, 1.8], side: [115, 180], weight: 5, cool: 3 },
    { do: 'knee', gap: [0, 1.6], side: [0, 180], weight: 2.2, cool: 5, phase: 0 }, { do: 'knee', gap: [0, 1.8], side: [0, 180], weight: 2.4, cool: 5, phase: 1 },
    { do: 'shed', gap: [3.8, 12], side: [0, 180], weight: 1.6, cool: 7, phase: 0 }, { do: 'shed', gap: [3.4, 12], side: [0, 180], weight: 2, cool: 6, phase: 1 },
    { do: 'offer', gap: [0.2, 4], side: [0, 40], weight: 1.8, cool: 9 },
    { do: 'quake', gap: [0, 5], side: [0, 180], weight: 2.6, cool: 6, phase: 2 }, { do: 'crawl', gap: [1, 7], side: [0, 40], weight: 3, cool: 4, phase: 2, thirst: 2 },
  ],
  links: [{ after: 'offer', at: 1.95, when: 'hit', do: 'hoist', chance: 1 }, { after: 'empty', at: 1.62, when: 'always', do: 'gaze', chance: 1 }],
};

// ───────── The High Pan ─────────

/** 倒着走的. It lives on the ceiling and wants somebody who holds it down. Its answer: watch its shadow on the ground, and lead it to where there is no ceiling. */
const inverted: Sort = {
  id: 'inverted', hp: 85, radius: 0.4, poise: 45, tall: 1.2, firm: 0, mass: 2, wary: true, taken: 1, weight: 1, sight: 9, view: 200, hears: 4, turn: 200,
  ceils: { drop: 'drop', leap: 'leap', cling: 'cling', climb: 'climb', below: 1.1 },
  phases: [phase(1, 2.7, [0, 0.4], [1.0, 2.0])],
  moves: table([
    // The shadow stands still on him: both hands let go, a breath, and it hangs down to his shoulders. The hands are at his height then, and they stay there.
    move('drop', 0.95, 1.1, 2.9, 0.95, 180, 57, { shape: 'burst', grab: true, hold: 1.0, turn: 0, lock: 0, soft: 1.12, taken: 1.25 }),
    move('leap', 0.9, 1.15, 1.7, 1.2, 60, 50, { grab: true, hold: 0.8, step: 2.4, from: 0.62, to: 1.0, turn: 120, lock: 0.6 }),
    // No ceiling: it lies in the air and holds on to whatever stands there.
    move('cling', 0.2, 0.2, 3.6, 0, 0, 0, { turn: 0, lock: 0, soft: 0.1, taken: 1.4, open: true }),
    move('climb', 1.0, 1.0, 1.7, 0, 0, 0, { turn: 0, lock: 0, taken: 1.1 }),
  ]),
  choices: [],
  links: [{ after: 'leap', at: 1.2, when: 'missed', do: 'cling', chance: 1 }],
};

/** 打扫的. The politest of all. It never hurts anybody, it only pushes. Its answer: not between it and the edge; to its side, while it draws the board back. */
const sweeper: Sort = {
  id: 'sweeper', hp: 130, radius: 0.5, poise: 65, tall: 2.3, firm: 1, mass: 0.4, taken: 0.9, weight: 3, sight: 12, view: 80, hears: 3, turn: 110,
  plate: { back: 0, taken: 0.12, front: 48 }, greets: 'bow', broom: { do: 'sweep', far: 9 },
  phases: [phase(1, 1.8, [1.4, 2.8], [0.9, 1.8])],
  moves: table([
    move('bow', 1.2, 1.2, 1.7, 0, 0, 0, { turn: 60, lock: 0.4 }),
    // The board is set down on the ground, the shoulders come over it; then five metres straight on.
    move('sweep', 1.05, 1.95, 3.5, 1.5, 38, 0, { force: 3, push: 0, guard: 14, heft: true, shove: 5, straight: true, stop: 0.04, step: 4.6, from: 1.05, to: 1.95, turn: 110, lock: 0.86, bare: [2.0, 3.4], soft: 2.0, taken: 1.15 }),
    // One who has come round: the handle, short.
    move('nudge', 0.7, 0.82, 1.5, 1.7, 75, 0, { force: 2, push: 0, guard: 10, parry: true, shove: 2.2, turn: 190, lock: 0.48, bare: [0.84, 1.45], soft: 0.86, taken: 1 }),
  ]),
  choices: [{ do: 'sweep', gap: [0.6, 4.6], side: [0, 30], weight: 3, cool: 2.4, thirst: 2 }, { do: 'nudge', gap: [0, 1.2], side: [0, 120], weight: 2, cool: 1.6 }],
  links: [],
};

/** 打结的. Ties up everybody so that nobody gets lost. Its answer: aside while its hand goes round; tied, pull the rope tight and strike it. */
const knotter: Sort = {
  id: 'knotter', hp: 65, radius: 0.45, poise: 60, tall: 1.25, firm: 0, mass: 1, taken: 1, weight: 2, sight: 13, view: 80, hears: 4, turn: 220, back: true,
  phases: [phase(1, 2.2, [3.6, 6.4], [0.9, 1.8])],
  moves: table([
    // The hand goes round twice above its head, then once more, and it flies.
    move('noose', 1.0, 1.05, 2.2, 0, 0, 0, { force: 1, push: 0, guard: 0, turn: 200, lock: 0.9, soft: 1.1, taken: 1.1, lob: { what: 'noose', speed: 9, r: 0.35 }, ropes: { long: 4, stays: 8 } }),
    // It begins while he is still coming, and takes one step: whoever is already striking would only break it.
    move('slap', 0.6, 0.74, 1.7, 1.7, 50, 34, { parry: true, step: 1.0, from: 0.46, to: 0.7, turn: 200, lock: 0.42, soft: 0.8 }),
  ]),
  choices: [{ do: 'noose', gap: [1.1, 9], side: [0, 40], weight: 3, cool: 11.5, open: true, seen: 100 }, { do: 'slap', gap: [0, 2.2], side: [0, 60], weight: 4, cool: 2.2 }],
  links: [],
};

/** 收绳的. He holds all of them and cannot let go. He never leaves his winch; whoever is tied to him comes to him. Its answers: cut the rope while it draws, or run along with it and strike first;
 *  cut somebody else's, and he forgets everybody; and at the end let him tie his knots. */
const gatherer: Sort = {
  id: 'gatherer', hp: 2200, radius: 1.5, poise: 210, calm: 8, tall: 3.4, firm: 3, mass: 0, big: true, wary: true, taken: 0.8, weight: 130, sight: 26, view: 200, hears: 26, turn: 70, boss: true, stays: true, open: 3,
  edge: { ahead: 60, side: 60, near: 4 },
  reels: { noose: 'noose', tether: 'tether', snapped: 'snapped', grasp: 'grasp', glance: 'glance', less: 0.4, most: 4, ties: 'ties', last: 0.05 },
  phases: [phase(1, 0, [0, 30], [0.8, 1.7]), phase(0.52, 0, [0, 30], [0.6, 1.3], { pace: [1, 1.12], enter: 'gather' })],
  moves: table([
    // One arm winds up behind him, the loop goes round in the air; then it flies, holds, and the arm turns.
    move('noose', 1.25, 1.3, 4.0, 0, 0, 0, { force: 1, push: 0, guard: 0, turn: 90, lock: 1.1, soft: 1.4, taken: 1.05, lob: { what: 'noose', speed: 13, r: 0.4 }, ropes: { long: 24, stays: 8, hauls: { after: 0.5, speed: 9 } } }),
    // Whoever he has drawn in is held under his arm; it comes down late enough to be gone.
    move('press', 0.95, 1.02, 2.9, 1.3, 0, 82, { shape: 'burst', at: [0, 2.9], turn: 110, lock: 0.74, shove: 1.5, soft: 1.15, taken: 1.15 }),
    move('spool', 1.15, 1.42, 3.0, 4.7, 0, 76, { shape: 'sweep', path: [115, -115], turn: 60, lock: 0.7, shove: 1.6, soft: 1.45, taken: 1.15 }),
    move('spool2', 1.15, 1.42, 3.0, 4.7, 0, 76, { shape: 'sweep', path: [-115, 115], turn: 60, lock: 0.7, shove: 1.6, soft: 1.45, taken: 1.15 }),
    // A rope's end, straight down over the whole place.
    move('lash', 1.2, 1.26, 2.5, 13, 0, 71, { shape: 'thrust', wide: 0.55, inner: 2, turn: 80, lock: 0.95, soft: 1.35, taken: 1.05 }),
    // All of him turns once: whoever stood in his back is thrown off.
    move('unwind', 1.25, 1.45, 3.0, 3.6, 180, 79, { shape: 'burst', turn: 0, lock: 0, shove: 2.2, soft: 1.5, taken: 1.25 }),
    move('snapped', 0.3, 0.3, 2.9, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.35 }),
    // Somebody flies away. He has nothing left for the one who stands before him.
    move('grasp', 0.5, 0.5, 2.6, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.25 }),
    move('glance', 0.2, 0.2, 1.1, 0, 0, 0, { turn: 0, lock: 0, taken: 1.1 }),
    // All the ropes into one hand; from now on there is only one between him and you.
    move('gather', 1.8, 1.8, 3.0, 0, 0, 0, { turn: 0, lock: 0, taken: 0.2 }),
    move('tether', 1.0, 1.05, 2.0, 0, 0, 0, { force: 1, push: 0, guard: 0, turn: 120, lock: 0.9, soft: 1.1, taken: 1.05, lob: { what: 'noose', speed: 15, r: 0.45 }, ropes: { long: 7, stays: 20 } }),
    // One end after the other to the rings in the ground, his back to everybody.
    move('ties', 6.2, 6.2, 60, 0, 0, 0, { turn: 0, lock: 0, taken: 1 }),
  ]),
  choices: [
    { do: 'noose', gap: [1.2, 24], side: [0, 60], weight: 6, cool: 7, phase: 0, thirst: 2 }, { do: 'press', gap: [0, 2.8], side: [0, 40], weight: 2.6, cool: 2 },
    { do: 'spool', gap: [0, 3.4], side: [0, 120], weight: 2.2, cool: 3 }, { do: 'spool2', gap: [0, 3.4], side: [0, 120], weight: 2.2, cool: 3 },
    { do: 'lash', gap: [2.4, 12], side: [0, 30], weight: 2.2, cool: 3, thirst: 2 }, { do: 'unwind', gap: [0, 2.2], side: [0, 180], weight: 1.6, cool: 5 }, { do: 'unwind', gap: [0, 2.6], side: [110, 180], weight: 5, cool: 3 },
  ],
  links: [{ after: 'noose', at: 3.0, when: 'near', do: 'press', chance: 1 }],
};

// ───────── The Hauling Chain ─────────

/** 贴着听的. Listens all night whether the joint creaks. Its answer: walk, or keep to the felt; standing before it, there is nothing it can do. */
const listener: Sort = {
  id: 'listener', hp: 95, radius: 0.55, poise: 40, tall: 1.7, firm: 0, mass: 0, taken: 1, weight: 3, sight: 0, view: 0, hears: 0, turn: 60,
  rings: { do: 'knock', quiet: 6 },
  phases: [phase(1, 0, [0, 30], [0.5, 0.9])],
  moves: table([
    // The hand goes up and stops; a line of rust leaps up towards the place it has heard; then it runs along there, as fast as one can see. Under its hands it does not begin.
    move('knock', 1.4, 2.3, 3.1, 26, 0, 42, { shape: 'thrust', wide: 0.5, inner: 1.6, iron: true, turn: 200, lock: 0.6, guard: 26, shove: 1.2, soft: 1.5, taken: 1.1 }),
  ]),
  choices: [], links: [],
};

/** 一个拉一个的. Four who hold on to each other, hand in hand, from a beam far up. Its answer: light, let it take you up; heavy, let it take hold, and down it comes. */
const linked: Sort = {
  id: 'linked', hp: 180, radius: 0.45, poise: 60, tall: 2.6, firm: 1, mass: 0, taken: 1, weight: 6, sight: 6, view: 180, hears: 5, turn: 70, wary: true,
  joined: { hands: 'reach', torn: 'torn', pulled: 'pulled', below: 100, into: 'linked-one', count: 3, lie: { cut: 1.3, pulled: 2.8 } },
  phases: [phase(1, 0, [0, 30], [1.0, 1.9])],
  moves: table([
    // Both hands open, and sink, and wait a little. Can you reach?
    move('reach', 1.1, 1.35, 2.9, 1.5, 45, 0, { force: 2, grab: true, hold: 0.7, hoists: true, turn: 70, lock: 0.85, soft: 1.4, taken: 1.15 }),
    move('clap', 0.85, 1.0, 2.1, 1.8, 55, 36, { parry: true, turn: 90, lock: 0.6, soft: 1.05, taken: 1.1 }),
    // What holds lets go: struck through, or too heavy.
    move('torn', 0.7, 0.7, 1.4, 0, 0, 0, { turn: 0, lock: 0 }),
    move('pulled', 0.9, 0.9, 1.6, 0, 0, 0, { turn: 0, lock: 0 }),
  ]),
  choices: [{ do: 'reach', gap: [0, 1.3], side: [0, 40], weight: 3, cool: 3.2 }, { do: 'clap', gap: [0, 1.5], side: [0, 60], weight: 1.6, cool: 2.4 }],
  links: [],
};
/** One of them by itself, on the ground. It only wants a hand to hold. */
const linkedOne: Sort = {
  id: 'linked-one', hp: 40, radius: 0.4, poise: 20, tall: 0.7, firm: 0, mass: 1, taken: 1, weight: 0, sight: 14, view: 180, hears: 6, turn: 150,
  phases: [phase(1, 1.3, [0.2, 1.0], [0.9, 1.9])],
  moves: table([move('clutch', 0.8, 0.95, 1.9, 1.35, 45, 16, { parry: true, step: 0.7, from: 0.55, to: 0.85, turn: 150, lock: 0.58, soft: 1.0, taken: 1.15 })]),
  choices: [{ do: 'clutch', gap: [0, 1.4], side: [0, 35], weight: 1, cool: 1.8 }],
  links: [],
};

/** 刮锈的. Afraid that the chain rusts through, and so it scrapes it thin. Its answer: out of the red cloud and wait at its edge, or round it, to the bag. */
const scraper: Sort = {
  id: 'scraper', hp: 115, radius: 0.45, poise: 55, tall: 1.55, firm: 1, mass: 0.8, taken: 1, weight: 4, sight: 12, view: 75, hears: 3.5, turn: 260,
  rusts: { do: 'puff', burst: 'burst', r: 2.2, secs: 3, holds: 30 },
  phases: [phase(1, 3.3, [0.3, 1.3], [0.7, 1.5]), phase(0, 3.5, [0.3, 1.3], [0.7, 1.4])],
  moves: table([
    // One blade across, the other after it; then it scrapes over the ground and is slow for once.
    move('scrape', 0.55, 0.68, 1.35, 1.6, 65, 22, { parry: true, step: 0.8, from: 0.3, to: 0.58, turn: 260, lock: 0.36, soft: 0.75 }),
    move('scrape2', 0.5, 0.63, 1.65, 1.7, 65, 38, { parry: true, force: 2, step: 0.6, from: 0.28, to: 0.52, turn: 200, lock: 0.3, soft: 0.7, taken: 1.15 }),
    // Both together from above, pushed on along the ground.
    move('plane', 0.95, 1.2, 2.2, 1.7, 30, 38, { parry: true, step: 2.6, from: 0.75, to: 1.15, turn: 200, lock: 0.72, soft: 1.25, taken: 1.2 }),
    // A hand into the bag, a step back, and nobody sees anybody.
    move('puff', 0.5, 0.5, 1.1, 0, 0, 0, { turn: 200, lock: 0.4, step: -1.4, from: 0.5, to: 0.85 }),
    move('burst', 0.1, 0.1, 2.2, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.3 }),
  ]),
  choices: [
    { do: 'scrape', gap: [0, 1.9], weight: 3, cool: 1.0, thirst: 2 }, { do: 'plane', gap: [1.2, 3.6], weight: 2, cool: 4, thirst: 3 },
    { do: 'puff', gap: [0, 2], side: [0, 60], weight: 1.6, cool: 8, phase: 0 },
  ],
  links: [{ after: 'scrape', at: 0.72, when: 'any', do: 'scrape2', chance: 0.7 }],
};

// ───────── The Mud Bed ─────────

/** 躺不住的. Dug its own way down and cannot stay. Its answer: leave it alone; or give it something that holds it down. */
const unsettled: Sort = {
  id: 'unsettled', hp: 70, radius: 0.45, poise: 30, tall: 0.8, firm: 0, mass: 0.8, taken: 1, weight: 2, sight: 0, view: 0, hears: 0, turn: 140,
  rests: 1.5, sinks: { do: 'settles', near: 1.8, again: 14 },
  phases: [phase(1, 1.1, [0.1, 0.5], [0.8, 1.6])],
  moves: table([
    // It sits up and puts both arms round him, and is as heavy as it can be.
    move('hugs', 1.0, 1.2, 2.3, 1.15, 60, 0, { force: 2, grab: true, hold: 2.4, drains: 26, turn: 120, lock: 0.8, step: 0.5, from: 0.8, to: 1.1, soft: 1.25, taken: 1.2 }),
    move('settles', 1.6, 1.6, 3.2, 0, 0, 0, { turn: 0, lock: 0 }),
  ]),
  choices: [{ do: 'hugs', gap: [0, 0.8], side: [0, 70], weight: 1, cool: 4 }],
  links: [],
};

/** 栽下去的. Tied stones to himself and went in as far as the waist. Its answer: round it, or set a little weight down before it. */
const planted: Sort = {
  id: 'planted', hp: 190, radius: 0.55, poise: 90, tall: 1.2, firm: 2, mass: 0, taken: 0.85, weight: 12, sight: 5.5, view: 180, hears: 4, turn: 55, wary: true,
  sinks: { do: 'settles', near: 3 },
  phases: [phase(1, 0, [0, 30], [1.0, 2.0])],
  moves: table([
    // An arm goes far out and lies down on the grass; then it comes, slowly, along the ground.
    move('mows', 1.35, 1.9, 3.1, 3.4, 0, 44, { shape: 'sweep', path: [110, -80], band: [0, 0.8], turn: 55, lock: 0.9, soft: 1.95, taken: 1.25 }),
    move('mows2', 1.35, 1.9, 3.1, 3.4, 0, 44, { shape: 'sweep', path: [-110, 80], band: [0, 0.8], turn: 55, lock: 0.9, soft: 1.95, taken: 1.25 }),
    move('beats', 1.0, 1.12, 2.1, 1.7, 40, 36, { turn: 80, lock: 0.7, soft: 1.15, taken: 1.15 }),
    move('settles', 1.9, 1.9, 3.6, 0, 0, 0, { turn: 0, lock: 0 }),
  ]),
  choices: [{ do: 'mows', gap: [0.6, 3.2], side: [0, 60], weight: 2, cool: 1.5 }, { do: 'mows2', gap: [0.6, 3.2], side: [0, 60], weight: 2, cool: 1.5 }, { do: 'beats', gap: [0, 1.2], side: [0, 50], weight: 3, cool: 1.2 }],
  links: [],
};

// ───────── Up the Pillar ─────────

/** 抄写的. Copies what comes up from below and sends it on. Its answer: not into the wet ink; and strike while it blows on the page. */
const copyist: Sort = {
  id: 'copyist', hp: 210, radius: 0.45, poise: 60, tall: 1.75, firm: 1, mass: 0.7, taken: 1, weight: 10, sight: 11, view: 75, hears: 3, turn: 220,
  blows: { do: 'dries', after: 3 },
  phases: [phase(1, 2.5, [1.2, 2.6], [0.7, 1.5])],
  moves: table([
    // One line along the ground, away from itself: wet for a while.
    move('line', 0.85, 1.0, 1.7, 2.7, 0, 38, { shape: 'thrust', wide: 0.35, parry: true, step: 0.8, from: 0.5, to: 0.9, turn: 200, lock: 0.62, soft: 1.05, pours: { long: 3.4, wide: 0.9, secs: 7, what: 'ink' } }),
    move('stroke', 0.65, 0.8, 1.5, 2.3, 0, 33, { shape: 'sweep', path: [95, -70], parry: true, step: 0.5, from: 0.35, to: 0.7, turn: 220, lock: 0.44, soft: 0.85 }),
    move('stroke2', 0.55, 0.7, 1.5, 2.3, 0, 33, { shape: 'sweep', path: [-95, 70], parry: true, step: 0.5, from: 0.25, to: 0.6, turn: 180, lock: 0.34, soft: 0.75 }),
    // The page is full. It bends down to it and blows until it is dry.
    move('dries', 0.5, 0.5, 2.9, 0, 0, 0, { turn: 0, lock: 0, soft: 0.3, taken: 1.35 }),
  ]),
  choices: [{ do: 'line', gap: [0.8, 3.2], side: [0, 30], weight: 3, cool: 3 }, { do: 'stroke', gap: [0, 1.9], side: [0, 45], weight: 2, cool: 1.4, thirst: 2 }],
  links: [{ after: 'stroke', at: 0.85, when: 'any', do: 'stroke2', chance: 0.6 }],
};
/** The one who writes something else. It looks up only when it is struck. */
const still: Sort = { ...copyist, id: 'copyist-still', sight: 0, view: 0, hears: 0 };

/** 秤上的影子. He himself, as he stood on the scale. No life beyond his own measure; it is hard because it is as good as he is. */
const shadow: Sort = {
  id: 'shadow', hp: 1500, radius: 0.4, poise: 200, calm: 6, tall: 1.8, firm: 2, mass: 0.4, wary: true, taken: 1, weight: 0, sight: 30, view: 200, hears: 30, turn: 320, boss: true, stays: true, last: true,
  edge: { ahead: 60, side: 60, near: 4 },
  mirrors: {
    // As light, as even, as heavy, as pressed down as he goes.
    grades: [{ speed: 4.2, pace: 0.66, damage: 0.95, taken: 1.05 }, { speed: 3.7, pace: 0.6, damage: 1, taken: 1 }, { speed: 2.9, pace: 0.54, damage: 1.1, taken: 0.88 }, { speed: 1.7, pace: 0.46, damage: 1.25, taken: 0.78 }],
    harm: { light: 52, heavy: 78 },
    kinds: { far: ['run-hit'], near: ['roll-hit'], light: ['light1'], heavy: ['heavy'], parry: ['ward'] },
    most: 1.25, back: 1.25,
    asks: [[0.85, 1.35], [0.68, 1.6], [0.5, 1.9], [0.32, 2.25], [0.16, 2.7]], ask: 'asks', down: 'goes-down', waits: 'waits',
    tricks: { holds: 0.65, hold: [0.35, 0.7], seen: 0.37, turns: 1, leaps: 0.8, presses: 0.2 },
  },
  phases: [phase(1, 3.7, [1.4, 3.0], [0.4, 0.9])],
  moves: table([
    // His own blows come in here as soon as it sees what he has in his hand (foes/pack.ts); these stand for the straight sword until then.
    move('light1', 0.28, 0.38, 0.86, 2.2, 0, 46, { shape: 'sweep', path: [75, -65], parry: true }), move('light2', 0.24, 0.34, 0.84, 2.2, 0, 46, { shape: 'sweep', path: [-75, 65], parry: true }), move('light3', 0.4, 0.5, 1.08, 2.4, 0, 50, { shape: 'thrust', wide: 0.32, parry: true }),
    move('heavy', 0.6, 0.72, 1.3, 2.75, 0, 70, { shape: 'thrust', wide: 0.2 }), move('run-hit', 0.3, 0.42, 0.98, 2.3, 0, 52, { shape: 'sweep', path: [80, -60], step: 1.7, from: 0, to: 0.36, parry: true }), move('roll-hit', 0.2, 0.3, 0.78, 2.4, 0, 46, { shape: 'thrust', wide: 0.24, step: 0.8, from: 0, to: 0.24, parry: true }),
    // Open hands before it: a blow from the front springs off, and it answers. A strong one goes through.
    move('ward', 0.35, 0.35, 1.3, 0, 0, 0, { turn: 200, lock: 0.35 }),
    move('asks', 1.0, 1.0, 4.6, 0, 0, 0, { turn: 60, lock: 0.8, armour: [0, 99, 9] }),
    move('goes-down', 3.0, 3.0, 3.6, 0, 0, 0, { turn: 0, lock: 0, armour: [0, 99, 9] }),
    move('waits', 99999, 99999, 99999, 0, 0, 0, { turn: 0, lock: 0, armour: [0, 99999, 9] }),
  ]),
  choices: [], links: [],
};

const foes: Record<string, Sort> = { tethered, leadback, hookarm: hooker, swallower, shutin, catcher, rummager, household, leaner, recarver, caller, straightener, striker, ladler, miscast, trimmer, weigher, underfloor, hungout, paving, turntaker, sunk, allbearer, inverted, sweeper, knotter, gatherer, listener, linked, 'linked-one': linkedOne, scraper, unsettled, planted, copyist, 'copyist-still': still, shadow };
/** The foes first met in areas four to six: by then he has grown faster than they have (docs/NUMBERS.md 19), so each of their blows takes this much more. Only the damage: what a blow does to his footing and what it costs to hold it off stay as they are written above. */
const HARDER = 1.25;
for (const id of ['weigher', 'hungout', 'underfloor', 'paving', 'turntaker', 'ladler', 'miscast', 'trimmer', 'striker', 'sunk']) for (const m of Object.values(foes[id].moves)) m.damage = Math.round(m.damage * HARDER);
export default foes;

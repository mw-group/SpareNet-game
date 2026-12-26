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
  id: 'shutin', hp: 95, radius: 0.6, poise: 70, tall: 2.1, firm: 2, mass: 0.3, wary: true, taken: 0.7, weight: 5, sight: 3.4, view: 180, hears: 1.6, turn: 130,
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
    move('whirl', 0.75, 1.0, 1.9, 2.2, 180, 22, { shape: 'burst', turn: 0, lock: 0, bare: [0.7, 1.7], soft: 0.75, taken: 1 }),
  ]),
  fells: { do: 'fall', cool: 12 },
  choices: [
    { do: 'gulp', gap: [0, 2.2], weight: 3, cool: 3, thirst: 2 },
    { do: 'slam', gap: [0, 1.5], side: [0, 60], weight: 2.4, cool: 1.8 },
    { do: 'tip', gap: [0.8, 3], weight: 2, cool: 4 },
    { do: 'whirl', gap: [0, 1.4], side: [75, 180], weight: 5, cool: 2.6 },
  ],
  links: [{ after: 'slam', at: 0.85, when: 'any', do: 'gulp', chance: 0.3 }],
};

/** 接人的. Waits with its arms open for somebody of its own. It sees nothing. Its answer: be heard where you are not, and strike while it looks at its empty hands. */
const catcher: Sort = {
  id: 'catcher', hp: 85, radius: 0.5, poise: 70, tall: 2.1, firm: 1, mass: 0.6, taken: 0.6, weight: 4, sight: 0, view: 0, hears: 5, turn: 210,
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
    { do: 'throw3', gap: [1.4, 3.4], side: [150, 180], weight: 2, cool: 1.2, phase: 0 },
    { do: 'throw5', gap: [3.2, 5.4], side: [150, 180], weight: 2, cool: 1.2, phase: 0 },
    { do: 'throw7', gap: [5.2, 7.6], side: [150, 180], weight: 2, cool: 1.2, phase: 0 },
    { do: 'swing', gap: [0, 1.3], side: [0, 180], weight: 3, cool: 2.4, phase: 0 },
    { do: 'swing2', gap: [0, 1.8], side: [0, 180], weight: 3, cool: 1.8, phase: 1 },
  ],
  links: [],
};

/** 一家子. Those for whom nobody came became one house. It counts: six sit there, and one place is empty. Break its legs; then they stand round the table, hand in hand. */
const household: Sort = {
  id: 'household', hp: 1250, radius: 2.3, poise: 170, calm: 8, tall: 5.2, firm: 3, mass: 0, big: true, wary: true, taken: 0.8, weight: 80, sight: 18, view: 180, hears: 18, turn: 70, boss: true,
  open: 3.2, legs: 3, sheds: [0.42, 0.28, 0.14], mends: 'relink', edge: { ahead: 60, side: 60, near: 4 },
  gathers: { do: 'catch', heal: 0.05, speed: 3.6 },
  phases: [
    phase(1, 1.9, [0.6, 1.8], [0.9, 1.7], { pace: [1, 1.12] }),
    phase(0.55, 2.7, [0.7, 2.2], [0.7, 1.4], { pace: [1, 1.25], enter: 'collapse', radius: 1.85, less: 0.2 }),
  ],
  moves: table([
    // ── The house ──
    // It leans to one side until it nearly falls, and that is how it runs.
    move('lurch', 1.25, 1.6, 3.1, 3.7, 42, 40, { step: 5, from: 1.05, to: 1.6, turn: 75, lock: 0.95, soft: 1.65, taken: 1.25 }),
    move('kick', 0.9, 1.05, 1.8, 3.6, 180, 28, { shape: 'burst', turn: 0, lock: 0 }),
    // The other side stamps too, a moment later than one expects.
    move('kick2', 0.8, 0.95, 2.2, 3.6, 180, 28, { shape: 'burst', turn: 0, lock: 0, soft: 1.0, taken: 1.2 }),
    // The door opens, the arms of all of them come out.
    move('grab', 1.3, 1.46, 2.8, 4.6, 26, 34, { grab: true, hold: 1.2, turn: 80, lock: 1.02, soft: 1.5, taken: 1.25 }),
    move('sit', 1.5, 1.64, 3.7, 4.2, 180, 46, { shape: 'burst', turn: 0, lock: 0, guard: 60, soft: 1.7, taken: 1.35 }),
    move('catch', 0.4, 0.4, 2.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.3 }),
    move('collapse', 3.2, 3.2, 3.8, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 0.2 }),
    // ── The family ──
    move('ring', 0.95, 1.6, 2.2, 4.3, 180, 30, { shape: 'sweep', path: [185, -185], turn: 0, lock: 0, soft: 1.65, taken: 1.15 }),
    move('ringback', 0.8, 1.35, 2.3, 4.3, 180, 30, { shape: 'sweep', path: [-185, 185], turn: 0, lock: 0, soft: 1.4, taken: 1.2 }),
    // They run up to him and all lean in.
    move('close', 1.15, 1.3, 2.7, 3.3, 180, 38, { shape: 'burst', step: 4, from: 0.6, to: 1.1, turn: 160, lock: 0.75, soft: 1.35, taken: 1.3 }),
    move('fling', 0.8, 1.02, 1.9, 5.6, 80, 26, { shape: 'sweep', path: [80, -80], parry: true, turn: 140, lock: 0.52, soft: 1.05, taken: 1.15 }),
    // Six feet stamp on the boards one after another, 0.35 s apart. Where the seventh is missing it is still for 0.9 s; then they reach for him.
    move('count2', 3.0, 3.16, 4.6, 4.7, 180, 34, { shape: 'burst', grab: true, hold: 1.2, turn: 0, lock: 0, soft: 3.2, taken: 1.4 }),
    // A hand is gone; they look for the next one.
    move('relink', 1.0, 1.0, 2.0, 0, 0, 0, { turn: 0, lock: 0, soft: 0, taken: 1.2 }),
  ]),
  choices: [
    { do: 'lurch', gap: [1.4, 7], weight: 3, cool: 4, phase: 0, thirst: 3 },
    { do: 'kick', gap: [0, 1.2], side: [0, 180], weight: 2.6, cool: 3, phase: 0 },
    { do: 'grab', gap: [0, 2.2], weight: 2.4, cool: 4.5, phase: 0 },
    { do: 'sit', gap: [0, 1.8], side: [0, 180], weight: 1.6, cool: 7, phase: 0 },
    { do: 'ring', gap: [0, 2.4], side: [0, 180], weight: 3, cool: 3, phase: 1 },
    { do: 'close', gap: [0.8, 6], side: [0, 180], weight: 2.4, cool: 4, phase: 1, thirst: 3 },
    { do: 'fling', gap: [0.4, 3.6], weight: 2.6, cool: 2.6, phase: 1 },
    { do: 'count2', gap: [0, 3.5], side: [0, 180], weight: 1.4, cool: 12, phase: 1 },
  ],
  links: [
    { after: 'kick', at: 1.1, when: 'any', do: 'kick2', chance: 0.55 },
    { after: 'ring', at: 1.65, when: 'any', do: 'ringback', chance: 0.55 },
  ],
};

const foes: Record<string, Sort> = { tethered, leadback, hookarm: hooker, swallower, shutin, catcher, rummager, household };
export default foes;

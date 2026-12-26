// Sample for carved faces (ModelLook.relief, parallax occlusion mapping) and for torches (light that lies on the
// surfaces near it), in three scenes. T goes from one to the next.
//
// The yard: one ink-painted stone floor, the left half plain, the right half carved, both with the same colour
// picture, so the two can be compared side by side. Steps (E) changes the longest walk per pixel 0 / 8 / 16 / 32.
//
// The lane: a stone lane 3 m wide between two walls 5 and 5.6 m high, with a doorway on the left, a turn to the
// right at the end, the same floor. The left wall is the quiet rock face, in the shade; the right one is cut blocks
// with joints, in the light. Here the walls are carved too. E switches all of it off and on, F goes through floor
// and walls / floor only / walls only. The outlines of walls stay straight: only the picture inside a face moves.
//
// The corner: a dark stone corner twice, side by side on a split screen, with a lamp on the wall and somebody
// walking close along the walls. Left the old way, three shining balls round the lamp, which the wall cuts in half;
// right two torches, one at the lamp and one carried by the walker. E lamp off and on, F the walker's light
// off / faint / middle / strong. A thin wall stands near the lamp: torches have no shadows, so look behind it.
//
// In all: the view walks by itself, drag to look around, Depth (R) is how deep the joints lie 3 / 4 / 6 cm, Walk
// (Space) stops and starts the walk (then WASD walks), Low (Q) puts the eye near the ground (yard) or near the right
// wall (lane), where a flat angle shows what breaks first. The corner says frames per second and time per frame.
// The colour pictures are copies of the stone, rock and ledge of games/subgame/soulwork; the height pictures are
// made from them by make-height.py in this folder.

import { defineGame, type Ctx } from '../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing, type Torch } from '../../engine/api/stage3d';

const STEPS = [0, 8, 16, 32];
const DEPTHS = [3, 4, 6];
const TILE = 4, REACH = 10, SHADE = 0.25;
// The floor of the yard twice: as it first was (height from lightness alone, 6 cm, darker with depth) and as it is now.
const VERSIONS = [{ label: '第一版', height: 'heightFirst', shade: 0.3 }, { label: '新版', height: 'height', shade: 0.3 }];
const INK = '#1d1b19';
// The game code knows no browser types, so the page is reached through the global object.
const page = globalThis as unknown as { console?: { log(line: string): void }; performance?: { now(): number }; __relief?: unknown };
const say = (what: string): void => page.console?.log('[check] ' + what);
const now = (): number => page.performance?.now() ?? 0;

interface View { x: number; y: number; z: number; yaw: number; pitch: number }

/** What both scenes share: the eye, the drag that turns it, the walk, the count of frames. */
interface Eye { stage: Stage3D; auto: boolean; low: boolean; t: number; view: View; turn: { yaw: number; pitch: number }; drag: { x: number; y: number } | null; fixed: View | null; frames: number; since: number; last: number; worst: number }

function eye(ctx: Ctx, stage: Stage3D, first: View, help: string, color = INK): Eye {
  ctx.ui.text({ anchor: 'bottom', dy: 14, text: help, size: 20, color, align: 'center' });
  const numbers = ctx.ui.text({ anchor: 'top-left', dx: 16, dy: -14, text: '', size: 22, color, align: 'left' });
  const e: Eye = { stage, auto: true, low: false, t: 0, view: first, turn: { yaw: 0, pitch: 0 }, drag: null, fixed: null, frames: 0, since: now(), last: now(), worst: 0 };
  ctx.time.every(0.5, () => {
    const t = now(), fps = (e.frames * 1000) / Math.max(1, t - e.since);
    numbers.set(`帧数 ${fps.toFixed(0)}   每帧 ${(1000 / Math.max(1, fps)).toFixed(1)} 毫秒   最慢一帧 ${e.worst.toFixed(1)} 毫秒`);
    e.frames = 0; e.since = t; e.worst = 0;
  });
  return e;
}

/** One frame of the eye. `path` is where the walk is after t seconds, `near` what Low makes of a view. */
function see(ctx: Ctx, e: Eye, dt: number, path: (t: number) => View, near: (v: View) => View): View {
  const t = now();
  e.frames++; e.worst = Math.max(e.worst, t - e.last); e.last = t;
  if (ctx.input.pressed('walk')) e.auto = !e.auto;
  if (ctx.input.pressed('low')) e.low = !e.low;
  // A drag turns the view: across the picture for left and right, up and down for the pitch.
  const p = ctx.input.pointer;
  if (p.down) {
    if (e.drag) { e.turn.yaw -= (p.x - e.drag.x) * 0.15; e.turn.pitch = Math.max(-60, Math.min(60, e.turn.pitch - (p.y - e.drag.y) * 0.15)); }
    e.drag = { x: p.x, y: p.y };
  } else e.drag = null;
  if (e.auto) { e.t += dt; e.view = path(e.t); }
  else {
    const m = ctx.input.stick('move'), a = ((e.view.yaw + e.turn.yaw) * Math.PI) / 180;
    e.view = { ...e.view, x: e.view.x + (Math.cos(a) * m.x + Math.sin(a) * m.y) * 2.5 * dt, z: e.view.z + (Math.cos(a) * m.y - Math.sin(a) * m.x) * 2.5 * dt };
  }
  const from = e.low ? near(e.view) : e.view;
  const v = e.fixed ?? { ...from, yaw: from.yaw + e.turn.yaw, pitch: Math.max(-85, Math.min(60, from.pitch + e.turn.pitch)) };
  const a = (v.yaw * Math.PI) / 180, k = (v.pitch * Math.PI) / 180;
  e.stage.view.look({ x: v.x, y: v.y, z: v.z }, { x: v.x + Math.sin(a) * Math.cos(k), y: v.y + Math.sin(k), z: v.z + Math.cos(a) * Math.cos(k) });
  return v;
}

// ───────── The yard ─────────

/** One half of the yard: floor, three steps at the far end, a pillar and a low block standing on the floor. `side` is -1 (left) or 1. */
function half(side: number): Part[] {
  const x = side * 5, stone = '#ffffff';
  return [
    { kind: 'box', size: [10, 0.2, 20], at: [x, -0.1, 0], color: stone },
    { kind: 'box', size: [4, 0.3, 1], at: [x, 0.15, 6], color: stone },
    { kind: 'box', size: [4, 0.6, 1], at: [x, 0.3, 7], color: stone },
    { kind: 'box', size: [4, 0.9, 1], at: [x, 0.45, 8], color: stone },
    { kind: 'box', size: [1, 2.6, 1], at: [x, 1.3, -3], color: stone },
    { kind: 'box', size: [2.4, 0.5, 0.8], at: [side * 2.2, 0.25, 1.5], color: stone },
  ];
}

/** Where the slow circle is after `t` seconds: 3.5 units wide, 0.5 units a second, looking ahead and a little down. */
function circle(t: number): View {
  const a = (t * 0.5) / 3.5;
  return { x: Math.sin(a) * 3.5, y: 1.6, z: -Math.cos(a) * 3.5 - 1, yaw: (a * 180) / Math.PI + 90, pitch: -16 };
}
/** Fixed views for looking at one thing at a time. */
const POSES: View[] = [
  { x: 0, y: 1.6, z: -8, yaw: 0, pitch: -14 },   // 0: the whole yard, the seam down the middle
  { x: 0, y: 0.3, z: -8, yaw: 0, pitch: -2 },    // 1: the eye near the ground, a very flat angle
  { x: 0, y: 1.4, z: 2.5, yaw: 0, pitch: -14 },  // 2: the steps
  { x: 0, y: 1.2, z: -6.5, yaw: 0, pitch: -22 }, // 3: the pillars where they stand on the floor
  { x: 0, y: 1.5, z: 0, yaw: 0, pitch: -80 },    // 4: straight down at the seam
  { x: 0, y: 0.9, z: -1, yaw: 0, pitch: -18 },   // 5: the low blocks, edges against the floor
  { x: 0, y: 1.6, z: -3, yaw: 0, pitch: -45 },   // 6: down at 45 degrees
];

let yard: { eye: Eye; step: number; depth: number; version: number; tell: () => void } | null = null;

// ───────── The lane ─────────

const WHITE = '#ffffff';
/** The floor of the lane and of its turn. */
const GROUND: Part[] = [{ kind: 'box', size: [12, 0.2, 24], at: [2, -0.1, -1], color: WHITE }];
/** The quiet rock: the left wall with its doorway and what closes the view behind it, and the wall across the end. */
const QUIET: Part[] = [
  { kind: 'box', size: [1, 5, 14], at: [-2, 2.5, -5], color: WHITE },
  { kind: 'box', size: [1, 5, 5.7], at: [-2, 2.5, 6.15], color: WHITE },
  { kind: 'box', size: [1, 2.7, 1.3], at: [-2, 3.65, 2.65], color: WHITE },
  { kind: 'box', size: [1, 5, 4], at: [-4.5, 2.5, 2.65], color: WHITE },
  { kind: 'box', size: [10.5, 5, 1], at: [2.75, 2.5, 9.5], color: WHITE },
];
/** The cut blocks: the right wall, thick, so that its end is the inner side of the turn. */
const BLOCKS: Part[] = [{ kind: 'box', size: [5, 5.6, 17.5], at: [4, 2.8, -3.25], color: WHITE }];

/** The walk in the lane: up and down between the walls, the head swaying from one wall to the other. */
function stroll(t: number): View {
  const lap = 26 / 0.7, u = (t % lap) / lap, there = u < 0.5, z = -10 + 13 * (there ? u * 2 : 2 - u * 2);
  return { x: 0.2 * Math.sin(t * 0.4), y: 1.6, z, yaw: (there ? 0 : 180) + 28 * Math.sin(t * 0.45), pitch: -5 };
}
const LANE: View[] = [
  { x: 0, y: 1.6, z: -10, yaw: 0, pitch: -3 },       // 0: the whole lane
  { x: 1.15, y: 1.5, z: -10, yaw: 5, pitch: 0 },     // 1: along the lit wall of blocks, very flat
  { x: -1.15, y: 1.5, z: -10, yaw: -5, pitch: 0 },   // 2: along the quiet wall in the shade, very flat
  { x: -0.9, y: 1.6, z: 1.6, yaw: 30, pitch: 2 },    // 3: the corner of the turn, two faces meeting, and the end wall
  { x: 1.0, y: 1.5, z: 0.4, yaw: -48, pitch: 2 },    // 4: the doorway and its edges
  { x: 0.5, y: 1.3, z: -5, yaw: 30, pitch: -42 },    // 5: the foot of the wall against the floor
];
const PARTS = ['地面和墙', '只地面', '只墙'];

let lane: { eye: Eye; on: boolean; part: number; depth: number; tell: () => void } | null = null;

// ───────── The corner ─────────

/** How far the two copies of the corner stand apart: far enough that the torches of the right one do not reach the left one. */
const APART = 24;
const WARM = '#f0a040';
/** The lamp hangs a hand's breadth off the back wall. */
const LAMP = { x: 0.5, y: 1.8, z: 2.85 };
/** One corner round `ox`: floor, back wall, side wall, and a thin wall standing out from the back wall. */
function room(ox: number): { floor: Part[]; walls: Part[] } {
  return {
    floor: [{ kind: 'box', size: [9, 0.2, 9], at: [ox, -0.1, -1], color: WHITE }],
    walls: [
      { kind: 'box', size: [9, 4, 1], at: [ox, 2, 3.5], color: WHITE },
      { kind: 'box', size: [1, 4, 9], at: [ox + 3.5, 2, -1], color: WHITE },
      { kind: 'box', size: [0.2, 3, 2.4], at: [ox - 1.4, 1.5, 1.8], color: WHITE },
    ],
  };
}
/** The walker's round, close along both walls and back through the room: where and which way after `t` seconds. */
const ROUND: [number, number][] = [[-0.6, 2.55], [2.55, 2.55], [2.55, -2], [-0.6, -2]];
function walker(t: number): { x: number; z: number; ry: number } {
  const sides = ROUND.map((a, i) => { const b = ROUND[(i + 1) % ROUND.length]; return Math.hypot(b[0] - a[0], b[1] - a[1]); });
  let d = (t * 1.1) % sides.reduce((x, y) => x + y, 0), i = 0;
  while (d > sides[i]) { d -= sides[i]; i++; }
  const a = ROUND[i], b = ROUND[(i + 1) % ROUND.length], u = d / sides[i];
  return { x: a[0] + (b[0] - a[0]) * u, z: a[1] + (b[1] - a[1]) * u, ry: (Math.atan2(b[0] - a[0], b[1] - a[1]) * 180) / Math.PI };
}
/** The view of the corner sways a little. */
const watch = (t: number): View => ({ x: -2.6 + 0.5 * Math.sin(t * 0.3), y: 2.1, z: -4.2, yaw: 28 + 6 * Math.sin(t * 0.3), pitch: -9 });
const CORNER: View[] = [
  { x: -2.6, y: 2.1, z: -4.2, yaw: 28, pitch: -9 },   // 0: the whole corner
  { x: -1.0, y: 1.6, z: 2.5, yaw: 88, pitch: 2 },     // 1: along the back wall, past the lamp, very flat
  { x: 0.5, y: 1.7, z: -0.2, yaw: 0, pitch: 0 },      // 2: the lamp from the front
  { x: -3.6, y: 2.6, z: 0.2, yaw: 70, pitch: -22 },   // 3: behind the thin wall, where no light should be
  { x: 0.2, y: 1.5, z: -3.2, yaw: 40, pitch: -6 },    // 4: the corner itself, for the walker rounding it
];
const FILL = [0, 1.5, 3, 6], LAMP_POWER = 12, FILLS = ['关', '弱', '中', '强'];

let corner: { eye: Eye; lamp: boolean; fill: number; hold: number | null; tell: () => void; step: (t: number) => void } | null = null;

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { effects: ['relief', 'lit'], models: { figure: 'figure.glb' }, images: { stone: 'stone.jpg', height: 'stone-h.png', heightFirst: 'stone-h1.png', rock: 'rock.jpg', rockHeight: 'rock-h.png', ledge: 'ledge.jpg', ledgeHeight: 'ledge-h.png' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    steps: { kind: 'button', label: 'E', keys: ['KeyE'] },
    part: { kind: 'button', label: 'F', keys: ['KeyF'] },
    walk: { kind: 'button', label: 'Walk', keys: ['Space'] },
    low: { kind: 'button', label: 'Low', keys: ['KeyQ'] },
    depth: { kind: 'button', label: 'Depth', keys: ['KeyR'] },
    scene: { kind: 'button', label: 'Scene', keys: ['KeyT'] },
    version: { kind: 'button', label: 'Version', keys: ['KeyV'] },
  },
  start: 'yard',
  scenes: {
    yard: {
      enter(ctx) {
        const paper = '#d9d5c9';
        const stage = stage3d(ctx, { sky: { top: paper, horizon: paper, bottom: paper }, fog: { color: paper, near: 14, far: 46 }, light: { dir: [0.45, -1, 0.35], sun: 0.55, ambient: 0.62 } });
        stage.model('plain', half(-1), { image: 'stone', tile: TILE });
        stage.add('plain');
        // Built when first shown: two versions, four numbers of steps and three depths are 24 models.
        const name = (version: number, steps: number, cm: number): string => {
          const n = `carved${version}-${steps}-${cm}`, k = VERSIONS[version];
          stage.model(n, half(1), { image: 'stone', tile: TILE, relief: { height: k.height, depth: cm / 100, reach: REACH, steps, shade: k.shade } });
          return n;
        };
        const right = stage.add(name(1, 16, 6));
        const label = ctx.ui.text({ anchor: 'top', dy: -14, text: '', size: 22, color: INK, align: 'center' });
        const e = eye(ctx, stage, circle(0), 'E 步数   R 深度   V 第一版/新版   T 去石巷   空格 停/走（停下后 WASD 走动）   Q 贴地看   拖动转视角');
        const v = yard = { eye: e, step: 2, depth: 2, version: 1, tell: () => {} };
        const tell = v.tell = (): void => { right.model(name(v.version, STEPS[v.step], DEPTHS[v.depth])); label.set(`左：普通   |   右：凹凸（${VERSIONS[v.version].label}），${STEPS[v.step]} 步，深 ${DEPTHS[v.depth]} 厘米`); say(`version ${v.version} steps ${STEPS[v.step]} depth ${DEPTHS[v.depth]}`); };
        // For looking at it from a test: a fixed view, a moment of the circle, a number of steps.
        page.__relief = {
          pose: (i: number) => { e.fixed = POSES[i] ?? null; },
          at: (t: number) => { e.fixed = circle(t); },
          // Straight along the seam at walking pace, plain on the left of the picture and carved on the right.
          glide: (t: number) => { e.fixed = { x: 0, y: 1.6, z: -8 + 0.5 * t, yaw: 0, pitch: -14 }; },
          steps: (n: number) => { const i = STEPS.indexOf(n); if (i >= 0) { v.step = i; tell(); } },
          depth: (cm: number) => { const i = DEPTHS.indexOf(cm); if (i >= 0) { v.depth = i; tell(); } },
          version: (i: number) => { if (VERSIONS[i]) { v.version = i; tell(); } },
          scene: (to: string) => ctx.goto(to),
        };
        tell();
        say('ready');
      },
      update(ctx, dt) {
        const v = yard!;
        if (ctx.input.pressed('scene')) { ctx.goto('lane'); return; }
        if (ctx.input.pressed('steps')) { v.step = (v.step + 1) % STEPS.length; v.tell(); }
        if (ctx.input.pressed('depth')) { v.depth = (v.depth + 1) % DEPTHS.length; v.tell(); }
        if (ctx.input.pressed('version')) { v.version = (v.version + 1) % VERSIONS.length; v.tell(); }
        see(ctx, v.eye, dt, circle, (w) => ({ ...w, y: 0.3, pitch: -3 }));
      },
    },
    lane: {
      enter(ctx) {
        // The paper sky of the game and its light: the blocks on the right stand in it, the rock on the left in the shade.
        const paper = '#fffcf4';
        const stage = stage3d(ctx, { sky: { top: paper, horizon: paper, bottom: paper }, fog: { color: paper, near: 26, far: 330 }, tint: '#cfccc6', light: { dir: [0.8, -0.55, 0.3], sun: 0.8, ambient: 0.46 } });
        // The drawn joints of the walls are thin: their sides are darkened more, so that the ink line stays a line.
        const SETS: [string, Part[], string, string, number][] = [['ground', GROUND, 'stone', 'height', SHADE], ['quiet', QUIET, 'rock', 'rockHeight', 0.3], ['blocks', BLOCKS, 'ledge', 'ledgeHeight', 0.6]];
        const things: Thing[] = [];
        for (const [name, parts, image, height, shade] of SETS) {
          stage.model(name, parts, { image, tile: TILE });
          for (const cm of DEPTHS) stage.model(`${name}-${cm}`, parts, { image, tile: TILE, relief: { height, depth: cm / 100, reach: REACH, steps: 16, shade } });
          things.push(stage.add(name));
        }
        const label = ctx.ui.text({ anchor: 'top', dy: -14, text: '', size: 22, color: INK, align: 'center' });
        const e = eye(ctx, stage, stroll(0), 'E 开/关   F 地面/墙   R 深度   T 去灯光   空格 停/走（停下后 WASD 走动）   Q 贴墙看   拖动转视角');
        const v: NonNullable<typeof lane> = lane = { eye: e, on: true, part: 0, depth: 1, tell: () => {} };
        const tell = v.tell = (): void => {
          SETS.forEach(([name], i) => { const carved = v.on && (v.part === 0 || (v.part === 1) === (i === 0)); things[i].model(carved ? `${name}-${DEPTHS[v.depth]}` : name); });
          label.set(v.on ? `凹凸：开（${PARTS[v.part]}），深 ${DEPTHS[v.depth]} 厘米` : '凹凸：关');
          say(`lane ${v.on ? 'on' : 'off'} part ${v.part} depth ${DEPTHS[v.depth]}`);
        };
        page.__relief = {
          pose: (i: number) => { e.fixed = LANE[i] ?? null; },
          // Down the lane at walking pace while the head turns from the wall of blocks towards the rock.
          glide: (t: number) => { e.fixed = { x: 0.4, y: 1.6, z: -9 + 0.5 * t, yaw: 24 - 12 * t, pitch: -4 }; },
          on: (yes: boolean) => { v.on = yes; tell(); },
          part: (i: number) => { v.part = i; tell(); },
          depth: (cm: number) => { const i = DEPTHS.indexOf(cm); if (i >= 0) { v.depth = i; tell(); } },
          scene: (to: string) => ctx.goto(to),
        };
        tell();
        say('lane ready');
      },
      update(ctx, dt) {
        const v = lane!;
        if (ctx.input.pressed('scene')) { ctx.goto('corner'); return; }
        if (ctx.input.pressed('steps')) { v.on = !v.on; v.tell(); }
        if (ctx.input.pressed('part')) { v.part = (v.part + 1) % PARTS.length; v.on = true; v.tell(); }
        if (ctx.input.pressed('depth')) { v.depth = (v.depth + 1) % DEPTHS.length; v.tell(); }
        see(ctx, v.eye, dt, stroll, (w) => ({ ...w, x: 1.2, pitch: 0 }));
      },
    },
    corner: {
      enter(ctx) {
        // Dusk: little light of the sky, so that the lamp counts.
        const dark = '#2b2926';
        const stage = stage3d(ctx, { sky: { top: dark, horizon: dark, bottom: dark }, fog: { color: dark, near: 10, far: 40 }, tint: '#8d8a86', light: { dir: [0.8, -0.55, 0.3], sun: 0.3, ambient: 0.34 }, torches: true });
        stage.split('columns');
        stage.model('wick', [{ kind: 'sphere', radius: 0.045, at: [0, 0, 0], color: '#ffe2b0' }], 'shine');
        [0.34, 0.6, 0.95].forEach((radius, i) => stage.model('ball' + i, [{ kind: 'sphere', radius, at: [0, 0, 0], color: WARM + ['40', '22', '14'][i] }], 'glow'));
        const balls: Thing[] = [], wicks: Thing[] = [], people: Thing[] = [];
        for (const ox of [-APART / 2, APART / 2]) {
          const r = room(ox), side = ox < 0 ? 'old' : 'new';
          stage.model('floor-' + side, r.floor, { image: 'stone', tile: TILE, relief: { height: 'height', depth: 0.04, reach: REACH, steps: 16, shade: SHADE } });
          stage.model('walls-' + side, r.walls, { image: 'rock', tile: TILE });
          stage.add('floor-' + side); stage.add('walls-' + side);
          wicks.push(stage.add('wick', { x: ox + LAMP.x, y: LAMP.y, z: LAMP.z }));
          const p = stage.add('figure', { x: ox, z: 0 });
          p.play('walk');
          people.push(p);
        }
        for (let i = 0; i < 3; i++) balls.push(stage.add('ball' + i, { x: -APART / 2 + LAMP.x, y: LAMP.y, z: LAMP.z }));
        const lampLight: Torch = stage.torch({ at: { x: APART / 2 + LAMP.x, y: LAMP.y, z: LAMP.z }, radius: 4.5, color: WARM, power: LAMP_POWER });
        const carried: Torch = stage.torch({ at: { x: APART / 2, y: 1.1, z: 0 }, radius: 3, color: '#fff1d8', power: 0 });
        const label = ctx.ui.text({ anchor: 'top', dy: -44, text: '', size: 22, color: '#e9e4d8', align: 'center' });
        const e = eye(ctx, stage, watch(0), 'E 灯 开/关   F 主角补光   T 回石板地   空格 停/走（停下后 WASD 走动）   Q 贴墙看   拖动转视角', '#e9e4d8');
        const v: NonNullable<typeof corner> = corner = { eye: e, lamp: true, fill: 2, hold: null, tell: () => {}, step: () => {} };
        v.tell = (): void => {
          for (const b of balls) b.visible = v.lamp;
          for (const w of wicks) w.visible = v.lamp;
          lampLight.set({ power: v.lamp ? LAMP_POWER : 0 });
          carried.set({ power: FILL[v.fill] });
          label.set(`左：旧（发光球，主角无补光）   |   右：新（光照在表面上）   灯 ${v.lamp ? '开' : '关'}   主角补光 ${FILLS[v.fill]}`);
          say(`corner lamp ${v.lamp ? 'on' : 'off'} fill ${v.fill}`);
        };
        v.step = (t: number): void => {
          const w = walker(t);
          people.forEach((p, i) => { p.x = (i ? APART / 2 : -APART / 2) + w.x; p.z = w.z; p.ry = w.ry; });
          carried.move({ x: APART / 2 + w.x, y: 1.1, z: w.z });
        };
        page.__relief = {
          pose: (i: number) => { e.fixed = CORNER[i] ?? null; },
          // The walker stands where the round is after t seconds; null lets it walk again.
          person: (t: number | null) => { v.hold = t; },
          lamp: (on: boolean) => { v.lamp = on; v.tell(); },
          fill: (i: number) => { v.fill = i; v.tell(); },
          scene: (to: string) => ctx.goto(to),
        };
        v.tell();
        say('corner ready');
      },
      update(ctx, dt) {
        const v = corner!;
        if (ctx.input.pressed('scene')) { ctx.goto('yard'); return; }
        if (ctx.input.pressed('steps')) { v.lamp = !v.lamp; v.tell(); }
        if (ctx.input.pressed('part')) { v.fill = (v.fill + 1) % FILL.length; v.tell(); }
        const w = see(ctx, v.eye, dt, watch, (x) => ({ ...x, x: -1.0, y: 1.6, z: 2.5, yaw: 88, pitch: 2 }));
        v.step(v.hold ?? ctx.time.now);
        // Both halves look at their own corner from the same place.
        const a = (w.yaw * Math.PI) / 180, k = (w.pitch * Math.PI) / 180;
        v.eye.stage.views.forEach((view, i) => { const x = w.x + (i ? APART / 2 : -APART / 2); view.look({ x, y: w.y, z: w.z }, { x: x + Math.sin(a) * Math.cos(k), y: w.y + Math.sin(k), z: w.z + Math.cos(a) * Math.cos(k) }); });
      },
    },
  },
});

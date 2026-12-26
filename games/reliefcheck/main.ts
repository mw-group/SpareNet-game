// Sample for carved ground (ModelLook.relief, parallax occlusion mapping): one ink-painted stone floor, the left
// half plain, the right half carved, both with the same colour picture, so the two can be compared side by side.
// The view walks a slow circle by itself. Drag to look around. Buttons: Steps (E) changes the longest walk per
// pixel 0 / 8 / 16 / 32, Depth (R) how deep the joints lie 3 / 4 / 6 cm, Walk (Space) stops and starts the circle
// (then WASD walks), Low (Q) puts the eye near the ground, where a flat angle shows what breaks first. The corner
// says frames per second and time per frame.
// The colour picture is a copy of the stone of games/subgame/soulwork; the height picture is made from it by
// make-height.py in this folder.

import { defineGame } from '../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing } from '../../engine/api/stage3d';

const STEPS = [0, 8, 16, 32];
const DEPTHS = [3, 4, 6];
const TILE = 4, REACH = 10, SHADE = 0.25;
// The game code knows no browser types, so the page is reached through the global object.
const page = globalThis as unknown as { console?: { log(line: string): void }; performance?: { now(): number }; __relief?: unknown };
const say = (what: string): void => page.console?.log('[check] ' + what);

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

interface View { x: number; y: number; z: number; yaw: number; pitch: number }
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

let s: { stage: Stage3D; right: Thing; step: number; depth: number; auto: boolean; low: boolean; t: number; view: View; turn: { yaw: number; pitch: number }; drag: { x: number; y: number } | null; fixed: View | null; frames: number; since: number; last: number; worst: number; tell: () => void } | null = null;

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { effects: ['relief'], images: { stone: 'stone.jpg', height: 'stone-h.png' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    steps: { kind: 'button', label: 'Steps', keys: ['KeyE'] },
    walk: { kind: 'button', label: 'Walk', keys: ['Space'] },
    low: { kind: 'button', label: 'Low', keys: ['KeyQ'] },
    depth: { kind: 'button', label: 'Depth', keys: ['KeyR'] },
  },
  start: 'yard',
  scenes: {
    yard: {
      enter(ctx) {
        const paper = '#d9d5c9';
        const stage = stage3d(ctx, { sky: { top: paper, horizon: paper, bottom: paper }, fog: { color: paper, near: 14, far: 46 }, light: { dir: [0.45, -1, 0.35], sun: 0.55, ambient: 0.62 } });
        stage.model('plain', half(-1), { image: 'stone', tile: TILE });
        stage.add('plain');
        const name = (steps: number, cm: number): string => `carved${steps}-${cm}`;
        for (const cm of DEPTHS) for (const n of STEPS) stage.model(name(n, cm), half(1), { image: 'stone', tile: TILE, relief: { height: 'height', depth: cm / 100, reach: REACH, steps: n, shade: SHADE } });
        const right = stage.add(name(16, 4));
        const label = ctx.ui.text({ anchor: 'top', dy: -14, text: '', size: 22, color: '#1d1b19', align: 'center' });
        ctx.ui.text({ anchor: 'bottom', dy: 14, text: 'E 步数   R 深度   空格 停/走（停下后 WASD 走动）   Q 贴地看   拖动转视角', size: 20, color: '#1d1b19', align: 'center' });
        const numbers = ctx.ui.text({ anchor: 'top-left', dx: 16, dy: -14, text: '', size: 22, color: '#1d1b19', align: 'left' });
        const now = (): number => page.performance?.now() ?? 0;
        s = { stage, right, step: 2, depth: 1, auto: true, low: false, t: 0, view: circle(0), turn: { yaw: 0, pitch: 0 }, drag: null, fixed: null, frames: 0, since: now(), last: now(), worst: 0, tell: () => {} };
        const v = s;
        const tell = (): void => { right.model(name(STEPS[v.step], DEPTHS[v.depth])); label.set(`左：普通   |   右：凹凸，${STEPS[v.step]} 步，深 ${DEPTHS[v.depth]} 厘米`); say(`steps ${STEPS[v.step]} depth ${DEPTHS[v.depth]}`); };
        v.tell = tell;
        // For looking at it from a test: a fixed view, a moment of the circle, a number of steps.
        page.__relief = {
          pose: (i: number) => { v.fixed = POSES[i] ?? null; },
          at: (t: number) => { v.fixed = circle(t); },
          // Straight along the seam at walking pace, plain on the left of the picture and carved on the right.
          glide: (t: number) => { v.fixed = { x: 0, y: 1.6, z: -8 + 0.5 * t, yaw: 0, pitch: -14 }; },
          steps: (n: number) => { const i = STEPS.indexOf(n); if (i >= 0) { v.step = i; tell(); } },
          depth: (cm: number) => { const i = DEPTHS.indexOf(cm); if (i >= 0) { v.depth = i; tell(); } },
        };
        ctx.time.every(0.5, () => {
          const t = now(), fps = (v.frames * 1000) / Math.max(1, t - v.since);
          numbers.set(`帧数 ${fps.toFixed(0)}   每帧 ${(1000 / Math.max(1, fps)).toFixed(1)} 毫秒   最慢一帧 ${v.worst.toFixed(1)} 毫秒`);
          v.frames = 0; v.since = t; v.worst = 0;
        });
        tell();
        say('ready');
      },
      update(ctx, dt) {
        const v = s!, t = page.performance?.now() ?? 0;
        v.frames++; v.worst = Math.max(v.worst, t - v.last); v.last = t;
        if (ctx.input.pressed('steps')) { v.step = (v.step + 1) % STEPS.length; v.tell(); }
        if (ctx.input.pressed('depth')) { v.depth = (v.depth + 1) % DEPTHS.length; v.tell(); }
        if (ctx.input.pressed('walk')) v.auto = !v.auto;
        if (ctx.input.pressed('low')) v.low = !v.low;
        // A drag turns the view: across the picture for left and right, up and down for the pitch.
        const p = ctx.input.pointer;
        if (p.down) {
          if (v.drag) { v.turn.yaw -= (p.x - v.drag.x) * 0.15; v.turn.pitch = Math.max(-60, Math.min(60, v.turn.pitch - (p.y - v.drag.y) * 0.15)); }
          v.drag = { x: p.x, y: p.y };
        } else v.drag = null;
        if (v.auto) { v.t += dt; v.view = circle(v.t); }
        else {
          const m = ctx.input.stick('move'), a = ((v.view.yaw + v.turn.yaw) * Math.PI) / 180;
          v.view = { ...v.view, x: v.view.x + (Math.cos(a) * m.x + Math.sin(a) * m.y) * 2.5 * dt, z: v.view.z + (Math.cos(a) * m.y - Math.sin(a) * m.x) * 2.5 * dt };
        }
        const e = v.fixed ?? { ...v.view, y: v.low ? 0.3 : v.view.y, yaw: v.view.yaw + v.turn.yaw, pitch: Math.max(-85, Math.min(60, (v.low ? -3 : v.view.pitch) + v.turn.pitch)) };
        const a = (e.yaw * Math.PI) / 180, k = (e.pitch * Math.PI) / 180;
        v.stage.view.look({ x: e.x, y: e.y, z: e.z }, { x: e.x + Math.sin(a) * Math.cos(k), y: e.y + Math.sin(k), z: e.z + Math.cos(a) * Math.cos(k) });
      },
    },
  },
});

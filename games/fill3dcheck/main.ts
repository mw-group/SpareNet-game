// Sample for light reckoned per dot on carved faces (ModelLook.relief.bump): how it looks and what it costs.
//
// A passage 3 m wide that opens into a walled yard, built from the pictures of games/subgame/soulwork as they are
// now: the masonry wall with its height picture, the stone floor carved the first way (6 cm, 16 steps), the paper
// sky, the haze and the ink tint of that game, and its hero walking a round.
//
// E goes through three ways of lighting, the same place and the same view each time:
//   A  as the game is now: the light worked out when the walls were built, carved faces darker where they are deep.
//   B  the same, and the sun is reckoned anew for every dot from the way the carved land looks there.
//   C  B and two lamps: one on the yard wall, one that goes with the hero.
// F  how much of the shading painted into the pictures is taken out (off / half / all): it fights with reckoned light.
// R  how strongly the land turns the light (1 / 2 / 4 times its true slope).
// B  the light in flat tones (smooth / 3 / 5).
// G  the worst case: the eye close to a wall, so that the whole picture is carved wall.
// Space stops and starts the walk (then WASD moves the eye), drag to look around.
// The page around the game (open.mjs) writes the time the graphics card takes, frames per second and the size of
// the picture into the corner.

import { defineGame, type Ctx } from '../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing, type Torch } from '../../engine/api/stage3d';

const INK = '#1d1b19', WHITE = '#ffffff', WARM = '#f0a040';
const DOTS = [1, 0.75, 0.5], SOFTEN = [0, 0.5, 1], STRENGTH = [1, 2, 4], BANDS = [0, 3, 5];
const MODES = ['A 现在的样子', 'B 法线光照（太阳）', 'C 法线光照加两盏灯（全画面都算）', 'D 两盏灯，只在灯照得到的地方算法线', 'E 两盏灯，不算法线（对照）'];
// The game code knows no browser types, so the page is reached through the global object.
const page = globalThis as unknown as { console?: { log(line: string): void }; __bump?: unknown };
const say = (what: string): void => page.console?.log('[check] ' + what);

interface View { x: number; y: number; z: number; yaw: number; pitch: number }

/** The floor of the passage and of the yard. */
const GROUND: Part[] = [{ kind: 'box', size: [16, 0.2, 30], at: [0, -0.1, 1], color: WHITE }];
/** The walls: both sides of the passage, the yard's four sides with the opening, and a block standing in the yard. */
const WALLS: Part[] = [
  { kind: 'box', size: [1, 5, 13], at: [-2, 2.5, -6.5], color: WHITE },
  { kind: 'box', size: [1, 5, 13], at: [2, 2.5, -6.5], color: WHITE },
  { kind: 'box', size: [5, 5, 1], at: [-5, 2.5, 0.5], color: WHITE },
  { kind: 'box', size: [5, 5, 1], at: [5, 2.5, 0.5], color: WHITE },
  { kind: 'box', size: [1, 5, 14], at: [-7.5, 2.5, 8], color: WHITE },
  { kind: 'box', size: [1, 5, 14], at: [7.5, 2.5, 8], color: WHITE },
  { kind: 'box', size: [16, 5, 1], at: [0, 2.5, 14.5], color: WHITE },
  { kind: 'box', size: [2, 2.4, 2], at: [3.2, 1.2, 9], color: WHITE },
];
const LAMP = { x: -6.7, y: 2.4, z: 7 };

/** The land in pieces of about four metres, as the game builds it: a torch then reaches some pieces and not others. */
function pieces(parts: Part[]): Part[] {
  const out: Part[] = [];
  for (const p of parts) {
    if (p.kind !== 'box') { out.push(p); continue; }
    const [w, h, d] = p.size, [x, y, z] = p.at ?? [0, 0, 0], nx = Math.max(1, Math.round(w / 4)), nz = Math.max(1, Math.round(d / 4));
    for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) out.push({ ...p, size: [w / nx, h, d / nz], at: [x - w / 2 + (i + 0.5) * (w / nx), y, z - d / 2 + (k + 0.5) * (d / nz)] });
  }
  return out;
}

/** The hero's round: up the passage, round the yard and back. Where and which way after `t` seconds, at walking pace. */
const ROUND: [number, number][] = [[0, -9], [0, 3], [-4, 6], [-4, 11], [4.5, 11.5], [5.2, 5], [0, 3]];
function walker(t: number): { x: number; z: number; ry: number } {
  const sides = ROUND.map((a, i) => { const b = ROUND[(i + 1) % ROUND.length]; return Math.hypot(b[0] - a[0], b[1] - a[1]); });
  let d = (t * 1.2) % sides.reduce((x, y) => x + y, 0), i = 0;
  while (d > sides[i]) { d -= sides[i]; i++; }
  const a = ROUND[i], b = ROUND[(i + 1) % ROUND.length], u = d / sides[i];
  return { x: a[0] + (b[0] - a[0]) * u, z: a[1] + (b[1] - a[1]) * u, ry: (Math.atan2(b[0] - a[0], b[1] - a[1]) * 180) / Math.PI };
}
/** The eye goes behind the hero, a little above, as the game's own view does. */
function behind(t: number): View {
  const w = walker(t), a = (w.ry * Math.PI) / 180;
  return { x: Math.max(-6.4, Math.min(6.4, w.x - Math.sin(a) * 3.6)), y: 2.3, z: Math.max(-11, Math.min(13.4, w.z - Math.cos(a) * 3.6)), yaw: w.ry, pitch: -12 };
}
/** Fixed views, the same in every way of lighting. */
const POSES: View[] = [
  { x: 0, y: 1.7, z: -11, yaw: 0, pitch: -4 },        // 0: down the passage into the yard
  { x: 1.1, y: 1.5, z: -9, yaw: 6, pitch: 0 },        // 1: along the passage wall, very flat
  { x: 0, y: 2.2, z: 2, yaw: -40, pitch: -8 },        // 2: the yard, the lamp wall on the left
  { x: -5.2, y: 1.6, z: 5.5, yaw: -55, pitch: 2 },    // 3: close to the lamp wall
  { x: 0, y: 1.5, z: 8, yaw: 0, pitch: -55 },         // 4: down at the floor
  { x: 5.9, y: 1.6, z: 8, yaw: 90, pitch: 0 },        // 5: the worst case, the whole picture wall
];

// What stays while the scene is built anew for another way of lighting.
const state = { mode: 0, soften: 1, strength: 1, bands: 1, t: 0, auto: true, worst: false, near: false, dots: 0, turn: { yaw: 0, pitch: 0 }, free: null as View | null, fixed: null as View | null };
let now: { stage: Stage3D; hero: Thing; carried: Torch | null; drag: { x: number; y: number } | null } | null = null;

function build(ctx: Ctx): void {
  const paper = '#fffcf4', lamps = state.mode >= 2;
  const stage = stage3d(ctx, { sky: { top: paper, horizon: paper, bottom: paper }, fog: { color: paper, near: 26, far: 330 }, tint: '#cfccc6', light: { dir: [0.8, -0.55, 0.3], sun: 0.8, ambient: 0.46 }, torches: lamps && (state.near ? 'near' : true), dots: DOTS[state.dots] });
  const bump = state.mode === 0 || state.mode === 4 ? undefined : { strength: STRENGTH[state.strength], bands: BANDS[state.bands], soften: SOFTEN[state.soften], lamps: state.mode === 3 };
  // The numbers of the game: floor and walls 6 cm deep, 16 steps, flat again from 14 m on.
  pieces(GROUND).forEach((p, i) => { stage.model('ground' + i, [p], { image: 'stone', tile: 4, relief: { height: 'stoneHeight', depth: 0.06, reach: 14, steps: 16, shade: 0.3, bump } }); stage.add('ground' + i); });
  pieces(WALLS).forEach((p, i) => { stage.model('walls' + i, [p], { image: 'masonry', tile: 4, relief: { height: 'masonryHeight', depth: 0.06, reach: 14, steps: 16, shade: 0.55, bump } }); stage.add('walls' + i); });
  const hero = stage.add('hero');
  hero.play('walk');
  let carried: Torch | null = null;
  if (lamps) {
    stage.model('wick', [{ kind: 'sphere', radius: 0.05, at: [0, 0, 0], color: '#ffe2b0' }], 'shine');
    stage.add('wick', LAMP);
    stage.torch({ at: LAMP, radius: 9, color: WARM, power: 0.9 });
    carried = stage.torch({ at: { x: 0, y: 1.2, z: 0 }, radius: 3.5, color: WARM, power: 0.6 });
  }
  now = { stage, hero, carried, drag: null };
  ctx.ui.text({ anchor: 'bottom', dy: 14, text: 'E 三档   F 画死的阴影压淡   R 凹凸受光强弱   B 明暗分层   G 满屏墙   L 灯只算照得到的块   P 少画像素   空格 停/走（停下后 WASD）   拖动转视角', size: 20, color: INK, align: 'center' });
  const label = ctx.ui.text({ anchor: 'top', dy: -14, text: '', size: 22, color: INK, align: 'center' });
  label.set(`${MODES[state.mode]}` + (state.mode ? `   压淡 ${['关', '一半', '全部'][state.soften]}   受光 ${STRENGTH[state.strength]} 倍   分层 ${BANDS[state.bands] || '不分'}` : '') + (state.mode >= 2 ? `   灯只算照得到的块 ${state.near ? '开' : '关'}` : '') + (state.worst ? '   【满屏墙】' : '') + `   画的像素 ${DOTS[state.dots] * 100}%`);
  say(`mode ${state.mode} soften ${state.soften} strength ${state.strength} bands ${state.bands} worst ${state.worst}`);
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  soundRate: 32000,
  assets: { effects: ['relief', 'lit'], models: { hero: 'hero.glb' }, images: { stone: 'stone.jpg', stoneHeight: 'stone-h.png', masonry: 'masonry.jpg', masonryHeight: 'masonry-h.png' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    mode: { kind: 'button', label: 'E', keys: ['KeyE'] },
    soften: { kind: 'button', label: 'F', keys: ['KeyF'] },
    strength: { kind: 'button', label: 'R', keys: ['KeyR'] },
    bands: { kind: 'button', label: 'B', keys: ['KeyB'] },
    worst: { kind: 'button', label: 'G', keys: ['KeyG'] },
    near: { kind: 'button', label: 'L', keys: ['KeyL'] },
    dots: { kind: 'button', label: 'P', keys: ['KeyP'] },
    walk: { kind: 'button', label: 'Walk', keys: ['Space'] },
  },
  start: 'yard',
  scenes: {
    yard: {
      enter(ctx) {
        build(ctx);
        // For looking at it from a test: a way of lighting, a fixed view, a moment of the round.
        page.__bump = {
          set: (next: Partial<typeof state>) => { Object.assign(state, next); ctx.goto('yard'); },
          pose: (i: number | null) => { state.fixed = i === null ? null : (POSES[i] ?? null); },
          at: (t: number) => { state.t = t; state.auto = false; state.free = null; },
        };
        say('ready');
      },
      update(ctx, dt) {
        const v = now!;
        const next = (key: 'mode' | 'soften' | 'strength' | 'bands', n: number): void => { state[key] = (state[key] + 1) % n; ctx.goto('yard'); };
        if (ctx.input.pressed('mode')) { next('mode', MODES.length); return; }
        if (ctx.input.pressed('soften')) { next('soften', SOFTEN.length); return; }
        if (ctx.input.pressed('strength')) { next('strength', STRENGTH.length); return; }
        if (ctx.input.pressed('bands')) { next('bands', BANDS.length); return; }
        if (ctx.input.pressed('dots')) { state.dots = (state.dots + 1) % DOTS.length; ctx.goto('yard'); return; }
        if (ctx.input.pressed('near')) { state.near = !state.near; ctx.goto('yard'); return; }
        if (ctx.input.pressed('worst')) { state.worst = !state.worst; ctx.goto('yard'); return; }
        if (ctx.input.pressed('walk')) { state.auto = !state.auto; state.free = state.auto ? null : behind(state.t); }
        if (state.auto) state.t += dt;
        const w = walker(state.t);
        v.hero.x = w.x; v.hero.z = w.z; v.hero.ry = w.ry;
        v.hero.speed = state.auto ? 1 : 0;
        v.carried?.move({ x: w.x, y: 1.2, z: w.z });
        // A drag turns the view: across the picture for left and right, up and down for the pitch.
        const p = ctx.input.pointer;
        if (p.down) {
          if (v.drag) { state.turn.yaw -= (p.x - v.drag.x) * 0.15; state.turn.pitch = Math.max(-60, Math.min(60, state.turn.pitch - (p.y - v.drag.y) * 0.15)); }
          v.drag = { x: p.x, y: p.y };
        } else v.drag = null;
        if (state.free) {
          const m = ctx.input.stick('move'), a = ((state.free.yaw + state.turn.yaw) * Math.PI) / 180;
          state.free = { ...state.free, x: state.free.x + (Math.cos(a) * m.x + Math.sin(a) * m.y) * 2.5 * dt, z: state.free.z + (Math.cos(a) * m.y - Math.sin(a) * m.x) * 2.5 * dt };
        }
        const from = state.free ?? behind(state.t);
        const e = state.fixed ?? (state.worst ? POSES[5] : { ...from, yaw: from.yaw + state.turn.yaw, pitch: Math.max(-85, Math.min(60, from.pitch + state.turn.pitch)) });
        const a = (e.yaw * Math.PI) / 180, k = (e.pitch * Math.PI) / 180;
        v.stage.view.look({ x: e.x, y: e.y, z: e.z }, { x: e.x + Math.sin(a) * Math.cos(k), y: e.y + Math.sin(k), z: e.z + Math.cos(a) * Math.cos(k) });
      },
    },
  },
});

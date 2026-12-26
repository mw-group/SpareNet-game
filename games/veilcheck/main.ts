// Check game for the paints _veil and _veilnear of model files: see-through of which only the outermost layer shows.
// Three heroes stand in a row before a post, a pane of glass and a light: the left one solid, the middle one faint
// the old way (_clear: the body shows through the robe, the far arm through the chest), the right one as _veil.
// The crate on the far right is a file without bones painted as _veil.
// N  the eye goes close behind the right hero's shoulder.    V  the right hero as _veil or as _veilnear.
// T  with torches or without (the two ways the stage paints).  Space  stops and starts the heroes.
// The hero's file is not kept here (6 MB): python3 games/veilcheck/make.py games/subgame/soulwork/assets/models/hero.glb games/veilcheck/assets/hero.glb

import { defineGame, type Ctx } from '../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../engine/api/stage3d';

const PARTS = ['part-body', 'sword', 'part-head', 'part-hands', 'part-legs', 'robe-head', 'robe-body', 'robe-arms', 'robe-legs'];
const page = globalThis as unknown as { console?: { log(line: string): void }; __veil?: unknown };
const say = (what: string): void => page.console?.log('[check] ' + what);

const state = { near: false, nearPaint: false, torches: false, still: false, clip: 'light' };
let now: { stage: Stage3D; heroes: Thing[] } | null = null;

/** Shows one set of a hero's parts: '' the solid ones, '~1' the old faint ones, '~2' _veil, '~3' _veilnear. */
function dress(hero: Thing, set: string): void {
  for (const p of PARTS) for (const s of ['', '~1', '~2', '~3']) hero.show(p + s, s === set);
}

function build(ctx: Ctx): void {
  const paper = '#fffcf4';
  const stage = stage3d(ctx, { sky: { top: paper, horizon: paper, bottom: paper }, tint: '#cfccc6', torches: state.torches });
  stage.model('floor', [{ kind: 'box', size: [14, 0.2, 14], at: [0, -0.1, 0], color: '#8d8a84' }]);
  stage.model('post', [{ kind: 'box', size: [0.3, 3, 0.3], at: [0, 1.5, 0], color: '#b0302a' }]);
  stage.model('pane', [{ kind: 'box', size: [1.4, 2, 0.05], at: [0, 1, 0], color: '#3060c080' }], 'clear');
  stage.model('light', [{ kind: 'sphere', radius: 0.3, at: [0, 0, 0], color: '#ffd070' }], 'glow');
  stage.add('floor');
  const heroes = [-1.6, 0, 1.6].map((x, i) => {
    stage.add('post', { x: x - 0.3, z: 2.5 }); stage.add('pane', { x: x + 0.3, z: 2 }); stage.add('light', { x, y: 1.2, z: 3 });
    const hero = stage.add('hero', { x, ry: 150 });
    dress(hero, ['', '~1', state.nearPaint ? '~3' : '~2'][i]);
    hero.play(state.clip); hero.speed = state.still ? 0 : 1;
    return hero;
  });
  stage.add('crate', { x: 3, z: 0.4, ry: 30 }); stage.add('crate', { x: 3.3, z: 1.2, ry: 10 });
  if (state.torches) stage.torch({ at: { x: 1.6, y: 1.6, z: -1 }, radius: 5, color: '#f0a040', power: 1.5 });
  if (state.near) stage.view.look({ x: 1.85, y: 1.6, z: -0.75 }, { x: 1.5, y: 1.3, z: 2 });
  else stage.view.look({ x: 0.6, y: 1.5, z: -4.2 }, { x: 0.6, y: 1, z: 0 });
  now = { stage, heroes };
  ctx.ui.text({ anchor: 'bottom', dy: 14, text: '左：实心   中：旧的淡法（_clear）   右：' + (state.nearPaint ? '_veilnear' : '_veil') + '   最右：不带骨骼的箱子 _veil      N 贴近   V 换 _veil/_veilnear   T 火把 ' + (state.torches ? '开' : '关') + '   空格 停/动', size: 20, color: '#1d1b19', align: 'center' });
  say(`near ${state.near} nearPaint ${state.nearPaint} torches ${state.torches}`);
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { effects: ['lit'], models: { hero: 'hero.glb', crate: 'crate.glb' } },
  actions: {
    near: { kind: 'button', label: 'N', keys: ['KeyN'] },
    paint: { kind: 'button', label: 'V', keys: ['KeyV'] },
    torches: { kind: 'button', label: 'T', keys: ['KeyT'] },
    still: { kind: 'button', label: 'Stop', keys: ['Space'] },
  },
  start: 'row',
  scenes: {
    row: {
      enter(ctx) {
        build(ctx);
        page.__veil = { set: (next: Partial<typeof state>) => { Object.assign(state, next); ctx.goto('row'); } };
        say('ready');
      },
      update(ctx) {
        const flip = (key: 'near' | 'nearPaint' | 'torches' | 'still'): void => { state[key] = !state[key]; ctx.goto('row'); };
        if (ctx.input.pressed('near')) flip('near');
        else if (ctx.input.pressed('paint')) flip('nearPaint');
        else if (ctx.input.pressed('torches')) flip('torches');
        else if (ctx.input.pressed('still')) { state.still = !state.still; for (const h of now!.heroes) h.speed = state.still ? 0 : 1; }
      },
    },
  },
});

// Bluebreak: a small plane against the machines that make the weather. Eight places, a big machine at the end of each.
//
// bullets.ts  thousands of bullets in plain arrays        swarm.ts   their picture
// sim.ts      the rules, without screen or sound          stages.ts  how the machines fly and shoot
// play.ts     hands, picture and sound of a flight        panels.ts  pause, results, way in, help, what is saved
// load.ts     the bullet test (numbers: load.md)          pilot.ts   a pilot for check-stages.mjs, which proves the stages
// kit.ts      animation, words, buttons, panels           look.ts    pictures, sizes, colours, layers
// content/stages.ts  the eight places: waves, machines, the big ones. The platform hands them out one by one
// words.ts    every word in three languages               effects.ts particles, the weather
// sounds.ts   written by art-tool/sound/install.mjs       art/       list of pictures for Codex, the sheet of bullets

import { defineGame, type ActionDef, type Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { easeBack, Stage } from './kit';
import { CREAM, GOLD, H, IMAGES, L, LATER, W } from './look';
import { loadScene } from './load';
import { fly, furthest, helpPanel, saved, stagesPanel } from './panels';
import { playScene, type Flight } from './play';
import { MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), old = saved(ctx), open = furthest(ctx);
  if (MUSIC.title) ctx.audio.music('title', { volume: 0.42 });
  s.pic('bg-title', 0, 0, L.ground);
  s.fx.emitter(FX.motes, { x: 0, y: 120, rate: 3, layer: L.spark });
  const name = s.sign(0, 548, s.say('title'), s.lang === 'en' ? 108 : s.lang === 'ja' ? 118 : 138, GOLD, L.hud);
  s.text(0, 440, s.say('subtitle'), 28, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  let y = -176;
  s.button(0, y, 430, 106, s.say('start'), 'orange', L.hud, 'start', () => fly(s, 1, false));
  if (open > 1) { y -= 112; s.button(0, y, 430, 92, s.say('goon', open), 'orange', L.hud, 'goon', () => fly(s, open, false)); }
  s.button(-112, y - 108, 212, 84, s.say('two'), 'blue', L.hud, 'two', () => fly(s, 1, true));
  s.button(112, y - 108, 212, 84, s.say('stages'), 'blue', L.hud, 'stages', () => stagesPanel(s));
  s.button(-112, y - 206, 212, 84, s.say('help'), 'blue', L.hud, 'help', () => helpPanel(s));
  s.button(112, y - 206, 212, 84, s.say('ranking'), 'blue', L.hud, 'ranking', () => ctx.platform.rank.show());
  s.button(0, y - 302, 320, 80, s.say('test'), 'navy', L.hud, 'test', () => ctx.goto('load'));
  if (old.best) s.sign(0, 392, `${s.say('best')} ${old.best}`, 26, CREAM, L.hud);
}

/** The whole sky is blue. */
async function overScene(ctx: Ctx, data?: unknown): Promise<void> {
  await ctx.load(['bg-end']);
  const s = new Stage(ctx), f = data as Flight | undefined;
  if (MUSIC.blue) ctx.audio.music('blue', { volume: 0.45 });
  s.pic('bg-end', 0, 0, L.ground);
  s.fx.emitter(FX.motes, { x: 0, y: 120, rate: 5, layer: L.spark });
  s.sign(0, 560, s.say('ended'), s.lang === 'en' ? 58 : 68, GOLD, L.hud);
  s.text(0, 462, s.say('endtext'), 30, CREAM, L.hud);
  if (f?.total) { s.sign(0, 378, s.say('score'), 28, CREAM, L.hud); s.sign(0, 328, String(f.total), 54, GOLD, L.hud); }
  s.button(0, -520, 380, 100, s.say('toTitle'), 'orange', L.hud, 'title', () => ctx.goto('title'));
  s.fx.burst('win', 0, 100, { layer: L.word });
}

const key = (label: string, keys: string[], player: 1 | 2 = 1): ActionDef => ({ kind: 'button', label: label, keys: keys, player: player });
const LOOKS = Object.fromEntries(Array.from({ length: 20 }, (_, i) => ['b' + i, { frames: [i], fps: 60, loop: false }]));
export default defineGame({
  musicFade: true,
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { later: LATER, images: IMAGES, sheets: { bullets: { file: 'bullets.png', frameWidth: 64, frameHeight: 64, anims: LOOKS } }, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: {
    // A gamepad takes the buttons in this order: A opens a bottle and presses buttons, B goes back, X flies slowly; Start is the menu.
    walk: { kind: 'stick', label: 'Fly', keys: 'wasd' }, walk2: { kind: 'stick', label: 'Fly', keys: 'arrows', player: 2 },
    bomb: key('Bottle', ['Space', 'KeyX']), slow: key('Slow', ['ShiftLeft', 'KeyZ']), back: key('Back', ['Backspace']), ok: key('OK', ['Enter', 'NumpadEnter']), menu: key('Menu', ['Escape', 'KeyP']),
    bomb2: key('Bottle', ['Enter', 'Numpad0'], 2), slow2: key('Slow', ['ShiftRight'], 2),
  },
  start: 'title',
  // One finger does everything, so no pads are drawn.
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { ...playScene(), controls: 'none' }, load: { enter: loadScene, controls: 'none' }, over: { enter: overScene, controls: 'none' } },
});

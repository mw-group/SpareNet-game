// Magpie Bridge: a falling-stone puzzle on the Milky Way.
//
// Star stones sink onto the river. Stones of one colour that touch each other all the way from
// the left bank to the right bank (corners count) become a bridge of magpies and fly off.
//
// rules.ts   the river, the pieces and the 15 stages, without any drawing; check-levels.mjs plays them
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size on screen
// effects.ts particles for every event
// kit.ts     colours, animation and buttons
// pieces.ts  the sky, magpies, panels and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of stages, and the game itself

import { defineGame, type Ctx } from '../../../../engine/api/core';
import { BLUE, clamp, CREAM, easeBack, GOLD, Group, INK, L, PLUM, ROSE, Stage } from './kit';
import { IMAGES, look } from './look';
import { Bird, progress, sky, startMusic } from './pieces';
import { playScene } from './play';
import { LEVELS } from './rules';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  sky(s, 'bg-title');
  const saved = progress(ctx);

  // The two on their islands, and the bridge of birds between them.
  for (const side of [-1, 1]) s.pic('island', side * 288, 6, L.river).scaleX = side;
  const weaver = new Group(ctx, look('weaver'), -275, 118, L.stone);
  const herder = new Group(ctx, look('herder'), 275, 118, L.stone);
  weaver.scale = herder.scale = 1.35;
  s.each(() => {
    const t = ctx.time.now;
    weaver.at(-275, 118 + 3 * Math.sin(t));
    herder.at(275, 118 + 3 * Math.sin(t + 1.5));
  });
  for (let i = 0; i < 7; i++) {
    const b = new Bird(s, 0, 0, 0.9, L.stone + 1);
    s.each(() => { b.at(-198 + i * 66, 62 + 46 * Math.sin((Math.PI * (i + 0.5)) / 7) + 3 * Math.sin(ctx.time.now * 1.2 + i), ctx.time.now * 0.9); });
  }

  const size = s.lang === 'en' ? 84 : s.lang === 'ja' ? 94 : 170;
  const name = s.sign(0, 482, s.say('title'), size, CREAM, L.hud);
  s.text(0, 366, s.say('subtitle'), 30, GOLD, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });

  const next = clamp(saved.open, 1, LEVELS.length);
  s.button(0, -190, 420, 104, s.say('start') + '  ·  ' + s.say('stage', next), ROSE, L.hud, 'start', () => ctx.goto('play', { stage: next }));
  s.button(0, -318, 420, 88, s.say('endless'), BLUE, L.hud, 'endless', () => ctx.goto('play', { stage: 0 }));
  s.button(-109, -432, 202, 80, s.say('stages'), PLUM, L.hud, 'stages', () => ctx.goto('stages'));
  s.button(109, -432, 202, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.pic('star', -214, -530, L.hud, 0.66);
  s.text(24, -530, `${saved.stars.reduce((sum, v) => sum + (v || 0), 0)} / ${LEVELS.length * 3}     ${s.say('endless')} ${s.say('best', saved.best)}`, 28, CREAM, L.hud);
}

function stagesScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  sky(s);
  const saved = progress(ctx);
  s.skin('banner', 0, 590, 520, 104, L.hud - 2);
  s.sign(0, 596, s.say('stages'), 46, CREAM, L.hud);
  LEVELS.forEach((_, n) => {
    const x = -200 + (n % 3) * 200;
    const y = 400 - Math.floor(n / 3) * 180;
    const open = n < saved.open;
    const face = s.pic('medal', x, y, L.hud);
    if (!open) face.alpha = 0.4;
    const label = s.sign(x, y + 2, String(n + 1), 46, INK, L.hud + 1);
    if (!open) label.alpha = 0.5;
    if (!open) return;
    for (let i = 0; i < 3; i++) s.pic(i < (saved.stars[n] || 0) ? 'star' : 'nostar', x - 34 + i * 34, y - 80, L.hud, 0.62);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'stage-' + (n + 1)] });
    face.onTap(() => {
      ctx.audio.play('tap');
      for (const a of [face, label]) void a.tween({ scaleX: 1.06, scaleY: 1.06 }, 0.09);
      ctx.time.after(0.12, () => ctx.goto('play', { stage: n + 1 }));
    });
  });
  s.button(0, -560, 260, 84, s.say('back'), PLUM, L.hud, 'back', () => ctx.goto('title'));
}

export default defineGame({
  screen: { width: 720, height: 1360, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    sounds: {
      tap: 'tap.wav', move: 'move.wav', turn: 'turn.wav', nope: 'nope.wav', land: 'land.wav', drop: 'drop.wav',
      bridge1: 'bridge1.wav', bridge2: 'bridge2.wav', bridge3: 'bridge3.wav', bridge4: 'bridge4.wav', birds: 'birds.wav',
      cloud: 'cloud.wav', moon: 'moon.wav', faster: 'faster.wav', win: 'win.wav', lose: 'lose.wav',
      star1: 'star1.wav', star2: 'star2.wav', star3: 'star3.wav',
    },
    music: { river: 'river.wav' },
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    left: { kind: 'button', label: '◀', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '▶', keys: ['ArrowRight', 'KeyD'] },
    down: { kind: 'button', label: '▼', keys: ['ArrowDown', 'KeyS'] },
    turn: { kind: 'button', label: '⟳', keys: ['ArrowUp', 'KeyW', 'KeyX'] },
    drop: { kind: 'button', label: '⤓', keys: ['Space'] },
    moon: { kind: 'button', label: '☽', keys: ['KeyC', 'ShiftLeft'] },
  },
  start: 'title',
  // The game draws its own buttons under the river, so the engine's pads stay hidden.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    stages: { enter: stagesScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

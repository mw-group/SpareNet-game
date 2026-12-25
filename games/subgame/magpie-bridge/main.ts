// Magpie Bridge: a falling-stone puzzle on the Milky Way.
//
// Star stones sink onto the river. Stones of one colour that touch each other all the way from
// the left bank to the right bank (corners count) become a bridge of magpies and fly off.
//
// rules.ts   the river and the pieces, without any drawing
// content/   the 15 stages and the numbers of the endless river, kept by the platform and not in the game; check-levels.mjs plays them
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size on screen
// effects.ts particles for every event
// kit.ts     colours, animation and buttons
// pieces.ts  the sky, magpies, panels and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of stages, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, easeBack, GOLD, INK, L, PLUM, ROSE, Stage } from './kit';
import { IMAGES } from './look';
import { Bird, Lover, progress, sky, start, startMusic } from './pieces';
import { playScene } from './play';
import { hear, MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  sky(s, 'bg-title');
  const saved = progress(ctx);

  // The two on their islands, and the bridge of birds between them.
  // An island floats slowly and carries whoever stands on it; both can be touched, and so can every bird.
  for (const side of [-1, 1]) {
    const island = s.pic('island', side * 288, 6, L.river);
    island.scaleX = side;
    const who = new Lover(s, side < 0 ? 'weaver' : 'herder', side * 275, 118, 1.35, L.stone);
    who.leanTo = -side * 2;
    s.each((dt) => {
      const float = 4 * Math.sin(ctx.time.now * 0.8 + side);
      island.y = 6 + float;
      who.at(side * 275, 118 + float, dt, ctx.time.now + side);
    });
  }
  for (let i = 0; i < 7; i++) {
    const b = new Bird(s, 0, 0, 0.9, L.stone + 1);
    // A touched bird flies one round and comes back to its place in the bridge.
    let round = 1;
    const off = (): void => { if (round >= 1) { round = 0; hear(ctx, 'birds', { volume: 0.4 }); } };
    b.onTap(off);
    let beats = 0;
    s.each((dt) => {
      round = Math.min(1, round + dt / 2.6);
      const k = round * round * (3 - 2 * round), turn = k * Math.PI * 2, wide = Math.sin(k * Math.PI);
      beats += dt * (0.9 + 1.7 * wide);
      b.angle = 16 * Math.sin(turn);
      b.at(-198 + i * 66 + 70 * Math.sin(turn), 62 + 46 * Math.sin((Math.PI * (i + 0.5)) / 7) + 3 * Math.sin(ctx.time.now * 1.2 + i) + 62 * (1 - Math.cos(turn)), beats);
    });
  }

  const size = s.lang === 'en' ? 84 : s.lang === 'ja' ? 94 : 170;
  const name = s.sign(0, 482, s.say('title'), size, CREAM, L.hud);
  s.text(0, 274, s.say('subtitle'), 32, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });

  const next = ctx.content.reached('levels') + 1;
  s.button(0, -190, 420, 104, s.say('start') + '  ·  ' + s.say('stage', next), ROSE, L.hud, 'start', () => start(ctx, next));
  s.button(0, -318, 420, 88, s.say('endless'), BLUE, L.hud, 'endless', () => start(ctx, 0));
  s.button(-109, -432, 202, 80, s.say('stages'), PLUM, L.hud, 'stages', () => ctx.goto('stages'));
  s.button(109, -432, 202, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.pic('star', -214, -530, L.hud, 0.66);
  s.text(24, -530, `${saved.stars.reduce((sum, v) => sum + (v || 0), 0)} / ${ctx.content.count('levels') * 3}     ${s.say('endless')} ${s.say('best', ctx.content.best('endless', 0))}`, 28, CREAM, L.hud);
}

function stagesScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  sky(s);
  const saved = progress(ctx);
  s.skin('banner', 0, 590, 520, 104, L.hud - 2);
  s.sign(0, 596, s.say('stages'), 46, CREAM, L.hud);
  for (let n = 0; n < ctx.content.count('levels'); n++) {
    const x = -200 + (n % 3) * 200;
    const y = 400 - Math.floor(n / 3) * 180;
    const open = n <= ctx.content.reached('levels');
    const face = s.pic('medal', x, y, L.hud);
    if (!open) face.alpha = 0.4;
    const label = s.sign(x, y + 2, String(n + 1), 46, INK, L.hud + 1);
    if (!open) label.alpha = 0.5;
    if (!open) continue;
    for (let i = 0; i < 3; i++) s.pic(i < (saved.stars[n] || 0) ? 'star' : 'nostar', x - 34 + i * 34, y - 80, L.hud, 0.62);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'stage-' + (n + 1)] });
    const go = (): void => {
      hear(ctx, 'tap', { volume: 0.85 });
      for (const a of [face, label]) void a.tween({ scaleX: 1.06, scaleY: 1.06 }, 0.09);
      ctx.time.after(0.12, () => start(ctx, n + 1));
    };
    face.onTap(go);
    s.reach(face, go);
  }
  s.button(0, -560, 260, 84, s.say('back'), PLUM, L.hud, 'back', () => ctx.goto('title'));
  s.each(() => { if (ctx.input.pressed('pause')) ctx.goto('title'); });
}

export default defineGame({
  screen: { width: 720, height: 1360, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    sounds: SOUNDS,
    music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    // On a gamepad the first four get A, X, B and Y; the stick moves.
    turn: { kind: 'button', label: '⟳', keys: ['ArrowUp', 'KeyW', 'KeyX'] },
    drop: { kind: 'button', label: '⤓', keys: ['Space'] },
    moon: { kind: 'button', label: '☽', keys: ['KeyC', 'ShiftLeft'] },
    pause: { kind: 'button', label: 'Ⅱ', keys: ['Escape', 'KeyP'] },
    left: { kind: 'button', label: '◀', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '▶', keys: ['ArrowRight', 'KeyD'] },
    down: { kind: 'button', label: '▼', keys: ['ArrowDown', 'KeyS'] },
    slide: { kind: 'stick', label: '◀▶' },
    // Only for buttons and panels; in the river Space sets the stone down.
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] },
  },
  start: 'title',
  // The game draws its own buttons under the river, so the engine's pads stay hidden.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    stages: { enter: stagesScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

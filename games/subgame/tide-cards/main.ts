// Tide Solitaire: a card game on a beach. Black cards bring the tide, red cards send it back.
//
// rules.ts    the rules, without any drawing
// layouts.ts  the 20 layouts; deals.ts the 40 levels, chosen by make-deals.mjs
// solve.mjs   plays the game; check-deals.mjs proves every level with it
// words.ts    every word in English, Japanese and Chinese
// look.ts     every picture with its size on screen
// effects.ts  particles for every event
// cards.ts    one playing card
// keys.ts    the keyboard on buttons
// kit.ts      colours, animation and buttons
// pieces.ts   the beach, panels, help and the saved progress
// play.ts     the game scene
// main.ts     the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { Card } from './cards';
import { DEALS } from './deals';
import { CREAM, easeBack, GREEN, Group, H, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { NAV } from './keys';
import { IMAGES, look, SIZES } from './look';
import { beach, dust, nextLevel, progress, sea, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';
import { hear, MUSIC, SOUNDS } from './sounds';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  s.pic('bg-title', 0, 0, L.back);
  dust(s);
  const saved = progress(ctx);
  // Four cards in the sand; the tide comes and goes over them.
  const cards = [38, 24, 10, 48].map((c, i) => {
    const g = new Card(s, c, -204 + i * 136, 130 + (i % 2) * 34, L.card + i);
    g.angle = [7, -4, 4, -7][i];
    g.scale = 1.3;
    g.refresh();
    return g;
  });
  const edge = (): number => mix(-60, 120, 0.5 + 0.5 * Math.sin(ctx.time.now * 0.5));
  sea(s, L.water, edge);
  s.each(() => cards.forEach((c) => c.mark(false, edge() > c.y - 80)));
  const crab = new Group(ctx, look('crab'), 0, 316, L.card);
  s.each(() => { const t = ctx.time.now; crab.at(230 * Math.sin(t * 0.3), 300 + 2 * Math.sin(t * 1.4)); });
  new Group(ctx, look('starfish'), -300, 330, L.floor);

  const size = s.lang === 'en' ? 82 : s.lang === 'ja' ? 72 : 132;
  const name = s.sign(0, 504, s.say('title'), size, CREAM, L.hud, s.lang === 'zh' ? 'brush' : '');
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.caption(0, 404, s.say('subtitle'), s.lang === 'en' ? 26 : 28, L.hud);

  const level = nextLevel(saved);
  s.button(0, -190, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -316, 460, 88, s.say('levels'), GREEN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -428, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -428, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -520, s.say('total', total(saved)), 29, CREAM, L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  beach(s);
  const saved = progress(ctx);
  s.keys.first = 'level-' + nextLevel(saved);
  s.skin('banner', 0, 622, 520, 104, L.hud - 2);
  s.sign(0, 628, s.say('levels'), 46, CREAM, L.hud);
  DEALS.forEach((_, i) => {
    const x = -272 + (i % 5) * 136, y = 496 - Math.floor(i / 5) * 128;
    const open = i < saved.open;
    const face = s.pic('tile', x, y, L.hud + 1);
    if (!open) face.alpha = 0.5;
    s.sign(x, y + (open ? 18 : 4), String(i + 1), 44, INK, L.hud + 2).alpha = open ? 1 : 0.5;
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 32, y - 32, L.hud + 2);
      g.scale = 0.56;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    const go = (): void => {
      hear(ctx, open ? 'tap' : 'nope', { volume: 0.85 });
      if (open) start(ctx, i + 1);
    };
    face.onTap(go);
    if (open) s.keys.add(face, 'level-' + (i + 1), ...SIZES['tile'], go);
  });
  s.button(0, -578, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', brush: 'brush.ttf', body: 'body.ttf' },
  },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    take: { kind: 'button', label: 'OK', keys: ['Enter', 'ArrowUp', 'KeyW'] },
    turn: { kind: 'button', label: 'T', keys: ['Space'] },
    bucket: { kind: 'button', label: 'B', keys: ['KeyB'] },
    undo: { kind: 'button', label: 'Z', keys: ['KeyZ', 'KeyU'] },
    ...NAV,
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

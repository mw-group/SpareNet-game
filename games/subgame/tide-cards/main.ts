// Tide Solitaire: a card game on a beach. Black cards bring the tide, red cards send it back.
//
// rules.ts    the rules, without any drawing
// layouts.ts  the 20 layouts; deals.ts the 40 levels, chosen by make-deals.mjs
// solve.mjs   plays the game; check-deals.mjs proves every level with it
// words.ts    every word in English, Japanese and Chinese
// look.ts     cards and things drawn from shapes, replaced one by one by pictures
// cards.ts    one playing card
// kit.ts      colours, animation and buttons
// pieces.ts   the beach, panels, help and the saved progress
// play.ts     the game scene
// main.ts     the title, the list of levels, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { Card } from './cards';
import { DEALS } from './deals';
import { BLUE, CREAM, easeBack, GREEN, Group, H, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { IMAGES, look } from './look';
import { beach, nextLevel, progress, sea, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';

const start = (ctx: Ctx, level: number): void => {
  ctx.platform.event('level_start', { level: level });
  ctx.goto('play', { level: level });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  beach(s);
  const saved = progress(ctx);
  // Four cards in the sand; the tide comes and goes over them.
  const cards = [38, 24, 10, 48].map((c, i) => {
    const g = new Card(s, c, -204 + i * 136, 130 + (i % 2) * 34, L.card + i);
    g.angle = [7, -4, 4, -7][i];
    g.scale = 1.3;
    g.refresh();
    return g;
  });
  const edge = (): number => mix(-60, 120, 0.5 + 0.5 * Math.sin(ctx.time.now * 0.7));
  sea(s, L.water, -720, edge);
  s.each(() => cards.forEach((c) => c.mark(false, edge() > c.y - 80)));
  const crab = new Group(ctx, look('crab'), 0, 316, L.card);
  s.each(() => { const t = ctx.time.now; crab.at(230 * Math.sin(t * 0.4), 300 + 4 * Math.abs(Math.sin(t * 6))); });
  new Group(ctx, look('starfish'), -300, 330, L.floor);

  const size = s.lang === 'en' ? 92 : s.lang === 'ja' ? 74 : 124;
  const back = s.text(4, 498, s.say('title'), size, '#ffffff', L.hud);
  const name = s.text(0, 504, s.say('title'), size, '#12719e', L.hud);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 410, s.say('subtitle'), 28, '#7a6238', L.hud);

  const level = nextLevel(saved);
  s.button(0, -190, 460, 110, s.say('play', level), RED, L.hud, 'start', () => start(ctx, level));
  s.button(0, -316, 460, 88, s.say('levels'), GREEN, L.hud, 'levels', () => ctx.goto('levels'));
  s.button(-119, -428, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -428, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -520, s.say('total', total(saved)), 29, INK, L.hud);
}

function levelsScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  beach(s);
  const saved = progress(ctx);
  s.box(0, 630, W + 40, 120, BLUE, L.hud - 2);
  s.text(0, 626, s.say('levels'), 44, CREAM, L.hud);
  DEALS.forEach((_, i) => {
    const x = -272 + (i % 5) * 136, y = 496 - Math.floor(i / 5) * 128;
    const open = i < saved.open;
    s.box(x, y - 6, 122, 112, '#c9a968', L.hud, 16);
    const face = s.box(x, y, 122, 112, open ? CREAM : '#ecd6a6', L.hud + 1, 16);
    s.text(x, y + 16, String(i + 1), 46, open ? INK : '#bfa367', L.hud + 2);
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 32, y - 32, L.hud + 2);
      g.scale = 0.56;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'level-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    });
  });
  s.button(0, -578, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'nope', 'take', 'turn', 'up', 'down', 'splash', 'bucket', 'undo', 'star', 'win', 'lose']) sounds[name] = name + '.wav';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { beach: 'beach.wav' } },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    take: { kind: 'button', label: 'OK', keys: ['Enter', 'ArrowUp', 'KeyW'] },
    turn: { kind: 'button', label: 'T', keys: ['Space'] },
    bucket: { kind: 'button', label: 'B', keys: ['KeyB'] },
    undo: { kind: 'button', label: 'Z', keys: ['KeyZ', 'KeyU'] },
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    levels: { enter: levelsScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

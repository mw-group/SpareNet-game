// Toybox Golf: miniature golf in a box of building blocks. The ball carries what it rolls through.
//
// rules.ts   how the ball rolls, in fixed steps, without any drawing
// holes.ts   the 18 holes; check-holes.mjs proves each of them with solve.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    the toys drawn from shapes, replaced one by one by pictures
// kit.ts     colours, animation and buttons
// pieces.ts  the room, panels, help and the saved progress
// play.ts    the game scene
// main.ts    the title, the list of holes, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { HOLES } from './holes';
import { BLUE, CREAM, easeBack, GREEN, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { brick, honey, IMAGES, look, puddle, tape } from './look';
import { nextHole, progress, room, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';

const start = (ctx: Ctx, hole: number): void => {
  ctx.platform.event('level_start', { level: hole });
  ctx.goto('play', { hole: hole });
};

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  room(s);
  const saved = progress(ctx);
  // An open box with a little course, and a ball that goes round and picks everything up.
  new Group(ctx, brick(620, 60, 2), 0, 292, L.wall);
  new Group(ctx, brick(620, 60, 0), 0, -88, L.wall);
  new Group(ctx, brick(60, 330, 1), -305, 100, L.wall);
  new Group(ctx, brick(60, 330, 3), 305, 100, L.wall);
  s.box(0, 100, 560, 330, '#f7ecd2', L.floor);
  new Group(ctx, puddle(150, 90), -170, 190, L.zone);
  new Group(ctx, honey(150, 90), 170, 190, L.zone);
  new Group(ctx, tape(150, 70), 170, 14, L.zone);
  new Group(ctx, look('cup'), 0, 100, L.low);
  new Group(ctx, look('flag'), 0, 100, L.wall);
  const corners: [number, number, string][] = [[-170, 14, 'dry'], [-170, 190, 'wet'], [170, 190, 'honey'], [170, 14, 'magnet']];
  const balls = corners.map(([, , coat]) => { const g = new Group(ctx, look('ball-' + coat), 0, 0, L.ball); g.scale = 1.3; return g; });
  s.each(() => {
    const t = (ctx.time.now * 0.55) % 4, i = Math.floor(t), k = t - i;
    const [x0, y0] = corners[i], [x1, y1] = corners[(i + 1) % 4];
    balls.forEach((b, n) => b.at(n === i ? x0 + (x1 - x0) * k : 5000, y0 + (y1 - y0) * k));
  });

  const size = s.lang === 'en' ? 104 : s.lang === 'ja' ? 96 : 116;
  const back = s.text(4, 478, s.say('title'), size, '#ffffff', L.hud);
  const name = s.text(0, 484, s.say('title'), size, BLUE, L.hud);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });
  s.text(0, 386, s.say('subtitle'), 30, '#48607f', L.hud);

  const hole = nextHole(saved);
  s.button(0, -220, 460, 110, s.say('play', hole), RED, L.hud, 'start', () => start(ctx, hole));
  s.button(0, -346, 460, 88, s.say('holes'), BLUE, L.hud, 'holes', () => ctx.goto('holes'));
  s.button(-119, -458, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -458, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -546, s.say('total', total(saved)), 29, '#48607f', L.hud);
}

function holesScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  room(s);
  const saved = progress(ctx);
  s.box(0, 630, W + 40, 120, BLUE, L.hud - 2);
  s.text(0, 626, s.say('holes'), 44, CREAM, L.hud);
  const colors = [RED, BLUE, '#e0a010', GREEN];
  HOLES.forEach((h, i) => {
    const x = -220 + (i % 3) * 220, y = 470 - Math.floor(i / 3) * 166;
    const open = i < saved.open;
    s.box(x, y - 7, 200, 138, '#5d7894', L.hud, 20);
    const face = s.box(x, y, 200, 138, open ? CREAM : '#cfdfe9', L.hud + 1, 20);
    s.box(x, y + 57, 172, 10, open ? colors[i % 4] : '#b4c8d6', L.hud + 2, 5);
    s.text(x - 46, y + 12, String(i + 1), 52, open ? INK : '#8fa6b8', L.hud + 2);
    s.text(x + 42, y + 12, s.say('par', h.par), s.lang === 'zh' ? 22 : 26, open ? '#6c7a92' : '#9db2c2', L.hud + 2);
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 40, y - 42, L.hud + 2);
      g.scale = 0.7;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'hole-' + (i + 1)] });
    face.onTap(() => {
      ctx.audio.play(open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    });
  });
  s.button(0, -560, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
}

const sounds: Record<string, string> = {};
for (const name of ['tap', 'nope', 'hit', 'wall', 'drum', 'wet', 'honey', 'magnet', 'dry', 'stick', 'cling', 'pipe', 'door', 'pit', 'cup', 'star', 'win', 'lose']) sounds[name] = name + '.wav';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: sounds, music: { toys: 'toys.wav' } },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    more: { kind: 'button', label: '+', keys: ['ArrowUp', 'KeyW'] },
    less: { kind: 'button', label: '-', keys: ['ArrowDown', 'KeyS'] },
    shoot: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    holes: { enter: holesScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

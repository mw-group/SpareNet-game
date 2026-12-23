// Toybox Golf: miniature golf in a box of building blocks. The ball carries what it rolls through.
//
// rules.ts   how the ball rolls, in fixed steps, without any drawing
// holes.ts   the 18 holes; check-holes.mjs proves each of them with solve.mjs
// words.ts   every word in English, Japanese and Chinese
// look.ts    every picture with its size on screen
// effects.ts particles for every event
// keys.ts    the keyboard on buttons
// kit.ts     colours, animation and buttons
// pieces.ts  the room, panels, help and the saved progress
// play.ts    the game scene
// party.ts   a round with friends: turns, cards, what goes over the network, without any drawing
// friends.ts what is seen of it: the choice, the room, the others' balls, the score sheet
// main.ts    the title, the list of holes, and the game itself

import { defineGame, type Ctx } from '../../../engine/api/core';
import { codeScene, friendsScene, invitation, roomScene } from './friends';
import { HOLES } from './holes';
import { BLUE, CREAM, easeBack, GREEN, GREY, Group, H, INK, L, PLUM, RED, Stage, W } from './kit';
import { NAV } from './keys';
import { brick, honey, IMAGES, look, puddle, tape } from './look';
import { dust, nextHole, progress, room, showHelp, startMusic, total } from './pieces';
import { playScene } from './play';
import { hear, MUSIC, SOUNDS } from './sounds';

const start = (ctx: Ctx, hole: number): void => {
  ctx.platform.event('level_start', { level: hole });
  ctx.goto('play', { hole: hole });
};

function titleScene(ctx: Ctx): void {
  const code = invitation(ctx);
  if (code) { ctx.goto('room', { code: code }); return; }
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  s.pic('bg-title', 0, 0, L.back);
  dust(s);
  const saved = progress(ctx);
  // An open box with a little course, and a ball that goes round and picks everything up.
  new Group(ctx, brick(620, 60, 2), 0, 292, L.wall);
  new Group(ctx, brick(620, 60, 0), 0, -88, L.wall);
  new Group(ctx, brick(60, 330, 1), -305, 100, L.wall);
  new Group(ctx, brick(60, 330, 3), 305, 100, L.wall);
  s.pic('lawn', 0, 100, L.floor);
  new Group(ctx, puddle(150, 90), -170, 190, L.zone);
  new Group(ctx, honey(150, 90), 170, 190, L.zone);
  new Group(ctx, tape(150, 70), 170, 14, L.zone);
  new Group(ctx, look('cup'), 0, 100, L.low);
  new Group(ctx, look('flag'), 0, 100, L.wall);
  const corners: [number, number, string][] = [[-170, 14, 'dry'], [-170, 190, 'wet'], [170, 190, 'honey'], [170, 14, 'magnet']];
  const balls = corners.map(([, , coat]) => { const g = new Group(ctx, look('ball-' + coat), 0, 0, L.ball); g.scale = 1.3; return g; });
  s.each(() => {
    const t = (ctx.time.now * 0.4) % 4, i = Math.floor(t), k = t - i;
    const [x0, y0] = corners[i], [x1, y1] = corners[(i + 1) % 4];
    balls.forEach((b, n) => b.at(n === i ? x0 + (x1 - x0) * k : 5000, y0 + (y1 - y0) * k));
  });

  const size = s.lang === 'en' ? 82 : s.lang === 'ja' ? 84 : 108;
  const name = s.sign(0, 496, s.say('title'), size, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });
  s.caption(0, 400, s.say('subtitle'), 29, L.hud);

  const hole = nextHole(saved);
  s.button(0, -214, 460, 110, s.say('play', hole), RED, L.hud, 'start', () => start(ctx, hole));
  s.button(0, -340, 460, 92, s.say('friends'), BLUE, L.hud, 'friends', () => ctx.goto('friends'));
  s.pic('pals', -190, -330, L.hud + 1);
  s.button(0, -452, 460, 80, s.say('holes'), GREEN, L.hud, 'holes', () => ctx.goto('holes'));
  s.button(-119, -550, 222, 80, s.say('help'), PLUM, L.hud, 'help', () => showHelp(s, () => undefined));
  s.button(119, -550, 222, 80, s.say('ranking'), PLUM, L.hud, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -622, s.say('total', total(saved)), 29, CREAM, L.hud);
}

function holesScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  s.keys.free = true;
  startMusic(ctx);
  room(s);
  const saved = progress(ctx);
  s.keys.first = 'hole-' + nextHole(saved);
  s.skin('banner', 0, 622, 520, 104, L.hud - 2);
  s.sign(0, 628, s.say('holes'), 44, CREAM, L.hud);
  HOLES.forEach((h, i) => {
    const x = -220 + (i % 3) * 220, y = 470 - Math.floor(i / 3) * 166;
    const open = i < saved.open;
    const face = s.skin('tile', x, y, 204, 142, L.hud + 1);
    if (!open) face.alpha = 0.45;
    s.sign(x - 46, y + 18, String(i + 1), 50, INK, L.hud + 2).alpha = open ? 1 : 0.5;
    s.text(x + 42, y + 14, s.say('par', h.par), s.lang === 'zh' ? 22 : 26, GREY, L.hud + 2).alpha = open ? 1 : 0.6;
    if (open) for (let k = 0; k < 3; k++) {
      const g = new Group(ctx, look(k < (saved.stars[i] || 0) ? 'star' : 'nostar'), x + (k - 1) * 40, y - 34, L.hud + 2);
      g.scale = 0.66;
      g.refresh();
    }
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'hole-' + (i + 1)] });
    const go = (): void => {
      hear(ctx, open ? 'tap' : 'nope');
      if (open) start(ctx, i + 1);
    };
    face.onTap(go);
    if (open) s.keys.add(face, 'hole-' + (i + 1), 204, 142, go);
  });
  s.button(0, -560, 340, 88, s.say('toTitle'), PLUM, L.hud, 'title', () => ctx.goto('title'));
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: 'sign.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' },
  },
  actions: {
    left: { kind: 'button', label: '<', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '>', keys: ['ArrowRight', 'KeyD'] },
    more: { kind: 'button', label: '+', keys: ['ArrowUp', 'KeyW'] },
    less: { kind: 'button', label: '-', keys: ['ArrowDown', 'KeyS'] },
    shoot: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
    ...NAV,
  },
  start: 'title',
  // Everything can be done with the pointer; the keys are extra, so no pads are drawn.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    holes: { enter: holesScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    friends: { enter: friendsScene, controls: 'none' },
    code: { enter: codeScene, controls: 'none' },
    room: { enter: roomScene, controls: 'none' },
  },
});

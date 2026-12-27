// Star Catcher: a small bear with a basket on its head catches the stars that fall from the sky
// and dodges the meteors between them. Every star flies back up, until a picture is whole.
//
// content/    the twelve nights and the rounds of the endless one, with their pictures; the platform keeps them
// rules.ts    what falls and the bear, without any drawing; check-nights.mjs plays the nights
// pictures.ts where the stars of a picture go
// words.ts    every word in English, Japanese and Chinese
// look.ts     every picture with its size on screen
// effects.ts  particles for every event
// kit.ts      colours, animation and buttons
// pieces.ts   the places, the bear, the picture in the sky, panels and the saved progress
// play.ts     a night
// main.ts     the title, the star book, and the game itself

import { defineGame, type Ctx } from '../../engine/api/core';
import * as FX from './effects';
import { clamp, CORAL, CREAM, easeBack, GOLD, L, Stage, TEAL } from './kit';
import { IMAGES, SHEETS } from './look';
import { Bear, Chart, endlessBest, openBook, openEndless, openNight, progress, scenery } from './pieces';
import { playScene } from './play';
import { GROUND, type Night } from './rules';
import { hear, MUSIC, SOUNDS } from './sounds';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), best = endlessBest(ctx);
  ctx.audio.music('title', { volume: 0.55, fade: 0.8 });
  scenery(s, 0);

  // The bear runs after a star now and then and always catches it.
  const bear = new Bear(s, 0, 1.15);
  let x = 0, vx = 0, face = 1, wait = 1.6, star: ReturnType<Stage['pic']> | null = null, trail: { stop(): void } | null = null, at = 0, fall = 0;
  s.each((dt) => {
    wait -= dt;
    if (!star && wait <= 0) {
      at = clamp(-x + ctx.random.range(-120, 120), -230, 230);
      star = s.pic('star', at, 720, L.bear - 1);
      trail = s.fx.emitter(FX.trail(FX.HUE.star), { follow: star, dy: 14, rate: 9, layer: L.bear - 2 });
      fall = 0;
    }
    let want = 0;
    if (star) {
      fall += dt;
      star.y -= 215 * dt;
      star.x = at + 26 * Math.sin(fall * 2);
      star.angle = 9 * Math.sin(fall * 2);
      if (star.y < 420) want = clamp((star.x - x) * 5, -300, 300);
      if (star.y < GROUND + 190) {
        s.fx.burst(FX.caught(FX.HUE.star, 2), star.x, star.y);
        hear(ctx, 'catch', { volume: 0.25 });
        bear.dip();
        bear.show('glad', 1.1);
        trail?.stop();
        star.kill();
        star = null;
        wait = ctx.random.range(1.6, 3);
      }
    }
    vx += (want - vx) * Math.min(1, dt * 8);
    x += vx * dt;
    if (Math.abs(vx) > 40) face = Math.sign(vx);
    bear.at(x, GROUND, vx, face, dt);
  });
  bear.body.onTap(() => { bear.show('cheer', 0.9); hear(ctx, 'catch', { volume: 0.4, rate: 1.3 }); s.fx.burst(FX.caught(FX.HUE.star, 3), x, GROUND + 170); });

  const size = s.lang === 'en' ? 104 : s.lang === 'ja' ? 128 : 186;
  const name = s.sign(0, 470, s.say('title'), size, GOLD, L.hud);
  s.text(0, 296, s.say('subtitle'), 32, CREAM, L.hud);
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = Math.max(0.01, easeBack(k)); });

  const next = ctx.content.reached('nights') + 1;
  s.button(0, 132, 430, 112, s.say('start') + '  ·  ' + s.say('night', next), CORAL, L.hud, 'start', () => openNight(ctx, next));
  s.button(0, 2, 430, 94, s.say('endless'), TEAL, L.hud, 'endless', () => openEndless(ctx));
  s.button(-112, -112, 206, 84, s.say('book'), TEAL, L.hud, 'book', () => openBook(ctx));
  s.button(112, -112, 206, 84, s.say('ranking'), TEAL, L.hud, 'ranking', () => ctx.platform.rank.show());
  if (best) s.text(0, -598, s.say('endless') + '  ' + s.say('best', best), 28, CREAM, L.hud);
}

/** The star book: twelve nights; a finished one shows its picture. */
function bookScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), saved = progress(ctx), done = (data as { nights: Night[] }).nights, reached = ctx.content.reached('nights');
  ctx.audio.music('title', { volume: 0.55, fade: 0.8 });
  scenery(s, 3);
  s.skin('banner', 0, 590, 540, 112, L.hud - 2);
  s.sign(0, 596, s.say('book'), 52, CREAM, L.hud);
  for (let i = 0; i < ctx.content.count('nights'); i++) {
    const x = -224 + (i % 3) * 224, y = 424 - Math.floor(i / 3) * 232, n = done[i], bits = n ? saved.stars[i] || 1 : 0, open = i <= reached;
    s.skin('plate', x, y - 10, 206, 214, L.hud - 1).alpha = open ? 1 : 0.55;
    if (n) {
      const c = new Chart(s, n, n.goal, x, y + 26, 58, L.hud, 0);
      c.dots.forEach((_, k) => c.light(k));
      void c.join(0);
    } else {
      s.pic('medal', x, y + 26, L.hud, 0.94).alpha = open ? 1 : 0.4;
      s.sign(x, y + 28, open ? String(i + 1) : '?', 50, CREAM, L.hud + 1).alpha = open ? 1 : 0.5;
    }
    if (open) for (let k = 0; k < 3; k++) s.pic('star', x - 44 + k * 44, y - 80, L.hud + 1, 0.56).alpha = (bits >> k) & 1 ? 1 : 0.25;
    s.spot(x, y - 10, 206, 214, 'night-' + (i + 1), L.hud + 2, () => { if (open) openNight(ctx, i + 1); else hear(ctx, 'nope', { volume: 0.5 }); });
  }
  s.button(0, -580, 280, 92, s.say('back'), CORAL, L.hud, 'back', () => ctx.goto('title'));
}

export default defineGame({
  musicFade: true,
  screen: { width: 720, height: 1360, orientation: 'portrait' },
  assets: { images: IMAGES, sheets: SHEETS, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    dash: { kind: 'button', label: 'Dash', keys: ['Space', 'Enter', 'KeyZ', 'ShiftLeft'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  // One finger does everything, so the engine's own pads stay hidden.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    book: { enter: bookScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});

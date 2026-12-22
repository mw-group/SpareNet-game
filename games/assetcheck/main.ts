// Engine self-check: images, sprite sheet animation and sounds in a real build. Not a game.
import { defineGame, type Ctx } from '../../engine/api/core';

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {
    images: { hero: 'img/hero.png' },
    sheets: { walk: { file: 'img/walk.png', frameWidth: 32, frameHeight: 32, anims: { go: { frames: [0, 1, 2, 3], fps: 4, loop: true }, once: { frames: [3, 2], fps: 4, loop: false } } } },
    sounds: { beep: 'sfx/beep.wav' },
    data: { levels: 'levels.json' },
  },
  actions: {},
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        const hero = ctx.world.spawn({ x: -160, y: 0, image: 'hero', hit: true });
        const walker = ctx.world.spawn({ x: 160, y: 0, sheet: { name: 'walk', anim: 'go' } });
        ctx.world.spawn({ x: 0, y: 0, image: 'missing' });
        const info = ctx.ui.text({ anchor: 'top', dy: -30, text: '', size: 20 });
        const once = ctx.world.spawn({ x: 160, y: -100, sheet: { name: 'walk', anim: 'once' } });
        const levels = ctx.data<{ levels: number[]; title: string }>('levels');
        ctx.time.every(0.25, () => info.set(`hero ${hero.width}x${hero.height} walker ${walker.width}x${walker.height} once ${once.width} data ${levels.title} ${levels.levels.join('/')}`));
        ctx.time.after(2, () => hero.setImage('walk'));
        hero.onTap(() => ctx.audio.play('beep'));
      },
    },
  },
});

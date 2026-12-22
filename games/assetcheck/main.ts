// Engine self-check: images, sprite sheets, sounds, data, sizes, clipping, controls and saves in a real build. Not a game.
import { defineGame, type Ctx } from '../../engine/api/core';
import { label } from './extra';

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {
    images: { hero: 'img/hero.png', bar: 'img/bar.png' },
    sheets: {
      walk: { file: 'img/walk.png', frameWidth: 32, frameHeight: 32, anims: { go: { frames: [0, 1, 2, 3], fps: 4, loop: true }, once: { frames: [3, 2], fps: 4, loop: false } } },
      // Every frame is mostly empty, with a small square in a different corner.
      corner: { file: 'img/corner.png', frameWidth: 32, frameHeight: 32, anims: { br: { frames: [3], fps: 1, loop: false } } },
    },
    sounds: { beep: 'sfx/beep.wav' },
    data: { levels: 'levels.json' },
    // Liberation Mono (SIL Open Font License 1.1): every letter is exactly 0.6 of the size wide, which the check measures.
    fonts: { mono: 'font/mono.ttf' },
  },
  actions: {
    move: { kind: 'stick', label: 'Move' },
    jump: { kind: 'button', label: 'A', keys: ['Space'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        // The same words in a listed font and in the device's font; the check compares their widths.
        ctx.world.spawn({ x: 0, y: -150, text: { text: 'MMMMiiii', size: 40, font: 'mono' }, tags: ['font-mono'] });
        ctx.world.spawn({ x: 0, y: -200, text: { text: 'MMMMiiii', size: 40 }, tags: ['font-plain'] });
        ctx.world.spawn({ x: 0, y: -250, text: { text: 'MMMMiiii', size: 40, font: 'missing' }, tags: ['font-missing'] });
        const hero = ctx.world.spawn({ x: -240, y: 110, image: 'hero', hit: true });
        const walker = ctx.world.spawn({ x: -150, y: 110, sheet: { name: 'walk', anim: 'go' } });
        ctx.world.spawn({ x: -60, y: 110, image: 'missing' });
        const once = ctx.world.spawn({ x: 30, y: 110, sheet: { name: 'walk', anim: 'once' } });
        // A picture with an empty margin must keep its shape, at its own size and at a given size.
        const bar = ctx.world.spawn({ x: -100, y: 0, image: 'bar' });
        const small = ctx.world.spawn({ x: 0, y: 0, image: 'bar', size: { width: 45, height: 45 } });
        ctx.world.spawn({ x: 120, y: 0, sheet: { name: 'corner' } });
        ctx.world.spawn({ x: 240, y: 0, sheet: { name: 'corner', anim: 'br' }, size: { width: 96, height: 96 } });
        // Outside the design screen: must never be seen, however wide the window is.
        ctx.world.spawn({ x: 420, y: 0, shape: { kind: 'rect', width: 100, height: 100, color: '#00ff00' } });
        const info = ctx.ui.text({ anchor: 'top', dy: -24, text: '', size: 16 });
        const levels = ctx.data<{ levels: number[]; title: string }>('levels');
        ctx.save.set('best', ctx.save.get('best', 0) + 1);
        ctx.time.every(0.25, () => info.set(`hero ${hero.width}x${hero.height} walker ${walker.width}x${walker.height} once ${once.width} bar ${bar.width}x${bar.height} small ${small.width}x${small.height} data ${levels.title} ${levels.levels.join('/')}`));
        label(ctx);
        ctx.time.after(2, () => hero.setImage('walk'));
        hero.onTap(() => ctx.audio.play('beep'));
        ctx.time.after(6, () => ctx.goto('menu'));
      },
    },
    // A menu shows no touch controls.
    menu: {
      controls: 'none',
      enter(ctx: Ctx) {
        ctx.ui.text({ anchor: 'center', text: 'menu', size: 28 });
        ctx.time.after(3, () => ctx.goto('only'));
      },
    },
    // A scene can keep just some of them.
    only: {
      controls: ['jump'],
      enter(ctx: Ctx) {
        ctx.ui.text({ anchor: 'center', text: 'only', size: 28 });
      },
    },
  },
});

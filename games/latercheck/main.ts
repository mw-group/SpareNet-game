// Check game for loading in steps: what is fetched before the first scene, what comes in behind it,
// and what a scene fetches itself with ctx.load.
// `bar` is listed in assets.later, so it must be missing at first and there after ctx.load(['bar']).
// The sound comes in the background, the music when it is first played.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {
    images: { hero: 'img/hero.png', bar: 'img/bar.png' },
    sounds: { beep: 'sfx/beep.wav' },
    music: { tune: 'sfx/tune.wav' },
    later: ['bar'],
  },
  actions: {},
  start: 'first',
  scenes: {
    first: {
      controls: 'none',
      async enter(ctx) {
        const width = (image: string): number => { const a = ctx.world.spawn({ x: 0, y: 0, image }); const w = a.width; a.kill(); return w; };
        say('at start', { hero: width('hero'), bar: width('bar') });
        ctx.audio.music('tune');
        const hum = ctx.audio.loop('beep', { volume: 0.2 });
        ctx.time.after(1.5, () => { say('loop', { playing: hum.playing }); hum.stop(); });
        await ctx.load(['bar', 'bar', 'nothing-of-that-name']);
        say('after load', { bar: width('bar') });
        ctx.world.spawn({ x: 0, y: 0, image: 'bar' });
      },
    },
  },
});

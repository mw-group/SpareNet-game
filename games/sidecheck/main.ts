// Check game for models that show their backs (ModelLook.twoSided). The viewer stands inside a red box and looks
// at a wall from behind. Without twoSided the wall is not drawn and the green sky shows; with it the wall is red.
// First the plain box, then the same box with twoSided; the log says which one is up. Nothing to press.

import { defineGame } from '../../engine/api/core';
import { stage3d, type Part } from '../../engine/api/stage3d';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what);

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'box',
  scenes: {
    box: {
      controls: 'none',
      async enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#00ff00', horizon: '#00ff00', bottom: '#00ff00' }, light: { dir: [0.3, -1, 0.5], sun: 0.5, ambient: 0.5 } });
        const box: Part[] = [{ kind: 'box', size: [6, 6, 6], at: [0, 1.5, 0], color: '#ff0000', bright: true }];
        stage.model('plain', box, 'shine');
        stage.model('both', box, { paint: 'shine', twoSided: true });
        stage.view.look({ x: 0, y: 1.5, z: 0 }, { x: 0, y: 1.5, z: 1 });
        const plain = stage.add('plain');
        await ctx.time.wait(0.5);
        say('plain');
        await ctx.time.wait(2);
        plain.remove();
        stage.add('both');
        await ctx.time.wait(0.5);
        say('both');
      },
    },
  },
});

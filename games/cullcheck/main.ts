// Check game for leaving out what the viewer cannot see: 400 posts stand in a field in front of the viewer.
// Every two seconds the viewer turns round, so that all posts are behind it, and back again.
// A page around the game counts the drawings of a frame in both directions.

import { defineGame } from '../../engine/api/core';
import { stage3d, type Stage3D } from '../../engine/api/stage3d';

let s: { stage: Stage3D; t: number; back: boolean } | null = null;
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'field',
  scenes: {
    field: {
      controls: 'none',
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#2a4a8a', horizon: '#c8d8f0', bottom: '#506070' } });
        stage.model('post', [{ kind: 'box', size: [0.4, 2, 0.4], at: [0, 1, 0], color: '#e0a040' }]);
        for (let i = 0; i < 400; i++) stage.add('post', { x: ((i % 20) - 9.5) * 1.5, z: 6 + Math.floor(i / 20) * 1.5 });
        s = { stage, t: 0, back: true };
      },
      update(_ctx, dt) {
        if (!s) return;
        s.t += dt;
        const back = Math.floor(s.t / 2) % 2 === 1;
        if (back === s.back) return;
        s.back = back;
        s.stage.view.look({ x: 0, y: 4, z: 0 }, { x: 0, y: 2, z: back ? -20 : 20 });
        say('looking', { back });
      },
    },
  },
});

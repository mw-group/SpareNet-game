// Check game for the split screen of the 3D stage: one stage, two viewers.
// A red and a blue post stand on a floor; the first viewer circles to the left, the second to the right.
// The picture changes every three seconds: one viewer, side by side, one above the other, and one above
// the other with the upper picture turned by 180 degrees (two people with the phone lying between them).
// Every finger on the screen gets a yellow dot (ctx.input.pointers).
// A white dot is put where each viewer sees the top of the red post (toScreen with a view number).

import { defineGame, type Actor } from '../../engine/api/core';
import { stage3d, type Stage3D } from '../../engine/api/stage3d';

const HOW = ['none', 'columns', 'rows', 'rows'] as const;
let s: { stage: Stage3D; t: number; step: number; dots: Actor[]; tips: Actor[]; device: string } | null = null;
// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'yard',
  scenes: {
    yard: {
      controls: 'none',
      enter(ctx) {
        const stage = stage3d(ctx, { sky: { top: '#2a4a8a', horizon: '#c8d8f0', bottom: '#506070' }, fog: { color: '#c8d8f0', near: 20, far: 60 } });
        stage.model('floor', [{ kind: 'box', size: [30, 0.2, 30], at: [0, -0.1, 0], color: '#6a8a5a' }]);
        stage.model('red', [{ kind: 'box', size: [0.6, 3, 0.6], at: [0, 1.5, 0], color: '#e04040' }]);
        stage.model('blue', [{ kind: 'box', size: [0.6, 2, 0.6], at: [0, 1, 0], color: '#4060e0' }]);
        stage.add('floor'); stage.add('red', { x: -2, z: 0 }); stage.add('blue', { x: 2, z: 0 });
        const dot = (): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 6, color: '#ffffff' }, layer: 90 });
        const tip = (): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 14, color: '#ffd040' }, layer: 91 });
        s = { stage, t: 0, step: -1, dots: [dot(), dot()], tips: [tip(), tip(), tip(), tip()], device: '' };
      },
      update(ctx, dt) {
        if (!s) return;
        s.t += dt;
        const step = Math.floor(s.t / 3) % 4;
        if (step !== s.step) { s.step = step; s.stage.split(HOW[step]); s.stage.views[0].roll = step === 3 ? 180 : 0; say('split', { how: HOW[step], turned: step === 3, views: s.stage.views.length }); }
        if (ctx.input.device !== s.device) { s.device = ctx.input.device; say('device', s.device); }
        const fingers = ctx.input.pointers;
        s.tips.forEach((a, i) => { const f = fingers[i]; a.visible = !!f && f.down; if (f) { a.x = f.x; a.y = f.y; } });
        for (const f of fingers) if (f.pressed || !f.down) say('finger', { id: f.id, x: Math.round(f.x), y: Math.round(f.y), down: f.down, pressed: f.pressed });
        s.stage.views.forEach((v, i) => {
          const a = s!.t * 0.5 * (i ? -1 : 1) + i * 2;
          v.look({ x: Math.sin(a) * 9, y: 3 + i, z: Math.cos(a) * 9 }, { x: 0, y: 1, z: 0 });
          const p = s!.stage.toScreen(-2, 3, 0, i);
          s!.dots[i].visible = !!p;
          if (p) { s!.dots[i].x = p.x; s!.dots[i].y = p.y; }
        });
        if (s.stage.views.length < 2) s.dots[1].visible = false;
      },
    },
  },
});

// Check game for the 3D stage module. Not a real game: a floor, a turning box and a glowing ball,
// with a flat text on top and the box's place on the screen reported through a platform event.
import { defineGame, type Ctx } from '../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../engine/api/stage3d';

let state: { crate: Thing; stage: Stage3D; t: number; told: boolean } | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'show',
  scenes: {
    show: {
      controls: 'none',
      enter(ctx: Ctx) {
        const stage = stage3d(ctx, {
          sky: { top: '#16204a', horizon: '#e98a5b', bottom: '#2a1a3a' },
          fog: { color: '#e98a5b', near: 20, far: 60 },
        });
        stage.model('floor', [{ kind: 'box', size: [12, 0.2, 10], color: '#3d7a5a' }]);
        stage.model('crate', [{ kind: 'box', size: [2, 2, 2], color: '#d9a441', bevel: 0.15 }]);
        stage.model('lamp', [{ kind: 'sphere', radius: 0.6, color: '#fff2a8' }], 'glow');
        for (let i = 0; i < 6; i++) stage.add('floor', { z: i * 10, y: -1.1 });
        const crate = stage.add('crate', { z: 8 });
        stage.add('lamp', { x: 3, y: 2, z: 10 });
        stage.view.look({ x: 0, y: 3, z: -4 }, { x: 0, y: 0, z: 8 });
        ctx.ui.text({ anchor: 'top', dy: -30, text: 'FLAT TEXT ON TOP', size: 36, color: '#ffffff' });
        ctx.world.spawn({ x: -380, y: -200, shape: { kind: 'rect', width: 80, height: 80, color: '#ff3355' } });
        state = { crate, stage, t: 0, told: false };
      },
      update(ctx: Ctx, dt: number) {
        const s = state!;
        s.crate.ry += 60 * dt;
        s.t += dt;
        if (s.t > 0.5 && !s.told) {
          s.told = true;
          ctx.platform.event('stage', { crate: s.stage.toScreen(0, 0, 8), left: s.stage.toScreen(-3, 0, 8), behind: s.stage.toScreen(0, 0, -30) });
        }
      },
    },
  },
});

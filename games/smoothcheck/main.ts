// Check game for even movement: a runner at constant speed with the camera on it, over a striped floor.
// Every frame it notes how far the runner and the camera went, so a test can see whether the steps are even.
import { defineGame, type Actor, type Ctx } from '../../engine/api/core';

let runner: Actor | null = null;
let last = { x: 0, cam: 0 };
let steps: number[] = [], camSteps: number[] = [], offsets: number[] = [], times: number[] = [];
let clock = 0;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'run',
  scenes: {
    run: {
      controls: 'none',
      enter(ctx: Ctx) {
        for (let i = 0; i < 400; i++) ctx.world.spawn({ x: i * 60, y: -200, shape: { kind: 'rect', width: 30, height: 80, color: i % 2 ? '#3d4a66' : '#55607a' } });
        runner = ctx.world.spawn({ x: 0, y: -120, shape: { kind: 'rect', width: 40, height: 60, color: '#ffd54a' } });
        runner.vx = 300;
        ctx.camera.follow(runner, { lerp: 0.15 });
        last = { x: 0, cam: ctx.camera.x };
        steps = []; camSteps = []; offsets = []; times = []; clock = 0;
        ctx.platform.event('ready', {});
      },
      update(ctx: Ctx, dt: number) {
        if (!runner) return;
        clock += dt;
        // The runner's own step of this frame is taken after this function, so what is seen here is the step before.
        steps.push(runner.x - last.x); camSteps.push(ctx.camera.x - last.cam); offsets.push(runner.x - ctx.camera.x); times.push(dt);
        last = { x: runner.x, cam: ctx.camera.x };
        if (steps.length === 400) {
          const tail = (a: number[]) => a.slice(100);
          const spread = (a: number[]) => { const t = tail(a), m = t.reduce((s, v) => s + v, 0) / t.length; return { mean: m, min: Math.min(...t), max: Math.max(...t), dev: Math.sqrt(t.reduce((s, v) => s + (v - m) ** 2, 0) / t.length) }; };
          ctx.platform.event('result', { dt: spread(times), runner: spread(steps), camera: spread(camSteps), offset: spread(offsets), clock, x: runner.x });
        }
      },
    },
  },
});

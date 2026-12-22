// Check game for the effects module: every ready-made effect side by side on a dark and a light half,
// a trail behind a moving ball, a steady emitter, and the limit on particles. Reported through platform events.
import { defineGame, type Ctx } from '../../engine/api/core';
import { fx, type EffectName, type Fx } from '../../engine/api/fx';

const NAMES: EffectName[] = ['hit', 'explosion', 'sparks', 'smoke', 'dust', 'pickup', 'magic', 'splash', 'leaves', 'confetti', 'win', 'shockwave'];
let f: Fx | null = null;
let t = 0, step = 0;
const seen: Record<string, number> = {};

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'lab',
  scenes: {
    lab: {
      controls: 'none',
      enter(ctx: Ctx) {
        ctx.world.spawn({ x: -240, y: 0, shape: { kind: 'rect', width: 480, height: 540, color: '#14161f' } });
        ctx.world.spawn({ x: 240, y: 0, shape: { kind: 'rect', width: 480, height: 540, color: '#e9e2d0' } });
        f = fx(ctx);
        t = 0; step = 0;
        NAMES.forEach((name, i) => {
          const col = i % 6, row = Math.floor(i / 6);
          ctx.world.spawn({ x: -400 + col * 160, y: 250 - row * 250, text: { text: name, size: 18, color: col < 3 ? '#ffffff' : '#222222' } });
        });
        const ball = ctx.world.spawn({ x: -400, y: -230, shape: { kind: 'circle', radius: 9, color: '#9ad8ff' }, layer: 10 });
        ball.vx = 420;
        f.trail(ball);
        f.emitter('smoke', { x: 420, y: -240, rate: 6 });
        ctx.platform.event('ready');
      },
      update(ctx: Ctx, dt: number) {
        if (!f) return;
        t += dt;
        const play = () => NAMES.forEach((name, i) => {
          const col = i % 6, row = Math.floor(i / 6);
          const before = f!.count;
          f!.burst(name, -400 + col * 160, 160 - row * 250, name === 'win' || name === 'confetti' ? { scale: 0.45 } : { scale: 0.6 });
          seen[name] = f!.count - before;
        });
        if (step === 0 && t > 0.3) { step = 1; play(); ctx.platform.event('played', { count: f.count }); }
        if (step === 1 && t > 4.5) {
          step = 2;
          const quiet = f.count;
          for (let i = 0; i < 40; i++) f.burst('confetti', 0, 0);
          const full = f.count;
          f.clear();
          const cleared = f.count;
          f.burst('hit', 0, 0, { color: '#40ff80', scale: 2 });
          ctx.platform.event('result', { seen, quiet, full, cleared, after: f.count });
        }
        if (step === 2 && t > 5.2) { step = 3; play(); ctx.platform.event('again', { count: f.count }); }
      },
    },
  },
});

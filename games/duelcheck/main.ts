// Check game for two players at one screen: each side has its own keys and its own gamepad.
// Two squares move; a hit button of each side is counted.

import { defineGame, type Actor } from '../../engine/api/core';

let a: Actor, b: Actor, hits = [0, 0];

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move1: { kind: 'stick', label: 'P1 move', keys: 'wasd' },
    hit1: { kind: 'button', label: 'P1 hit', keys: ['KeyF'] },
    move2: { kind: 'stick', label: 'P2 move', keys: 'arrows', player: 2 },
    hit2: { kind: 'button', label: 'P2 hit', keys: ['Slash'], player: 2 },
  },
  start: 'ring',
  scenes: {
    ring: {
      enter(ctx) {
        hits = [0, 0];
        a = ctx.world.spawn({ x: -200, y: 0, shape: { kind: 'rect', width: 60, height: 60, color: '#ff6b5a' } });
        b = ctx.world.spawn({ x: 200, y: 0, shape: { kind: 'rect', width: 60, height: 60, color: '#5aa8ff' } });
        ctx.time.every(0.1, () => ctx.platform.event('duel', { ax: a.x, bx: b.x, hits }));
      },
      update(ctx, dt) {
        a.x += ctx.input.stick('move1').x * 300 * dt;
        b.x += ctx.input.stick('move2').x * 300 * dt;
        if (ctx.input.pressed('hit1')) hits[0]++;
        if (ctx.input.pressed('hit2')) hits[1]++;
      },
    },
  },
});

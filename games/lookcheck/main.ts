// Check game for looking around: caught mouse, a dragged finger, the right stick of a gamepad,
// and mouse buttons and the wheel as keys. The numbers on screen are the view's turn in degrees.

import { defineGame } from '../../engine/api/core';

let yaw = 0, pitch = 0, shots = 0, wheel = 0;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    fire: { kind: 'button', label: 'Fire', keys: ['Mouse0'] },
    aim: { kind: 'button', label: 'Aim', keys: ['Mouse2'] },
    next: { kind: 'button', label: 'Next', keys: ['WheelDown'] },
  },
  start: 'look',
  scenes: {
    look: {
      enter(ctx) {
        yaw = 0; pitch = 0; shots = 0; wheel = 0;
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#22303f' } });
        const text = ctx.world.spawn({ x: 0, y: 0, text: { text: '', size: 30, color: '#ffffff' } });
        ctx.input.capture(true);
        let was = false;
        ctx.time.every(0.05, () => {
          text.setText(`yaw ${yaw.toFixed(1)}  pitch ${pitch.toFixed(1)}  ${ctx.input.captured ? 'mouse caught' : 'click to catch the mouse'}  shots ${shots}  wheel ${wheel}`);
          if (was !== ctx.input.captured) { was = ctx.input.captured; ctx.platform.event(was ? 'caught' : 'freed'); }
          ctx.platform.event('view', { yaw, pitch, shots, wheel, aim: ctx.input.down('aim') });
        });
      },
      update(ctx) {
        yaw += ctx.input.look.x;
        pitch = Math.max(-80, Math.min(80, pitch + ctx.input.look.y));
        if (ctx.input.pressed('fire')) shots++;
        if (ctx.input.pressed('next')) wheel++;
      },
    },
  },
});

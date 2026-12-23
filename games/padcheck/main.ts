// Check game for four players at one screen: each has a stick and a button, read from the first to the fourth
// gamepad. Players 1 and 2 also have keys (WASD + F, arrows + L); players 3 and 4 have gamepads only.
// Four squares move with the sticks and grow while the button is held; changes are reported to the console.

import { defineGame, type Actor } from '../../engine/api/core';

const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
const COLORS = ['#e0503c', '#3c78e0', '#3cb060', '#e0b030'];
let squares: Actor[] = [];
let before = '';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move1: { kind: 'stick', label: 'Move 1', keys: 'wasd' },
    hit1: { kind: 'button', label: 'Hit 1', keys: ['KeyF'] },
    move2: { kind: 'stick', label: 'Move 2', keys: 'arrows', player: 2 },
    hit2: { kind: 'button', label: 'Hit 2', keys: ['KeyL'], player: 2 },
    move3: { kind: 'stick', label: 'Move 3', keys: 'none', player: 3 },
    hit3: { kind: 'button', label: 'Hit 3', player: 3 },
    move4: { kind: 'stick', label: 'Move 4', keys: 'none', player: 4 },
    hit4: { kind: 'button', label: 'Hit 4', player: 4 },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx) {
        squares = COLORS.map((color, i) => ctx.world.spawn({ x: -300 + i * 200, y: 0, shape: { kind: 'rect', width: 60, height: 60, color } }));
        before = '';
      },
      update(ctx) {
        const state = squares.map((sq, i) => {
          const v = ctx.input.stick('move' + (i + 1)), held = ctx.input.down('hit' + (i + 1));
          sq.x = -300 + i * 200 + v.x * 60;
          sq.y = v.y * 60;
          sq.scaleX = sq.scaleY = held ? 1.5 : 1;
          return [Math.round(v.x * 10) / 10, Math.round(v.y * 10) / 10, held ? 1 : 0];
        });
        const now = JSON.stringify({ pads: ctx.input.pads, state });
        if (now !== before) { before = now; say('state', { pads: ctx.input.pads, state }); }
      },
    },
  },
});

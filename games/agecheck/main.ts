// Check game for the true moment of a press: every press of the key F, of the mouse or of a finger reports
// how long before the frame it happened.

import { defineGame } from '../../engine/api/core';

const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: { hit: { kind: 'button', label: 'Hit', keys: ['KeyF', 'Mouse2'] } },
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      enter() { /* nothing to set up */ },
      update(ctx) {
        const ms = (s: number) => Math.round(s * 1000);
        if (ctx.input.pressed('hit')) say('hit', { age: ms(ctx.input.age('hit')) });
        else if (ctx.input.age('hit') !== 0) say('wrong', { age: ctx.input.age('hit') });
        if (ctx.input.pointer.pressed) say('pointer', { age: ms(ctx.input.age()) });
      },
    },
  },
});

// Check game for the gate (engine/cocos/gate.ts): saves are there when the first scene reads them, whoever
// keeps them (this device for a guest, the platform for a signed-in player), and a save written here is kept.
// Each start reads `count`, says it, and writes one more. Nothing to press.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'first',
  scenes: {
    first: {
      controls: 'none',
      enter(ctx) {
        const count = ctx.save.get('count', 0), words = ctx.save.get<{ text: string } | null>('words', null);
        say('read', { count, words });
        ctx.save.set('count', count + 1);
        ctx.save.set('words', { text: 'start ' + (count + 1) });
        say('wrote', { count: ctx.save.get('count', 0) });
        ctx.ui.text({ anchor: 'center', text: 'starts: ' + (count + 1), size: 40, color: '#ffffff' });
      },
    },
  },
});

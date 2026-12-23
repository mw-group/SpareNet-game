// Check game for the text field (ctx.ui.input): typing, Enter, an input method that composes, and that
// keys typed into the field do not reach the game's actions. A second scene proves the field ends with its scene.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: { jump: { kind: 'button', label: 'Jump', keys: ['Space', 'KeyA'] } },
  start: 'type',
  scenes: {
    type: {
      controls: 'none',
      enter(ctx) {
        ctx.ui.text({ anchor: 'center', dy: 60, text: 'Type a guess', size: 26, color: '#ffffff' });
        const field = ctx.ui.input({
          anchor: 'bottom', dy: 30, width: 360, placeholder: 'your guess', max: 20,
          onChange: (t) => say('change', { text: t }),
          onEnter: (t) => { say('enter', { text: t, focused: field.focused }); field.value = ''; if (t === 'next') ctx.goto('empty'); },
        });
      },
      update(ctx) { if (ctx.input.pressed('jump')) say('jump', {}); },
    },
    empty: { controls: 'none', enter(ctx) { ctx.ui.text({ anchor: 'center', text: 'no field here', size: 26, color: '#ffffff' }); say('scene', { name: 'empty' }); } },
  },
});

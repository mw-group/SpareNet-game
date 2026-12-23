// Check game for the built-in dialog (ctx.ui.dialog) by keyboard and gamepad, for the size of a text field in a
// window of another shape than the game, and for the "turn your phone" line of a wide game on an upright phone.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: {
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
    ask: { kind: 'button', label: 'Ask', keys: ['KeyQ'] },
  },
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      enter(ctx) {
        ctx.ui.text({ anchor: 'center', dy: 60, text: 'Esc pauses, Q asks', size: 26, color: '#ffffff' });
        ctx.ui.input({ anchor: 'bottom', dy: 30, width: 360, placeholder: 'a field' });
      },
      update(ctx) {
        // Where a press arrives, for checks that tap a known place of the window.
        if (ctx.input.pointer.pressed) say('press', { x: Math.round(ctx.input.pointer.x), y: Math.round(ctx.input.pointer.y) });
        if (ctx.input.pressed('jump')) say('jump', {});
        if (ctx.input.pressed('pause')) {
          say('open', { which: 'pause' });
          void ctx.ui.dialog({ title: 'Paused', buttons: ['Resume', 'Restart', 'Quit'], back: 0 }).then((i) => say('picked', { which: 'pause', i }));
        }
        // No `back`: Escape must leave this one open.
        if (ctx.input.pressed('ask')) {
          say('open', { which: 'ask' });
          void ctx.ui.dialog({ title: 'Start again?', text: 'Your score is lost.', buttons: ['Yes', 'No'] }).then((i) => say('picked', { which: 'ask', i }));
        }
      },
    },
  },
});

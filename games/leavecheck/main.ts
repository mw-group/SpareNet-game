// Check game for the "may the player leave now" signal the phone app listens to: yes on the title screen and
// while paused, no in the middle of play. Its first scene is an opening, so the title scene is named.

import { defineGame } from '../../engine/api/core';

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: {},
  actions: {
    go: { kind: 'button', label: 'Go', keys: ['Enter'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'opening',
  title: 'title',
  scenes: {
    opening: {
      controls: 'none',
      enter(ctx) { ctx.ui.text({ anchor: 'center', text: 'Opening. Enter goes on.', size: 26, color: '#ffffff' }); },
      update(ctx) { if (ctx.input.pressed('go')) ctx.goto('title'); },
    },
    title: {
      controls: 'none',
      enter(ctx) { ctx.ui.text({ anchor: 'center', text: 'Title. Enter plays.', size: 26, color: '#ffffff' }); },
      update(ctx) { if (ctx.input.pressed('go')) ctx.goto('play'); },
    },
    play: {
      controls: 'none',
      enter(ctx) { ctx.ui.text({ anchor: 'center', text: 'Playing. Esc pauses, Enter goes to the title.', size: 22, color: '#ffffff' }); },
      update(ctx) {
        if (ctx.input.pressed('pause')) void ctx.ui.dialog({ title: 'Paused', buttons: ['Resume'], back: 0 });
        else if (ctx.input.pressed('go')) ctx.goto('title');
      },
    },
  },
});

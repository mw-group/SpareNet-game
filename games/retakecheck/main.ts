// Check game for taking the mouse back by itself: a menu the game draws (Esc or P opens and closes it, a click
// on it is "Continue"), and the built-in dialog (D). While neither is open the mouse should be caught again at
// the first chance the browser gives: at once where it allows that, else at the next key or click.

import { defineGame } from '../../engine/api/core';

let open = false, was = false, asking = false, taps = 0;
let text: { setText(t: string): void } | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    menu: { kind: 'button', label: 'Menu', keys: ['Escape', 'KeyP'] },
    ask: { kind: 'button', label: 'Ask', keys: ['KeyD'] },
    tap: { kind: 'button', label: 'Tap', keys: ['Mouse0'] },
  },
  start: 'look',
  scenes: {
    look: {
      enter(ctx) {
        open = false; was = false; asking = false; taps = 0;
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#22303f' } });
        text = ctx.world.spawn({ x: 0, y: 0, text: { text: '', size: 30, color: '#ffffff' } });
        ctx.input.capture(true);
      },
      update(ctx) {
        const set = (on: boolean) => { open = on; ctx.input.capture(!on); ctx.platform.event(on ? 'opened' : 'closed'); };
        // Esc on a caught mouse reaches the browser only: the mouse coming free is what opens the menu then.
        if (asking) { /* the dialog freed the mouse, not the player */ }
        else if (was && !ctx.input.captured && !open) set(true);
        else if (ctx.input.pressed('menu')) set(!open);
        else if (open && ctx.input.pressed('tap')) { taps++; set(false); }
        else if (!open && ctx.input.pressed('ask')) { asking = true; void ctx.ui.dialog({ title: 'Paused', buttons: ['Resume', 'Quit'], back: 0 }).then((i) => { asking = false; was = false; ctx.platform.event('picked', { i }); }); }
        was = ctx.input.captured;
        text?.setText(`${open ? 'MENU (Esc, P or click)' : 'playing'}   ${ctx.input.captured ? 'mouse caught' : 'mouse free'}   taps ${taps}`);
        (globalThis as { __retake?: unknown }).__retake = { open, taps };
      },
    },
  },
});

// Check game for `screen.fill`: an upright game whose picture reaches the edges of a longer or wider screen.
// It draws its own background over all that is seen, hangs one text on every edge and says where presses arrive.

import { defineGame, type Actor } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

let back: Actor | null = null;
let was = '';

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait', fill: true },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] },
    ask: { kind: 'button', label: 'Ask', keys: ['KeyQ'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx) {
        was = '';
        // The background: far larger than any screen, so it covers whatever is seen.
        back = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3000, height: 3000, color: '#1d5c3a' }, layer: -10 });
        // The design screen, so that a picture shows where it ends.
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 540, height: 960, color: '#24406e' }, layer: -5 });
        ctx.ui.text({ anchor: 'top', dy: -8, text: 'TOP', size: 28, color: '#ffffff' });
        ctx.ui.text({ anchor: 'bottom', dy: 8, text: 'BOTTOM', size: 28, color: '#ffffff' });
        ctx.ui.text({ anchor: 'left', dx: 8, text: 'L', size: 28, color: '#ffffff' });
        ctx.ui.text({ anchor: 'right', dx: -8, text: 'R', size: 28, color: '#ffffff' });
        ctx.ui.button({ anchor: 'top-right', dx: -8, dy: -8, label: 'Tap', onTap: () => say('tap', {}) });
      },
      update(ctx) {
        const f = ctx.screen.full, s = ctx.screen.safe;
        const now = [f.width, f.height, s.top, s.right, s.bottom, s.left].map((v) => Math.round(v)).join(',');
        if (now !== was) { was = now; say('seen', { w: Math.round(f.width), h: Math.round(f.height), top: Math.round(s.top), right: Math.round(s.right), bottom: Math.round(s.bottom), left: Math.round(s.left) }); }
        if (ctx.input.pointer.pressed) say('press', { x: Math.round(ctx.input.pointer.x), y: Math.round(ctx.input.pointer.y) });
        if (ctx.input.pressed('jump')) say('jump', {});
        if (ctx.input.pressed('ask')) void ctx.ui.dialog({ title: 'A dialog', buttons: ['Close'], back: 0 });
        void back;
      },
    },
  },
});

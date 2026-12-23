// Check game for the drawing module: the left board is drawn on with the mouse or a finger, the right
// board shows the same strokes as another player would get them (finished ones by add, the one in
// progress by preview). Key U takes the newest stroke away on both, key C clears both.

import { defineGame } from '../../engine/api/core';
import { sketch, type Sketch, type Stroke } from '../../engine/api/sketch';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
let mine: Sketch | null = null, theirs: Sketch | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: { undo: { kind: 'button', label: 'Undo', keys: ['KeyU'] }, clear: { kind: 'button', label: 'Clear', keys: ['KeyC'] } },
  start: 'draw',
  scenes: {
    draw: {
      controls: 'none',
      enter(ctx) {
        mine = sketch(ctx, { x: -240, y: 0, width: 440, height: 400, paper: '#fffdf5' });
        theirs = sketch(ctx, { x: 240, y: 0, width: 440, height: 400, paper: '#eef4ff' });
        mine.pen = { color: '#203040', width: 6 };
        mine.onStroke((s) => {
          // As it would travel: turned into text and back.
          const wire = JSON.stringify(s);
          theirs!.preview(0, null);
          theirs!.add(JSON.parse(wire) as Stroke);
          say('stroke', { points: s.p.length / 2, bytes: wire.length, kept: mine!.strokes.length });
          mine!.pen = { color: ['#d03030', '#2060d0', '#208040'][mine!.strokes.length % 3], width: 4 + mine!.strokes.length * 3 };
        });
      },
      update(ctx) {
        if (!mine || !theirs) return;
        if (mine.live) theirs.preview(0, mine.live);
        if (ctx.input.pressed('undo')) { mine.undo(); theirs.undo(); say('undo', { kept: mine.strokes.length }); }
        if (ctx.input.pressed('clear')) { mine.clear(); theirs.clear(); say('clear', { kept: mine.strokes.length }); }
      },
    },
  },
});

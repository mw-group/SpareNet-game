// Check game for pictures made of pixels: `pixels` (a picture the game paints cell by cell) and `paint`
// (reading a loaded picture's pixels and making named pictures from pixels), and for ctx.platform.photo.

import { defineGame } from '../../engine/api/core';
import { pixels } from '../../engine/api/pixels';
import { paint, type PixelData } from '../../engine/api/paint';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

let held: { x: number; scale: number } | null = null;
const at = (p: PixelData, x: number, y: number): number[] => Array.from(p.data.slice((y * p.width + x) * 4, (y * p.width + x) * 4 + 4));
const flat = (width: number, height: number, c: number[]): PixelData => {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let i = 0; i < data.length; i += 4) data.set(c, i);
  return { width, height, data };
};

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: { images: { quad: 'quad.png' } },
  actions: {
    replace: { kind: 'button', label: 'Replace', keys: ['KeyR'] },
    drop: { kind: 'button', label: 'Drop', keys: ['KeyD'] },
    next: { kind: 'button', label: 'Next scene', keys: ['KeyN'] },
    move: { kind: 'button', label: 'Move', keys: ['KeyM'] },
    photo: { kind: 'button', label: 'Photo', keys: ['KeyP'] },
  },
  start: 'main',
  scenes: {
    main: {
      controls: 'none',
      enter(ctx) {
        // Left: four cells, two rows. Top row red, green; bottom row blue, see-through.
        const p = pixels(ctx, { x: -200, y: 0, width: 200, height: 100, cols: 2, rows: 2 });
        p.data.set([255, 0, 0, 255, 0, 255, 0, 255, 0, 0, 255, 255, 0, 0, 0, 0]);
        p.paint();
        held = p;
        // A second one above, smooth, 64 x 2, a ramp from black to white.
        const ramp = pixels(ctx, { x: -200, y: 120, width: 200, height: 20, cols: 64, rows: 1, smooth: true, layer: 2 });
        for (let i = 0; i < 64; i++) ramp.data.set([i * 4, i * 4, i * 4, 255], i * 4);
        ramp.paint();

        const tool = paint(ctx);
        const q = tool.read('quad');
        say('read', { width: q.width, height: q.height, tl: at(q, 2, 2), tr: at(q, q.width - 3, 2), bl: at(q, 2, q.height - 3), br: at(q, q.width - 3, q.height - 3) });
        const small = tool.read('quad', 2, 2);
        say('small', { width: small.width, height: small.height, tl: at(small, 0, 0), br: at(small, 1, 1) });
        // Right: the picture with red and blue swapped, shown at 120 x 120 whatever its pixel size.
        for (let i = 0; i < q.data.length; i += 4) { const r = q.data[i]; q.data[i] = q.data[i + 2]; q.data[i + 2] = r; }
        tool.write('made', q, { width: 120, height: 120 });
        ctx.world.spawn({ x: 200, y: 0, image: 'made' });
        const back = tool.read('made', 2, 2);
        say('made', { tl: at(back, 0, 0), bl: at(back, 0, 1) });
        say('ready', {});
      },
      update(ctx) {
        const tool = paint(ctx);
        if (ctx.input.pressed('replace')) { tool.write('made', flat(3, 5, [255, 0, 255, 255])); say('replaced', {}); }
        if (ctx.input.pressed('drop')) { tool.drop('made'); say('dropped', {}); }
        if (ctx.input.pressed('move')) { const p = held!; p.x = -150; p.scale = 0.5; say('moved', {}); }
        // The left picture only, as a file for the player.
        if (ctx.input.pressed('photo')) void ctx.platform.photo({ rect: { x: -300, y: -50, width: 200, height: 100 }, name: 'paint check' }).then((ok) => say('photo', { ok }));
        if (ctx.input.pressed('next')) ctx.goto('second');
      },
    },
    second: {
      controls: 'none',
      enter(ctx) {
        // The made picture is still there in another scene; the painted ones of the first scene are gone.
        ctx.world.spawn({ x: 0, y: 0, image: 'made', size: { width: 100, height: 100 } });
        say('second', {});
      },
    },
  },
});

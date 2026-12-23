// Check game for what a change of scene leaves behind. The same scene is entered again and again; each
// phase of 40 visits fills it with one kind of thing only. The test page adds up the bytes sent to the
// graphics card per frame: they must not grow from visit to visit within a phase.

import { defineGame } from '../../engine/api/core';
import { fx } from '../../engine/api/fx';
import { skin, SKINS } from '../../engine/api/skin';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));
const KINDS = ['skin with font', 'skin only', 'nothing'] as const;
const VISITS = 40;

export default defineGame({
  screen: { width: 640, height: 360, orientation: 'landscape' },
  assets: { images: { hero: 'img/hero.png' }, fonts: { sign: 'fonts/sign.ttf' } },
  actions: { move: { kind: 'stick', label: 'Move' }, a: { kind: 'button', label: 'A' }, b: { kind: 'button', label: 'B' } },
  start: 'again',
  scenes: {
    again: {
      controls: 'all',
      enter(ctx, data) {
        const n = (data as { n?: number } | undefined)?.n ?? 0;
        const kind: string | undefined = KINDS[Math.floor(n / VISITS)];
        if (!kind) { say('done', {}); return; }
        if (n % VISITS === 0 || n % VISITS === VISITS - 1) ctx.time.after(0.12, () => say('visit', { kind, visit: n % VISITS }));
        const look = kind.startsWith('skin') ? skin(ctx, kind === 'skin with font' ? { ...SKINS.candy, font: 'sign' } : SKINS.candy) : null;
        const sparks = kind === 'fx bursts' ? fx(ctx) : null;
        if (kind === 'skin with font' || kind === 'skin only') look!.panel({ x: 0, y: 0, width: 200, height: 100 });
        for (let i = 0; i < 24; i++) {
          const x = -280 + (i % 8) * 80, y = -100 + Math.floor(i / 8) * 100;
          if (kind === 'text actors') ctx.world.spawn({ x, y, text: { text: 'Word ' + i, size: 22, color: '#ffffff' } });
          if (kind === 'shape actors') ctx.world.spawn({ x, y, shape: { kind: 'rect', width: 50, height: 50, color: '#40a0ff' } });
          if (kind === 'image actors') ctx.world.spawn({ x, y, image: 'hero' });
          if (kind === 'ui texts') ctx.ui.text({ anchor: 'center', dx: x, dy: y, text: 'Label ' + i, size: 20, color: '#ffffff' });
          if (kind === 'skin buttons') look!.button({ x, y, width: 70, height: 40, label: 'Go ' + i, onTap: () => {} });
          if (kind === 'skin panels') look!.panel({ x, y, width: 70, height: 60 });
          if (kind === 'fx bursts') sparks!.burst('confetti', x, y);
          if (kind === 'ui buttons' || kind === 'skin and ui buttons') ctx.ui.button({ anchor: 'center', dx: x, dy: y, label: 'Go ' + i, onTap: () => {} });
        }
        ctx.time.after(0.2, () => ctx.goto('again', { n: n + 1 }));
      },
    },
  },
});

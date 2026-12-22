// Check game for the skin module and the text styles: the six ready-made style sets side by side
// (panel, three buttons, a bar, a title), one pressed and one disabled button, and a button that counts taps.
import { defineGame, type Ctx } from '../../engine/api/core';
import { skin, SKINS, type Button } from '../../engine/api/skin';

const NAMES = ['candy', 'wood', 'paper', 'night', 'neon', 'stone'] as const;
let taps = 0;
let counter: Button | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'lab',
  scenes: {
    lab: {
      controls: 'none',
      enter(ctx: Ctx) {
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#7c8aa8' } });
        taps = 0;
        NAMES.forEach((name, i) => {
          const s = skin(ctx, SKINS[name]);
          const x = -320 + (i % 3) * 320, y = 135 - Math.floor(i / 3) * 270;
          s.panel({ x, y, width: 290, height: 240 });
          ctx.world.spawn({ x, y: y + 88, layer: 100, text: { text: name, size: 30, bold: true, ...(SKINS[name].button?.text ?? {}), } });
          const kinds = Object.keys(SKINS[name].buttons ?? {});
          const b = s.button({ x: x - 70, y: y + 30, width: 126, height: 54, label: 'Play', onTap() { taps++; if (counter) counter.label = 'Taps ' + taps; ctx.platform.event('tap', { taps }); } });
          s.button({ x: x + 70, y: y + 30, width: 126, height: 54, label: 'Next', style: kinds[0], onTap() {} });
          const d = s.button({ x: x - 70, y: y - 36, width: 126, height: 54, label: 'Locked', style: kinds[1] ?? kinds[0], onTap() { taps += 100; } });
          d.disabled = true;
          s.button({ x: x + 70, y: y - 36, width: 126, height: 54, label: 'Menu', style: kinds[1] ?? kinds[0], onTap() { void ctx.ui.dialog({ title: 'Paused', text: 'Take a breath.', buttons: ['Resume', 'Restart', 'Quit'] }).then((n) => ctx.platform.event('chose', { n })); } });
          s.bar({ x, y: y - 92, width: 250, height: 24, value: 0.2 + i * 0.15 });
          if (i === 0) counter = b;
        });
        ctx.platform.event('ready');
      },
    },
  },
});

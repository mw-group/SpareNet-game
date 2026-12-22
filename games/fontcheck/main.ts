// Check game for cut fonts and text styles: three fonts cut by tools/fonts.mjs, shown plain, outlined,
// shadowed and with a two-colour gradient.
import { defineGame, type Ctx } from '../../engine/api/core';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: { fonts: { sign: 'fonts/sign.ttf', zh: 'fonts/zh.ttf', body: 'fonts/body.ttf', hand: { ja: 'fonts/hand.ttf', zh: 'fonts/hand.ttf', en: 'fonts/hand.ttf' } } },
  actions: {},
  start: 'lab',
  scenes: {
    lab: {
      controls: 'none',
      enter(ctx: Ctx) {
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#2b2f4a' } });
        ctx.world.spawn({ x: 0, y: 200, text: { text: 'きつねびの夜祭 Night 123', size: 56, font: 'sign', gradient: ['#fff6c8', '#ff9838'], outline: { color: '#5a1f0a', width: 5 }, shadow: { color: '#00000080', dy: -5 } } });
        ctx.world.spawn({ x: 0, y: 100, text: { text: '深夜屋台　开始游戏', size: 52, font: 'zh', color: '#ffffff', outline: { color: '#1f62ad', width: 4 } } });
        ctx.world.spawn({ x: 0, y: 10, text: { text: '第 3 关：把星星送回银河。', size: 34, font: 'body', color: '#e6e8ff', shadow: { color: '#0b0c20', dy: -3 } } });
        ctx.world.spawn({ x: 0, y: -70, text: { text: '手写体：你好，世界。こんにちは、せかい。Hello!', size: 30, font: 'hand', color: '#ffe9b8' } });
        ctx.world.spawn({ x: 0, y: -160, text: { text: 'S C O R E  98,760', size: 48, font: 'sign', gradient: ['#ffffff', '#7ad7ff'], spacing: 4, shadow: { color: '#1b5a9e', dy: -4 } } });
        ctx.platform.event('ready');
      },
    },
  },
});

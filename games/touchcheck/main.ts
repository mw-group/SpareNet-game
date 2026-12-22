// Check game for the skinned touch controls: the stick and the round buttons wear the scene's skin.
// The first scene has a skin, the second has none (plain grey controls again). Tap the top half to switch.

import { defineGame } from '../../engine/api/core';
import { SKINS, skin } from '../../engine/api/skin';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] },
    fire: { kind: 'button', label: 'Fire', keys: ['KeyZ'] },
  },
  start: 'dressed',
  scenes: {
    dressed: {
      enter(ctx) {
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#3b5a78' } });
        skin(ctx, {
          ...SKINS.candy,
          controls: {
            buttons: {
              jump: { label: { en: 'Jump', ja: 'ジャンプ', zh: '跳' } },
              fire: { color: '#ff7a59', color2: '#e0452c', label: { en: 'Fire', ja: 'うつ', zh: '开火' } },
            },
          },
        });
        ctx.world.spawn({ x: 0, y: 200, text: { text: 'with a skin', size: 30, color: '#ffffff' } });
      },
      update(ctx) {
        if (ctx.input.pressed('jump')) ctx.platform.event('jump');
        if (ctx.input.pointer.pressed && ctx.input.pointer.y > 0) ctx.goto('plain');
      },
    },
    plain: {
      enter(ctx) { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 960, height: 540, color: '#2a2d3a' } }); ctx.world.spawn({ x: 0, y: 200, text: { text: 'without a skin', size: 30, color: '#ffffff' } }); },
      update(ctx) {
        if (ctx.input.pressed('jump')) ctx.platform.event('jump');
        if (ctx.input.pointer.pressed && ctx.input.pointer.y > 0) ctx.goto('dressed');
      },
    },
  },
});

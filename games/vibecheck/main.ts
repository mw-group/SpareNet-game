// Check game for the player's settings of loudness and vibration: the key V asks for a medium shake, the key B
// for a heavy one. Whether anything is felt is decided by the platform's setting, not here.

import { defineGame } from '../../engine/api/core';

const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {
    shake: { kind: 'button', label: 'Shake', keys: ['KeyV'] },
    hard: { kind: 'button', label: 'Shake hard', keys: ['KeyB'] },
    prize: { kind: 'button', label: 'Reward', keys: ['KeyR'] },
  },
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      enter() { say('ready', {}); },
      update(ctx) {
        if (ctx.input.pressed('shake')) { ctx.input.vibrate('medium'); say('asked', { strength: 'medium' }); }
        // Advertising: with no provider a reward is refused, unless the page said that ads are off for this player.
        if (ctx.input.pressed('prize')) { const ready = ctx.platform.ads.rewardReady; void ctx.platform.ads.reward().then((got) => say('reward', { ready, got })); }
        if (ctx.input.pressed('hard')) { ctx.input.vibrate('heavy'); say('asked', { strength: 'heavy' }); }
      },
    },
  },
});

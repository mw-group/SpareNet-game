// Check game for advertising inside a game (ctx.platform.ads): a full-screen ad at a pause, then an ad
// for a reward. A counter runs on the game's clock, so the log shows that the game stood still meanwhile.

import { defineGame } from '../../engine/api/core';

// The game code knows no browser types, so the console is reached through the global object.
const say = (what: string, data: unknown): void => (globalThis as { console?: { log(line: string): void } }).console?.log('[check] ' + what + ' ' + JSON.stringify(data));

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'main',
  scenes: {
    main: {
      controls: 'none',
      async enter(ctx) {
        const line = ctx.ui.text({ anchor: 'center', text: 'playing', size: 28, color: '#ffffff', align: 'center' });
        let ticks = 0;
        ctx.time.every(0.1, () => { ticks++; });
        await ctx.time.wait(1.5);
        say('before break', { ticks, ready: ctx.platform.ads.rewardReady });
        await ctx.platform.ads.break();
        say('after break', { ticks });
        await ctx.time.wait(0.5);
        const got = await ctx.platform.ads.reward();
        say('after reward', { ticks, got });
        line.set(got ? 'reward' : 'no reward');
        // A strip below the picture, the same once more (asked only once), then away again.
        ctx.platform.ads.banner('bottom');
        ctx.platform.ads.banner('bottom');
        await ctx.time.wait(0.5);
        ctx.platform.ads.banner('none');
        say('after banner', { ticks });
      },
    },
  },
});

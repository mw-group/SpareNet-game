// Example: a minimal platformer written against the middle engine API only (core + platformer module).
// It exists to check that the API is sufficient and pleasant to write; it is not a real game.
import { defineGame, type Actor, type Ctx } from '../engine/api/core';
import { platformer } from '../engine/api/platformer';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: { hero: 'hero.png', coin: 'coin.png' },
    sounds: { jump: 'jump.wav', coin: 'coin.wav' },
  },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both', axes: 'horizontal' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space', 'KeyZ'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        const pf = platformer(ctx, { gravity: { x: 0, y: -1800 } });
        let score = 0;
        const label = ctx.ui.text({ anchor: 'top-left', dx: 16, dy: -16, text: '0', size: 32 });

        const map = pf.tilemap({
          tile: 48,
          rows: [
            '                    ',
            '      o   o         ',
            '     ####      o    ',
            '            ####    ',
            ' @                  ',
            '####################',
          ],
          legend: {
            '#': { shape: { kind: 'rect', width: 48, height: 48, color: '#3a3f55' }, tags: ['ground'], role: 'wall' },
            'o': { image: 'coin', tags: ['coin'], hit: true },
            '@': {
              image: 'hero',
              tags: ['hero'],
              hit: true,
              role: 'mover',
              update(self: Actor) {
                self.vx = ctx.input.stick('move').x * 260;
                if (ctx.input.pressed('jump') && map.mover('@')?.jump(720)) ctx.audio.play('jump');
                if (self.y < -ctx.screen.height) ctx.goto('over', { score });
              },
            },
          },
        });

        ctx.camera.follow(ctx.world.find('hero')[0] ?? null, { lerp: 0.15 });

        ctx.world.onHit('hero', 'coin', (_hero, coin) => {
          coin.kill();
          score += 10;
          label.set(String(score));
          ctx.audio.play('coin');
          if (ctx.world.find('coin').length === 0) ctx.goto('over', { score });
        });
      },
    },
    over: {
      async enter(ctx: Ctx, data) {
        const score = (data as { score: number }).score;
        const best = Math.max(score, ctx.save.get('best', 0));
        ctx.save.set('best', best);
        ctx.platform.rank.submit(score);
        ctx.platform.event('game_over', { score });
        await ctx.platform.ads.break();
        const pick = await ctx.ui.dialog({ title: `Score ${score}`, text: `Best ${best}`, buttons: ['Play again', 'Ranking'] });
        if (pick === 1) ctx.platform.rank.show();
        ctx.goto('play');
      },
    },
  },
});

// 示例：最小的平台跳跃游戏，只用中间引擎接口写成。
// 用来检查接口够不够用、好不好写，不是正式游戏。
import { defineGame, type Actor, type Ctx } from '../engine/api';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: { hero: 'hero.png', coin: 'coin.png' },
    sounds: { jump: 'jump.wav', coin: 'coin.wav' },
  },
  actions: {
    move: { kind: 'stick', label: '移动', keys: 'both', axes: 'horizontal' },
    jump: { kind: 'button', label: '跳', keys: ['Space', 'KeyZ'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        ctx.world.gravity = { x: 0, y: -1800 };
        let score = 0;
        const label = ctx.ui.text({ anchor: 'top-left', dx: 16, dy: -16, text: '0', size: 32 });

        ctx.world.tilemap({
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
            '#': { shape: { kind: 'rect', width: 48, height: 48, color: '#3a3f55' }, tags: ['ground'], body: { kind: 'solid', fixed: true } },
            'o': { image: 'coin', tags: ['coin'], body: { kind: 'sensor', fixed: true } },
            '@': {
              image: 'hero',
              tags: ['hero'],
              body: { kind: 'solid' },
              update(self: Actor) {
                self.vx = ctx.input.stick('move').x * 260;
                if (ctx.input.pressed('jump') && self.grounded) {
                  self.vy = 720;
                  ctx.audio.play('jump');
                }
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
        const pick = await ctx.ui.dialog({ title: `得分 ${score}`, text: `最高 ${best}`, buttons: ['再来一次', '排行榜'] });
        if (pick === 1) ctx.platform.rank.show();
        ctx.goto('play');
      },
    },
  },
});

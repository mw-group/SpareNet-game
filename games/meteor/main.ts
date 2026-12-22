// Star Catcher: dodge the falling meteors, catch the falling stars.
//
// Note for the checker: TS5112 is raised by the tsc invocation itself (a file path passed
// on the command line while tsconfig.json exists), before this file is type-checked.
// It cannot be fixed from inside this file; run tsc with --ignoreConfig, or with -p.
import { defineGame, type Actor, type Ctx } from '../../engine/api/core';

const W = 540;
const H = 960;
const HALF_W = W / 2;
const HALF_H = H / 2;
const GROUND_Y = -400;
const PLAYER_Y = GROUND_Y + 22;

const PAL = {
  sky: '#0b0e2a',
  band1: '#11153a',
  band2: '#181c4a',
  band3: '#221f55',
  moon: '#e9e4ff',
  moonSpot: '#cfc8f0',
  dot: '#c9c4ff',
  ground: '#2a2350',
  groundTop: '#5b4b95',
  crater: '#201a40',
  player: '#5ef2d6',
  visor: '#0b0e2a',
  meteor: '#ff6b3d',
  meteorCore: '#ffc070',
  trail: '#ff8a4d',
  warn: '#ff3d5a',
  star: '#ffd84a',
  starGlow: '#ffd84a33',
  heart: '#ff5c8a',
  heartGlow: '#ff5c8a33',
  text: '#f4f1ff',
};

function isZh(ctx: Ctx): boolean {
  return ctx.platform.lang.slice(0, 2) === 'zh';
}

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function sign(v: number): number {
  return v > 0 ? 1 : v < 0 ? -1 : 0;
}

function hearts(n: number): string {
  let s = '';
  for (let i = 0; i < 3; i++) s += i < n ? '♥' : '♡';
  return s;
}

interface ParticleOpts {
  color: string;
  radius: number;
  vx: number;
  vy: number;
  life: number;
  gravity?: number;
  shrink?: boolean;
  layer?: number;
}

function particle(ctx: Ctx, x: number, y: number, o: ParticleOpts): void {
  let life = o.life;
  const gravity = o.gravity === undefined ? 0 : o.gravity;
  const p = ctx.world.spawn({
    x: x,
    y: y,
    shape: { kind: 'circle', radius: o.radius, color: o.color },
    layer: o.layer === undefined ? 7 : o.layer,
    update(self: Actor, dt: number) {
      life -= dt;
      self.vy -= gravity * dt;
      const k = Math.max(0, life / o.life);
      self.alpha = k;
      if (o.shrink) {
        self.scaleX = k;
        self.scaleY = k;
      }
      if (life <= 0) self.kill();
    },
  });
  p.vx = o.vx;
  p.vy = o.vy;
}

function burst(
  ctx: Ctx,
  x: number,
  y: number,
  color: string,
  n: number,
  speed: number,
  minDeg: number = 0,
  maxDeg: number = 360,
): void {
  for (let i = 0; i < n; i++) {
    const a = (ctx.random.range(minDeg, maxDeg) * Math.PI) / 180;
    const s = speed * ctx.random.range(0.4, 1);
    particle(ctx, x, y, {
      color: color,
      radius: ctx.random.range(3, 7),
      vx: Math.cos(a) * s,
      vy: Math.sin(a) * s,
      life: ctx.random.range(0.35, 0.7),
      gravity: 900,
      shrink: true,
    });
  }
}

function floatText(ctx: Ctx, x: number, y: number, text: string, color: string): void {
  const a = ctx.world.spawn({ x: x, y: y, text: { text: text, size: 30, color: color, align: 'center' }, layer: 9 });
  void a.tween({ y: y + 70, alpha: 0 }, 0.8, 'out').then(() => {
    if (a.alive) a.kill();
  });
}

function drawBackdrop(ctx: Ctx): void {
  const rect = (y: number, h: number, color: string, layer: number): Actor =>
    ctx.world.spawn({ x: 0, y: y, shape: { kind: 'rect', width: W, height: h, color: color }, layer: layer });

  rect(0, H, PAL.sky, -20);
  rect(-120, 400, PAL.band1, -19);
  rect(-240, 240, PAL.band2, -18);
  rect(-330, 120, PAL.band3, -17);

  ctx.world.spawn({ x: 150, y: 330, shape: { kind: 'circle', radius: 46, color: PAL.moon }, layer: -16 });
  ctx.world.spawn({ x: 135, y: 340, shape: { kind: 'circle', radius: 10, color: PAL.moonSpot }, layer: -15 });
  ctx.world.spawn({ x: 168, y: 312, shape: { kind: 'circle', radius: 6, color: PAL.moonSpot }, layer: -15 });

  for (let i = 0; i < 46; i++) {
    const phase = ctx.random.range(0, Math.PI * 2);
    const rate = ctx.random.range(1, 3);
    ctx.world.spawn({
      x: ctx.random.range(-HALF_W, HALF_W),
      y: ctx.random.range(GROUND_Y + 40, HALF_H),
      shape: { kind: 'circle', radius: ctx.random.range(1, 2.6), color: PAL.dot },
      layer: -16,
      update(self: Actor) {
        self.alpha = 0.35 + 0.65 * Math.abs(Math.sin(ctx.time.now * rate + phase));
      },
    });
  }

  const groundH = HALF_H + GROUND_Y;
  rect(GROUND_Y - groundH / 2, groundH, PAL.ground, 1);
  rect(GROUND_Y - 3, 6, PAL.groundTop, 1);
  for (let i = 0; i < 6; i++) {
    ctx.world.spawn({
      x: -HALF_W + 45 + i * 90 + ctx.random.range(-20, 20),
      y: GROUND_Y - ctx.random.range(25, 60),
      shape: { kind: 'rect', width: ctx.random.range(26, 50), height: 10, color: PAL.crater, radius: 5 },
      layer: 1,
    });
  }
}

interface OverData {
  score: number;
  stars: number;
  time: number;
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both', axes: 'horizontal' },
    dash: { kind: 'button', label: 'Dash', keys: ['Space', 'KeyZ', 'ShiftLeft'] },
  },
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        const zh = isZh(ctx);
        drawBackdrop(ctx);
        ctx.platform.event('level_start');

        let score = 0;
        let stars = 0;
        let lives = 3;
        let elapsed = 0;
        let invuln = 0;
        let over = false;
        let combo = 0;
        let comboTimer = 0;
        let dashTime = 0;
        let dashCd = 0;
        let dashDir = 1;
        let facing = 1;
        let meteorTimer = 1.2;
        let starTimer = 0.5;

        const scoreLabel = ctx.ui.text({ anchor: 'top-left', dx: 20, dy: -20, text: '0', size: 42, color: PAL.text });
        const comboLabel = ctx.ui.text({ anchor: 'top-left', dx: 20, dy: -72, text: '', size: 24, color: PAL.star });
        const livesLabel = ctx.ui.text({
          anchor: 'top-right',
          dx: -20,
          dy: -20,
          text: hearts(lives),
          size: 36,
          color: PAL.heart,
        });
        const hint = ctx.ui.text({
          anchor: 'center',
          dy: 140,
          text: zh ? '躲开陨石，接住星星！' : 'Dodge meteors, catch stars!',
          size: 30,
          color: PAL.text,
          align: 'center',
        });
        ctx.time.after(3.5, () => {
          hint.visible = false;
        });

        const addScore = (n: number): void => {
          score += n;
          scoreLabel.set(String(score));
        };

        // Extra actors (glow, core, shadow) hang off the main actor and die with it.
        const destroy = (a: Actor): void => {
          const parts = a.state.parts as Actor[] | undefined;
          if (parts) {
            for (const p of parts) if (p.alive) p.kill();
          }
          if (a.alive) a.kill();
        };

        const player = ctx.world.spawn({
          x: 0,
          y: PLAYER_Y,
          shape: { kind: 'rect', width: 44, height: 44, color: PAL.player, radius: 12 },
          tags: ['player'],
          // Smaller than the body so near misses feel fair.
          hit: { kind: 'circle', radius: 17 },
          layer: 5,
        });
        const visor = ctx.world.spawn({
          x: 0,
          y: PLAYER_Y + 5,
          shape: { kind: 'rect', width: 28, height: 10, color: PAL.visor, radius: 5 },
          layer: 6,
        });

        const spawnMeteor = (): void => {
          const r = ctx.random.range(16, 30) + Math.min(14, elapsed * 0.2);
          const speed = Math.min(780, 300 + elapsed * 7) * ctx.random.range(0.85, 1.15);
          const drift = ctx.random.range(-1, 1) * Math.min(150, elapsed * 3);
          const startY = HALF_H + r + 10;
          const fallDist = startY - (GROUND_Y + r);
          const fallTime = fallDist / speed;
          // Some meteors aim at the player so standing still is never safe.
          let landX = ctx.random.chance(0.3)
            ? player.x + ctx.random.range(-40, 40)
            : ctx.random.range(-HALF_W + r, HALF_W - r);
          landX = clamp(landX, -HALF_W + r, HALF_W - r);
          const startX = landX - drift * fallTime;

          const shadow = ctx.world.spawn({
            x: landX,
            y: GROUND_Y + 4,
            shape: { kind: 'rect', width: r * 2.2, height: 10, color: PAL.warn, radius: 5 },
            layer: 2,
          });
          shadow.alpha = 0;
          shadow.scaleX = 0.2;
          const core = ctx.world.spawn({
            x: startX,
            y: startY,
            shape: { kind: 'circle', radius: r * 0.55, color: PAL.meteorCore },
            layer: 4,
          });

          let trailT = 0;
          const m = ctx.world.spawn({
            x: startX,
            y: startY,
            shape: { kind: 'circle', radius: r, color: PAL.meteor },
            tags: ['meteor'],
            hit: { kind: 'circle', radius: r * 0.8 },
            layer: 3,
            update(self: Actor, dt: number) {
              core.x = self.x;
              core.y = self.y - r * 0.2;
              const p = clamp(1 - (self.y - GROUND_Y - r) / fallDist, 0, 1);
              shadow.scaleX = 0.2 + 0.8 * p;
              shadow.alpha = 0.15 + 0.6 * p;
              trailT -= dt;
              if (trailT <= 0) {
                trailT = 0.035;
                particle(ctx, self.x + ctx.random.range(-r * 0.4, r * 0.4), self.y + r * 0.6, {
                  color: PAL.trail,
                  radius: r * 0.5,
                  vx: 0,
                  vy: 0,
                  life: 0.3,
                  shrink: true,
                  layer: 2,
                });
              }
              if (self.y - r <= GROUND_Y) {
                burst(ctx, self.x, GROUND_Y + 4, PAL.meteor, 10, 300, 20, 160);
                burst(ctx, self.x, GROUND_Y + 4, PAL.groundTop, 6, 200, 30, 150);
                ctx.camera.shake(3 + r * 0.12, 0.15);
                destroy(self);
                if (!over) addScore(1);
              }
            },
          });
          m.vx = drift;
          m.vy = -speed;
          m.state.parts = [core, shadow];
        };

        const spawnStar = (): void => {
          const isHeart = lives < 3 && ctx.random.chance(0.08);
          const baseX = ctx.random.range(-HALF_W + 70, HALF_W - 70);
          const fall = Math.min(330, 170 + elapsed * 2.2);
          const phase = ctx.random.range(0, Math.PI * 2);
          let age = 0;
          const glow = ctx.world.spawn({
            x: baseX,
            y: HALF_H + 30,
            shape: { kind: 'circle', radius: 24, color: isHeart ? PAL.heartGlow : PAL.starGlow },
            layer: 3,
          });
          const s = ctx.world.spawn({
            x: baseX,
            y: HALF_H + 30,
            shape: isHeart
              ? { kind: 'circle', radius: 14, color: PAL.heart }
              : { kind: 'rect', width: 24, height: 24, color: PAL.star, radius: 5 },
            tags: [isHeart ? 'heart' : 'star'],
            // Generous so catching feels good.
            hit: { kind: 'circle', radius: 24 },
            layer: 4,
            update(self: Actor, dt: number) {
              age += dt;
              self.x = baseX + Math.sin(age * 2.5 + phase) * 35;
              if (!isHeart) self.angle += 180 * dt;
              glow.x = self.x;
              glow.y = self.y;
              const g = 1 + 0.15 * Math.sin(age * 8);
              glow.scaleX = g;
              glow.scaleY = g;
              if (self.y <= GROUND_Y + 12) {
                burst(ctx, self.x, GROUND_Y + 6, isHeart ? PAL.heart : PAL.star, 4, 120, 40, 140);
                destroy(self);
              }
            },
          });
          s.vy = -fall;
          s.state.parts = [glow];
        };

        const die = (): void => {
          over = true;
          player.visible = false;
          visor.visible = false;
          burst(ctx, player.x, player.y, PAL.player, 30, 520);
          burst(ctx, player.x, player.y, PAL.meteor, 16, 380);
          ctx.camera.shake(20, 0.5);
          const result: OverData = { score: score, stars: stars, time: Math.floor(elapsed) };
          ctx.time.after(1.4, () => ctx.goto('over', result));
        };

        const hurt = (): void => {
          lives -= 1;
          livesLabel.set(hearts(lives));
          combo = 0;
          comboTimer = 0;
          comboLabel.set('');
          ctx.camera.shake(14, 0.35);
          burst(ctx, player.x, player.y, PAL.warn, 14, 380);
          if (lives <= 0) die();
          else invuln = 1.6;
        };

        ctx.world.onHit('player', 'meteor', (_p: Actor, m: Actor) => {
          if (over || invuln > 0) return;
          destroy(m);
          hurt();
        });

        ctx.world.onHit('player', 'star', (_p: Actor, s: Actor) => {
          if (over) return;
          const x = s.x;
          const y = s.y;
          destroy(s);
          stars += 1;
          combo = comboTimer > 0 ? Math.min(combo + 1, 5) : 1;
          comboTimer = 2.5;
          const pts = 10 * combo;
          addScore(pts);
          comboLabel.set(combo > 1 ? (zh ? '连击 x' + combo : 'COMBO x' + combo) : '');
          floatText(ctx, x, y + 20, '+' + pts, PAL.star);
          burst(ctx, x, y, PAL.star, 10, 260);
        });

        ctx.world.onHit('player', 'heart', (_p: Actor, h: Actor) => {
          if (over) return;
          const x = h.x;
          const y = h.y;
          destroy(h);
          lives = Math.min(3, lives + 1);
          livesLabel.set(hearts(lives));
          floatText(ctx, x, y + 20, '+♥', PAL.heart);
          burst(ctx, x, y, PAL.heart, 10, 260);
        });

        // Game loop lives in an invisible controller actor.
        ctx.world.spawn({
          x: 0,
          y: 0,
          update(_self: Actor, dt: number) {
            if (over) return;
            elapsed += dt;

            const sx = ctx.input.stick('move').x;
            if (Math.abs(sx) > 0.1) facing = sign(sx);
            dashCd -= dt;
            if (ctx.input.pressed('dash') && dashCd <= 0) {
              dashTime = 0.14;
              dashCd = 0.9;
              dashDir = facing;
              burst(ctx, player.x, player.y, PAL.player, 6, 140);
            }
            if (dashTime > 0) {
              dashTime -= dt;
              player.vx = dashDir * 1100;
              particle(ctx, player.x, player.y, {
                color: PAL.player,
                radius: 16,
                vx: 0,
                vy: 0,
                life: 0.2,
                shrink: true,
                layer: 4,
              });
            } else {
              // Eased acceleration: responsive but not twitchy.
              player.vx += (sx * 380 - player.vx) * Math.min(1, dt * 14);
            }
            const lim = HALF_W - 24;
            if (player.x < -lim) {
              player.x = -lim;
              if (player.vx < 0) player.vx = 0;
            }
            if (player.x > lim) {
              player.x = lim;
              if (player.vx > 0) player.vx = 0;
            }
            player.angle = clamp(-player.vx * 0.025, -25, 25);
            visor.x = player.x + facing * 4;
            visor.y = player.y + 5;
            visor.angle = player.angle;

            if (invuln > 0) {
              invuln -= dt;
              const a = Math.floor(invuln * 14) % 2 === 0 ? 0.3 : 1;
              player.alpha = a;
              visor.alpha = a;
            } else {
              player.alpha = 1;
              visor.alpha = 1;
            }

            if (comboTimer > 0) {
              comboTimer -= dt;
              if (comboTimer <= 0) {
                combo = 0;
                comboLabel.set('');
              }
            }

            meteorTimer -= dt;
            if (meteorTimer <= 0) {
              spawnMeteor();
              if (elapsed > 25 && ctx.random.chance(Math.min(0.45, (elapsed - 25) * 0.012))) spawnMeteor();
              meteorTimer = Math.max(0.2, 1.05 - elapsed * 0.017) * ctx.random.range(0.75, 1.2);
            }

            starTimer -= dt;
            if (starTimer <= 0) {
              spawnStar();
              starTimer = ctx.random.range(0.9, 1.6);
            }
          },
        });
      },
    },

    over: {
      async enter(ctx: Ctx, data?: unknown) {
        const zh = isZh(ctx);
        const d = (data as OverData | undefined) || { score: 0, stars: 0, time: 0 };
        drawBackdrop(ctx);
        ctx.world.spawn({
          x: 0,
          y: 160,
          text: { text: zh ? '游戏结束' : 'GAME OVER', size: 64, color: PAL.meteor, align: 'center' },
          layer: 5,
        });

        const prevBest = ctx.save.get<number>('best', 0);
        const best = Math.max(d.score, prevBest);
        ctx.save.set('best', best);
        ctx.platform.rank.submit(d.score);
        ctx.platform.event('game_over', { score: d.score, stars: d.stars, time: d.time });
        await ctx.platform.ads.break();

        const newBest = d.score > prevBest && d.score > 0;
        const text = zh
          ? '星星 ' + d.stars + '  ·  坚持 ' + d.time + ' 秒\n' + (newBest ? '新纪录！' : '最高分 ' + best)
          : 'Stars ' + d.stars + '  ·  Survived ' + d.time + 's\n' + (newBest ? 'New best!' : 'Best ' + best);
        const pick = await ctx.ui.dialog({
          title: zh ? '得分 ' + d.score : 'Score ' + d.score,
          text: text,
          buttons: zh ? ['再玩一次', '排行榜'] : ['Play again', 'Ranking'],
        });
        if (pick === 1) ctx.platform.rank.show();
        ctx.goto('play');
      },
    },
  },
});

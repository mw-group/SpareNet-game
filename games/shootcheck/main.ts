// Check game for the shooter module. Not a real game: it fires fixed shots at fixed targets and
// reports what happened through platform events, so a build can be tested without a player.
import { defineGame, type Ctx } from '../../engine/api/core';
import { shooter } from '../../engine/api/shooter';

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: { fire: { kind: 'button', label: 'Fire', keys: ['Space'] } },
  start: 'play',
  scenes: {
    play: {
      enter(ctx: Ctx) {
        const sh = shooter(ctx);
        const box = (x: number, y: number, color: string, tags: string[]) =>
          ctx.world.spawn({ x, y, shape: { kind: 'rect', width: 40, height: 40, color }, tags });
        const dot = (color: string, tags: string[]) => ({ shape: { kind: 'circle' as const, radius: 6, color }, tags });

        // 1. A weapon held down: fire rate, damage, death.
        let shots = 0, hurts = 0, deaths = 0;
        const a = sh.target(box(200, 0, '#e05a5a', ['enemy']), { health: 3, hurtBy: ['shot'], onHurt: () => { hurts++; }, onDeath: () => { deaths++; } });
        const gun = sh.weapon({ cooldown: 0.2, speed: 600, ...dot('#ffd54a', ['shot']) });

        // 2. One piercing bullet against three targets in a row: it stops after the second.
        const row = [100, 160, 220].map((x) => sh.target(box(x, 200, '#5aa0e0', ['row']), { health: 1, hurtBy: ['pierce'] }));
        sh.fire({ x: -300, y: 200, angle: 0, speed: 800, pierce: 1, ...dot('#9be05a', ['pierce']) });

        // 3. Mercy time: five quick hits, only the first counts within a second.
        const m = sh.target(box(0, -200, '#c05ae0', ['mercy']), { health: 10, hurtBy: ['rapid'], mercy: 1 });
        for (let i = 0; i < 5; i++) ctx.time.after(i * 0.1, () => { sh.fire({ x: -100, y: -200, angle: 0, speed: 1000, ...dot('#ffffff', ['rapid']) }); });

        // 4. A homing bullet fired the wrong way still finds its target.
        const h = sh.target(box(300, -100, '#e0a05a', ['prey']), { health: 1, hurtBy: ['seek'] });
        sh.fire({ x: -400, y: -100, angle: 120, speed: 500, homing: { tag: 'prey', turn: 360 }, ...dot('#5ae0d0', ['seek']) });

        // 5. Spread and a lobbed shot; both leave the screen and must be cleaned up.
        const fan = sh.spread({ x: -440, y: 100, angle: 0, speed: 300, count: 5, arc: 60, ...dot('#888888', ['fan']) });
        const fanOk = fan.length === 5 && fan[0].vy < 0 && fan[4].vy > 0 && Math.abs(fan[2].vy) < 0.001;
        sh.fire({ x: -400, y: -100, angle: 45, speed: 400, gravity: { x: 0, y: -900 }, ...dot('#888888', ['lob']) });

        // 6. Waves.
        let spawned = 0;
        const waves = sh.waves([{ at: 0.5, count: 3, gap: 0.2, spawn: () => { spawned++; } }, { at: 1, spawn: () => { spawned++; } }]);
        let wavesAtOne = -1;
        ctx.time.after(0.45, () => { wavesAtOne = spawned; });

        let firing = true, shotsAtOne = -1, mercyAtOne = -1, peak = 0;
        ctx.world.spawn({ x: 0, y: 0, update() {
          if (firing && gun.trigger(-300, 0, 0)) shots++;
          peak = Math.max(peak, sh.bullets);
        } });
        ctx.time.after(1.0, () => { shotsAtOne = shots; mercyAtOne = m.health; });
        ctx.time.after(2.0, () => { firing = false; });
        ctx.time.after(7.0, () => {
          ctx.platform.event('check', {
            shotsAtOne, hurts, deaths, enemyAlive: a.alive, row: row.map((t) => t.alive), mercyAtOne, mercyEnd: m.health,
            homingKilled: !h.alive, fanOk, spawned, wavesAtOne, wavesDone: waves.done, peak, bulletsLeft: sh.bullets,
            targetOf: sh.targetOf(m.actor) === m,
          });
        });
        ctx.ui.text({ anchor: 'top', dy: -20, text: 'shooter check', size: 24 });
      },
    },
  },
});

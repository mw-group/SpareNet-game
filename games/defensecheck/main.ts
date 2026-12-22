// Check game for the defence module. Not a real game: one road with a corner, three towers of different kinds
// and a fixed set of walkers, with every result reported through platform events so a build can be tested by a script.
import { defineGame, type Ctx } from '../../engine/api/core';
import { defense, type Defense, type Tower, type Walker } from '../../engine/api/defense';

let d: Defense | null = null;
let towers: Tower[] = [];
let clock = 0, sent = 0, leaks = 0, kills = 0, told = false, slowSeen = 1;
let probe: Walker | null = null;
const killers: string[] = [];

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'play',
  scenes: {
    play: {
      controls: 'none',
      enter(ctx: Ctx) {
        clock = 0; sent = 0; leaks = 0; kills = 0; told = false; killers.length = 0; slowSeen = 1;
        d = defense(ctx, {
          onLeak() { leaks++; },
          onKill(w, by) { kills++; killers.push(by ? String(towers.indexOf(by)) : 'game'); void w; },
        });
        d.road('main', [{ x: -440, y: 150 }, { x: 0, y: 150 }, { x: 0, y: -150 }, { x: 440, y: -150 }]);
        for (let i = 0; i <= 10; i++) {
          const p = d.pointAt('main', (d.length('main') * i) / 10);
          ctx.world.spawn({ x: p.x, y: p.y, shape: { kind: 'circle', radius: 6, color: '#3a4060' }, layer: -1 });
        }
        towers = [
          // 0: instant hits, picks the first walker.
          d.tower({ x: -220, y: 60, shape: { kind: 'rect', width: 36, height: 36, color: '#4f8bff' }, range: 140, cooldown: 0.4, damage: 2, face: true }),
          // 1: flying shots with splash and slow.
          d.tower({ x: 90, y: 0, shape: { kind: 'rect', width: 36, height: 36, color: '#ffb02e' }, range: 170, cooldown: 0.5, damage: 6, splash: 60, slow: { factor: 0.5, seconds: 1 },
            shot: { shape: { kind: 'circle', radius: 6, color: '#ffe08a' }, speed: 500 } }),
          // 2: out of reach of the road, must never fire.
          d.tower({ x: -400, y: -220, shape: { kind: 'rect', width: 36, height: 36, color: '#8a8f9c' }, range: 60, cooldown: 0.2, damage: 99 }),
        ];
        ctx.platform.event('ready', {
          length: d.length('main'), corner: d.pointAt('main', 440), onRoad: d.distanceToRoad(0, 0), offRoad: d.distanceToRoad(200, 150),
        });
      },
      update(ctx: Ctx, dt: number) {
        if (!d) return;
        clock += dt;
        // Six weak walkers, then one that is too strong for the towers and must leak.
        while (sent < 6 && clock >= sent * 0.5) {
          const w = d.send({ road: 'main', x: 0, y: 0, speed: 160, health: 12, shape: { kind: 'circle', radius: 14, color: '#e0506a' }, data: sent });
          void w;
          sent++;
        }
        if (sent === 6 && clock >= 3.5) {
          probe = d.send({ road: 'main', x: 0, y: 0, speed: 260, health: 5000, shape: { kind: 'circle', radius: 20, color: '#ffffff' }, face: true });
          sent++;
        }
        if (probe && probe.alive && dt > 0) {
          // Measured from outside: how far the probe really moved this frame against its full speed.
          const before = probe.walked;
          ctx.time.after(0, () => { if (probe && probe.alive && dt > 0) slowSeen = Math.min(slowSeen, (probe.walked - before) / (260 * dt)); });
        }
        if (!told && sent === 7 && d.walkers.length === 0 && clock > 4) {
          told = true;
          ctx.platform.event('result', {
            kills, leaks, killers, slowSeen: Math.round(slowSeen * 100) / 100,
            shots: towers.map((t) => t.shots), towerKills: towers.map((t) => t.kills), left: d.walkers.length,
          });
        }
      },
    },
  },
});

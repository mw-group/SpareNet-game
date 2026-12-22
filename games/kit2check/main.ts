// Check game for the second batch of the general layer: a guard that walks a beat, one that chases,
// path finding around a wall, a hanging bridge and a car. Measured and reported through platform events.
import { defineGame, type Actor, type Ctx } from '../../engine/api/core';
import { kit, type Car, type Kit, type Walker } from '../../engine/api/kit';
import type { Body } from '../../engine/api/physics';

interface Lab {
  k: Kit; t: number; step: number;
  guard: Walker; minX: number; maxX: number; turns: number; lastDir: number; lastX: number;
  hunter: Walker; target: Actor; seen: number; lost: number; hunterNear: number; stateWhileSeen: string;
  planks: Body[]; load: Body;
  car: Car; carStart: number;
  path: { points: number; throughGap: boolean; allFree: boolean; wallFree: boolean; none: boolean };
}
let lab: Lab | null = null;

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {},
  actions: {},
  start: 'lab',
  scenes: {
    lab: {
      controls: 'none',
      enter(ctx: Ctx) {
        const k = kit(ctx, { gravity: { x: 0, y: -1500 } });
        const p = k.physics;
        const rect = (x: number, y: number, w: number, h: number, color: string) => ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color } });
        p.body(rect(0, -250, 960, 20, '#55607a'), { kind: 'fixed', friction: 0.8 });

        p.body(rect(-300, -100, 300, 20, '#55607a'), { kind: 'fixed' });
        const guard = k.patrol(k.character(rect(-300, -65, 30, 40, '#ff8a3d'), { speed: 120 }));

        const target = ctx.world.spawn({ x: 120, y: -220, shape: { kind: 'circle', radius: 10, color: '#ffffff' } });
        const L = {} as Lab;
        const hunter = k.patrol(k.character(rect(380, -215, 30, 50, '#e0506a'), { speed: 160 }), { chase: target, sight: 320, forget: 0.8, onSee() { L.seen++; }, onLose() { L.lost++; } });

        const planks = k.bridge({ x: -460, y: 150 }, { x: -260, y: 150 }, { planks: 8, color: '#b5762a' });
        const load = p.body(rect(-360, 230, 30, 30, '#ffd54a'), { density: 3, friction: 0.8 });

        const car = k.car(-120, -215, { width: 80, height: 24, wheel: 12, color: '#4f8bff', wheelColor: '#20242e' });

        p.body(rect(300, 130, 20, 160, '#55607a'), { kind: 'fixed' });
        const map = k.paths({ x: 150, y: 50, width: 300, height: 200 }, 20);
        const way = map.find({ x: 170, y: 70 }, { x: 430, y: 70 });
        const path = {
          points: way?.length ?? 0, throughGap: !!way?.some((q) => q.y > 210 && Math.abs(q.x - 300) < 30), allFree: !!way?.every((q) => map.free(q.x, q.y)),
          wallFree: map.free(300, 100), none: map.find({ x: 170, y: 70 }, { x: 300, y: 100 }) === null,
        };
        for (const q of way ?? []) ctx.world.spawn({ x: q.x, y: q.y, shape: { kind: 'circle', radius: 3, color: '#9cff8a' } });

        Object.assign(L, { k, t: 0, step: 0, guard, minX: 999, maxX: -999, turns: 0, lastDir: 0, lastX: -300, hunter, target, seen: 0, lost: 0, hunterNear: 999, stateWhileSeen: '', planks, load, car, carStart: car.body.actor.x, path });
        lab = L;
        ctx.platform.event('ready', {});
      },
      update(ctx: Ctx, dt: number) {
        const L = lab;
        if (!L) return;
        L.t += dt;
        const gx = L.guard.character.actor.x;
        L.minX = Math.min(L.minX, gx); L.maxX = Math.max(L.maxX, gx);
        const d = Math.sign(gx - L.lastX);
        if (d !== 0 && L.lastDir !== 0 && d !== L.lastDir) L.turns++;
        if (d !== 0) L.lastDir = d;
        L.lastX = gx;
        if (L.step === 0) { L.step = 1; L.car.drive(-1); }
        if (L.t >= 1.2 && L.t < 1.5) L.car.drive(0);
        if (L.step === 1 && L.t >= 2.2) {
          L.step = 2;
          L.hunterNear = Math.abs(L.hunter.character.actor.x - L.target.x); L.stateWhileSeen = L.hunter.state;
          L.target.x = -100; L.target.y = 900;
        }
        if (L.step === 2 && L.t >= 4.2) {
          L.step = 3;
          const mid = L.planks[3].actor;
          ctx.platform.event('result', {
            guardMin: L.minX, guardMax: L.maxX, guardTurns: L.turns, guardY: L.guard.character.actor.y,
            seen: L.seen, lost: L.lost, hunterNear: L.hunterNear, stateWhileSeen: L.stateWhileSeen, stateAfter: L.hunter.state,
            bridgeMidY: mid.y, bridgeEndY: L.planks[0].actor.y, loadY: L.load.actor.y, loadVy: L.load.vy,
            carMoved: L.car.body.actor.x - L.carStart, carY: L.car.body.actor.y,
            path: L.path,
          });
        }
      },
    },
  },
});

// Check game for the physics layer. Not a real game: nine small experiments side by side,
// measured and reported through platform events so a build can be tested by a script.
import { defineGame, type Actor, type Ctx } from '../../engine/api/core';
import { physics, type Body, type Physics } from '../../engine/api/physics';

interface Lab {
  p: Physics; t: number; told: number;
  free: Body; freeAt05: number | null;
  box: Body; boxTouch: { ny: number; other: string } | null;
  ball: Body; bounceUp: number;
  zone: Body; zoneIn: number; zoneOut: number; faller: Body;
  ghost: Body;
  lift: Actor; rider: Body;
  bob: Body; hung: Body;
  drift: Body; driftVx: number; pushed: number | null;
  freeWas: { x: number; y: number };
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
        const p = physics(ctx, { gravity: { x: 0, y: -1000 }, ignore: [['ghost', 'thin']] });
        const rect = (x: number, y: number, w: number, h: number, color: string) => ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color } });
        const ball = (x: number, y: number, r: number, color: string) => ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: r, color } });
        const floor = (x: number, w = 80) => p.body(rect(x, -200, w, 20, '#55607a'), { kind: 'fixed' });

        // A: free fall.
        const free = p.body(ball(-420, 200, 12, '#ffffff'));
        // B: a box lands and rests.
        const boxFloor = floor(-320);
        const box = p.body(rect(-320, 0, 40, 40, '#ffb02e'));
        // C: a bouncing ball.
        floor(-220);
        const bouncer = p.body(ball(-220, 0, 15, '#4fd0ff'), { bounce: 0.8 });
        // D: a trigger zone a ball falls through.
        floor(-120);
        const zone = p.body(rect(-120, 0, 60, 20, '#3a7a4a'), { kind: 'fixed', sensor: true });
        const faller = p.body(ball(-120, 100, 15, '#9cff8a'));
        // E: groups that ignore each other.
        floor(-20);
        p.body(rect(-20, 0, 60, 12, '#7a3a6a'), { kind: 'fixed', group: 'thin' });
        const ghost = p.body(ball(-20, 100, 15, '#ff8adf'), { group: 'ghost' });
        // F: a lift moved by game code carries a box.
        const lift = rect(100, -100, 120, 20, '#8a8f9c');
        p.body(lift, { kind: 'driven', friction: 1 });
        const rider = p.body(rect(100, -75, 30, 30, '#ffd54a'), { friction: 1 });
        // G: a pendulum pinned to the world.
        const bob = p.body(ball(300, 100, 14, '#ff5a5a'));
        p.pin(bob, null, { x: 240, y: 100 });
        // H: a ball on a rope.
        const hook = p.wall(400, 150, 10, 10);
        const hung = p.body(ball(400, 100, 14, '#c9a0ff'));
        p.rope(hook, hung, { length: 80 });
        // I: no gravity, steady push.
        const drift = p.body(ball(0, 220, 10, '#ffffff'), { gravity: 0 });

        lab = { p, t: 0, told: 0, free, freeAt05: null, box, boxTouch: null, ball: bouncer, bounceUp: 0, zone, zoneIn: 0, zoneOut: 0, faller, ghost, lift, rider, bob, hung, drift, driftVx: 0, pushed: null, freeWas: { x: 0, y: 0 } };
        const L = lab;
        box.onTouch((other, touch) => { if (!L.boxTouch) L.boxTouch = { ny: touch.ny, other: other === boxFloor ? 'floor' : 'other' }; });
        zone.onTouch(() => { L.zoneIn++; });
        zone.onLeave(() => { L.zoneOut++; });
        ctx.platform.event('ready', { mass: box.mass > 0, fixedMass: boxFloor.mass });
      },
      update(ctx: Ctx, dt: number) {
        const L = lab;
        if (!L) return;
        L.t += dt;
        if (L.freeAt05 === null && L.t >= 0.5) { L.freeAt05 = L.free.actor.y; L.told = L.t; }
        L.bounceUp = Math.max(L.bounceUp, L.ball.vy);
        if (L.t <= 2) L.lift.x += 60 * dt;
        if (L.t <= 1) L.drift.accelerate(100, 0);
        else if (L.pushed === null) { L.driftVx = L.drift.vx; L.drift.push(0, -50); L.pushed = L.drift.vy; }
        if (L.t >= 2.2 && L.told > 0 && L.told < 10) {
          const ray = L.p.ray({ x: -320, y: 100 }, { x: -320, y: -260 });
          L.freeWas = { x: L.free.actor.x, y: L.free.actor.y };
          L.free.actor.kill();
          ctx.platform.event('result', {
            fallAt: L.told, fallY: L.freeAt05,
            boxY: L.box.actor.y, boxVy: L.box.vy, boxTouch: L.boxTouch, boxTouching: L.box.touching.length,
            bounceUp: L.bounceUp,
            zoneIn: L.zoneIn, zoneOut: L.zoneOut, fallerY: L.faller.actor.y,
            ghostY: L.ghost.actor.y,
            liftX: L.lift.x, riderX: L.rider.actor.x, riderY: L.rider.actor.y,
            bobArm: Math.hypot(L.bob.actor.x - 240, L.bob.actor.y - 100), bobY: L.bob.actor.y,
            rope: Math.hypot(L.hung.actor.x - 400, L.hung.actor.y - 150),
            driftVx: L.driftVx, pushed: L.pushed, driftY: L.drift.actor.y,
            ray: ray && { box: ray.body === L.box, y: ray.y, ny: ray.ny, distance: ray.distance },
            atBox: L.p.at(L.box.actor.x, L.box.actor.y).includes(L.box), inRect: L.p.inRect({ x: -360, y: -260, width: 80, height: 120 }).length,
          });
          L.told = 10;
          // A teleport: game code moves the actor, the body must follow and fall again from there.
          L.box.actor.y = 100;
        } else if (L.told === 10) {
          L.told = 11;
          ctx.platform.event('late', { boxY: L.box.actor.y, freeBody: L.p.bodyOf(L.free.actor) === null, bodiesAtFree: L.p.at(L.freeWas.x, L.freeWas.y).length });
        }
      },
    },
  },
});

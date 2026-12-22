// Check game for the 3D physics layer. Not a real game: a ball, a stack of boxes, a trigger, a character
// driven by a script and a camera that follows it, measured and reported through platform events.
import { defineGame, type Ctx } from '../../engine/api/core';
import { physics3d, type Body3D, type Character3D, type Physics3D } from '../../engine/api/physics3d';
import { stage3d, type Stage3D } from '../../engine/api/stage3d';

interface Lab {
  stage: Stage3D; p: Physics3D; t: number; step: number;
  ball: Body3D; ballAt05: number | null; ballT: number; ballTouch: { ny: number } | null; bounce: number;
  box: Body3D; top: Body3D;
  zoneIn: number; zoneOut: number;
  hero: Character3D; walkVz: number; grounded: boolean; startY: number; topY: number; jumped: boolean; turned: number;
  blastHit: number; pushedVx: number; floater: Body3D;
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
        const stage = stage3d(ctx, { sky: { top: '#16204a', horizon: '#7fb2e5', bottom: '#2a3a2a' } });
        const p = physics3d(ctx, stage, { gravity: 20 });
        stage.model('ground', [{ kind: 'box', size: [40, 0.2, 40], color: '#3d7a5a' }]);
        stage.model('crate', [{ kind: 'box', size: [1, 1, 1], color: '#d9a441', bevel: 0.08 }]);
        stage.model('ball', [{ kind: 'sphere', radius: 0.5, color: '#ff5a5a' }]);
        stage.model('hero', [{ kind: 'cylinder', radius: 0.4, height: 1.8, color: '#4f8bff', at: [0, 0.9, 0] }, { kind: 'box', size: [0.3, 0.3, 0.5], color: '#ffffff', at: [0, 1.4, 0.4] }]);
        stage.add('ground', { y: -0.1 });
        p.floor(0);

        const ball = p.body(stage.add('ball', { x: -6, y: 8, z: 6 }), { shape: { kind: 'sphere', radius: 0.5 }, bounce: 0.6 });
        const box = p.body(stage.add('crate', { x: -2, y: 0.5, z: 6 }), { shape: { kind: 'box', size: [1, 1, 1] } });
        const top = p.body(stage.add('crate', { x: -2, y: 3, z: 6 }), { shape: { kind: 'box', size: [1, 1, 1] } });
        const floater = p.body(stage.add('ball', { x: 5, y: 3, z: 3 }), { shape: { kind: 'sphere', radius: 0.5 }, gravity: 0 });
        const hero = p.character(stage.add('hero', { x: 3, y: 0, z: 0 }), { speed: 4, jump: 2 });
        p.follow(hero.thing, { distance: 9, height: 5 });
        const zone = p.block({ x: 3, y: 1, z: 4 }, [2, 2, 1], { sensor: true });

        const L: Lab = { stage, p, t: 0, step: 0, ball, ballAt05: null, ballT: 0, ballTouch: null, bounce: 0, box, top, zoneIn: 0, zoneOut: 0, hero, walkVz: 0, grounded: false, startY: 0, topY: -99, jumped: false, turned: 0, blastHit: 0, pushedVx: 0, floater };
        lab = L;
        ball.onTouch((_o, touch) => { if (!L.ballTouch) L.ballTouch = { ny: touch.ny }; });
        zone.onTouch((o) => { if (o === hero.body) L.zoneIn++; });
        zone.onLeave((o) => { if (o === hero.body) L.zoneOut++; });
        ctx.ui.text({ anchor: 'top', dy: -24, text: '3D PHYSICS', size: 28, color: '#ffffff' });
        ctx.platform.event('ready', {});
      },
      update(ctx: Ctx, dt: number) {
        const L = lab;
        if (!L) return;
        L.t += dt;
        const { hero } = L;
        if (L.ballAt05 === null && L.t >= 0.5) { L.ballAt05 = L.ball.thing.y; L.ballT = L.t; }
        L.bounce = Math.max(L.bounce, L.ball.vy);
        if (L.t < 1.8) hero.move(0, 1);
        else if (L.t < 2.6) hero.move(1, 0);
        if (L.step === 0 && L.t >= 0.8) { L.step = 1; L.walkVz = hero.body.vz; L.grounded = hero.grounded; L.startY = hero.thing.y; L.jumped = hero.jump(); }
        if (L.step >= 1) L.topY = Math.max(L.topY, hero.thing.y);
        if (L.step === 1 && L.t >= 2.4) { L.step = 2; L.turned = hero.thing.ry; }
        if (L.step === 2 && L.t >= 2.8) {
          L.step = 3;
          L.blastHit = L.p.blast({ x: 4, y: 3, z: 3 }, 3, 6).filter((h) => h.body === L.floater).length;
          ctx.time.after(0.1, () => { L.pushedVx = L.floater.vx; });
        }
        if (L.step === 3 && L.t >= 3.2) {
          L.step = 4;
          const ray = L.p.ray({ x: -2, y: 10, z: 6 }, { x: -2, y: -1, z: 6 });
          const eye = L.stage.toScreen(hero.thing.x, hero.thing.y + 1, hero.thing.z);
          ctx.platform.event('result', {
            ballT: L.ballT, ballAt05: L.ballAt05, ballTouch: L.ballTouch, bounce: L.bounce,
            boxY: L.box.thing.y, topY: L.top.thing.y, topVy: L.top.vy,
            walkVz: L.walkVz, grounded: L.grounded, jumped: L.jumped, jumpHeight: L.topY - L.startY, heroX: hero.thing.x, heroZ: hero.thing.z, heroY: hero.thing.y, turned: L.turned,
            zoneIn: L.zoneIn, zoneOut: L.zoneOut,
            blastHit: L.blastHit, pushedVx: L.pushedVx, floaterY: L.floater.thing.y,
            ray: ray && { top: ray.body === L.top, y: ray.y, ny: ray.ny, distance: ray.distance },
            heroOnScreen: eye,
          });
        }
      },
    },
  },
});

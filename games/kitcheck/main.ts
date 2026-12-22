// Check game for the general layer. Not a real game: a character driven by a script, a coin, a zone, a lift,
// crates that break, a blast and a box to drag, measured and reported through platform events for a test script.
import { defineGame, type Ctx } from '../../engine/api/core';
import { kit, type Breakable, type Character, type Kit, type Platform } from '../../engine/api/kit';
import type { Body } from '../../engine/api/physics';

interface Lab {
  k: Kit; t: number; step: number;
  hero: Character; startY: number; topY: number; walkVx: number; walkGrounded: boolean; jumped: boolean; airJump: boolean; knockVx: number; stunned: boolean;
  coins: number; coinAlive: boolean; entered: number; left: number;
  npc: Character; lift: Platform; rideOk: boolean; rideDx: number;
  crate: Breakable; shotAlive: boolean | null; pieces: number;
  glass: Breakable;
  ball: Body; blastHit: number; ballVx: number;
  box: Body;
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
        const k = kit(ctx, { gravity: { x: 0, y: -1500 }, ignore: [['debris', 'debris'], ['debris', 'hero']] });
        const p = k.physics;
        const rect = (x: number, y: number, w: number, h: number, color: string) => ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color } });
        p.body(rect(0, -210, 960, 20, '#55607a'), { kind: 'fixed', friction: 0.6 });

        const hero = k.character(rect(-400, -175, 30, 50, '#4f8bff'), { speed: 200, jump: 120, body: { group: 'hero' } });
        const coin = ctx.world.spawn({ x: -300, y: -170, shape: { kind: 'circle', radius: 10, color: '#ffd54a' } });
        const L = {} as Lab;
        k.pickup(coin, { by: ['hero'], onTake() { L.coins++; } });
        k.zone({ x: -250, y: -200, width: 40, height: 100 }, { groups: ['hero'], onEnter() { L.entered++; }, onLeave() { L.left++; } });

        const lift = k.platform(rect(100, -100, 120, 16, '#8a8f9c'), { to: [{ x: 300, y: -100 }], speed: 100 });
        const npc = k.character(rect(100, -67, 30, 50, '#9cff8a'), { speed: 100 });

        const crate = k.breakable(rect(0, -180, 40, 40, '#b5762a'), { health: 5, pieces: { count: 6, color: '#b5762a' }, impact: { from: 2000 } });
        const glass = k.breakable(rect(400, -190, 50, 20, '#bfe9ff'), { health: 1, impact: { from: 300 }, body: { kind: 'fixed' } });
        p.body(ctx.world.spawn({ x: 400, y: 200, shape: { kind: 'circle', radius: 16, color: '#ffffff' } }), { density: 4 });

        const ball = p.body(ctx.world.spawn({ x: 230, y: -188, shape: { kind: 'circle', radius: 12, color: '#ff8adf' } }), { friction: 0.5 });

        p.body(rect(-420, 120, 100, 16, '#55607a'), { kind: 'fixed' });
        const box = p.body(rect(-420, 150, 40, 40, '#ff5a5a'), { group: 'toy' });
        k.drag({ groups: ['toy'], onRelease(b) { ctx.platform.event('released', { x: b.actor.x, y: b.actor.y }); } });

        Object.assign(L, {
          k, t: 0, step: 0, hero, startY: 0, topY: -999, walkVx: 0, walkGrounded: false, jumped: false, airJump: true, knockVx: 0, stunned: false,
          coins: 0, coinAlive: true, entered: 0, left: 0, npc, lift, rideOk: false, rideDx: 0, crate, shotAlive: null, pieces: 0, glass, ball, blastHit: 0, ballVx: 0, box,
        });
        lab = L;
        ctx.platform.event('ready', {});
        void coin;
      },
      update(ctx: Ctx, dt: number) {
        const L = lab;
        if (!L) return;
        L.t += dt;
        const { hero, k } = L;
        if (L.t < 1.2) hero.move(1);
        if (L.step === 0 && L.t >= 0.5) {
          L.step = 1;
          // An arrow without weight flies level into the crate.
          const shot = k.launch({ x: -80, y: -180, shape: { kind: 'rect', width: 16, height: 4, color: '#ffffff' }, vx: 700, vy: 0, body: { gravity: 0 }, onHit(other) { if (other === L.crate.body) L.crate.hurt(5); } });
          ctx.time.after(0.6, () => { L.shotAlive = shot.actor.alive; L.pieces = k.physics.inRect({ x: -200, y: -260, width: 400, height: 500 }).filter((b) => b.group === 'debris').length; });
        }
        if (L.step === 1 && L.t >= 1.0) { L.step = 2; L.walkVx = hero.body.vx; L.walkGrounded = hero.grounded; L.startY = hero.actor.y; }
        if (L.step === 2 && L.t >= 1.2) { L.step = 3; L.jumped = hero.jump(); }
        if (L.step >= 3) L.topY = Math.max(L.topY, hero.actor.y);
        if (L.step === 3 && L.t >= 1.45) { L.step = 4; L.airJump = hero.jump(); }
        if (L.step === 4 && L.t >= 1.5) {
          L.step = 5;
          L.rideDx = L.npc.actor.x - L.lift.body.actor.x; L.rideOk = L.npc.grounded && L.npc.ground === L.lift.body;
          const hit = k.blast(200, -200, 60, 800);
          L.blastHit = hit.length;
          ctx.time.after(0.05, () => { L.ballVx = L.ball.vx; });
        }
        if (L.step === 5 && L.t >= 2.1) { L.step = 6; hero.knock(300, 300, 0.4); ctx.time.after(0.1, () => { L.knockVx = hero.body.vx; L.stunned = hero.stunned; }); }
        if (L.step === 6 && L.t >= 2.6) {
          L.step = 7;
          ctx.platform.event('result', {
            walkVx: L.walkVx, walkGrounded: L.walkGrounded, jumped: L.jumped, jumpHeight: L.topY - L.startY, airJump: L.airJump,
            coins: L.coins, entered: L.entered, left: L.left,
            rideOk: L.rideOk, rideDx: L.rideDx, liftX: L.lift.body.actor.x,
            crateBroken: L.crate.broken, shotAlive: L.shotAlive, pieces: L.pieces,
            glassBroken: L.glass.broken,
            blastHit: L.blastHit, ballVx: L.ballVx,
            knockVx: L.knockVx, stunned: L.stunned, stunOver: !hero.stunned,
            boxX: L.box.actor.x, boxY: L.box.actor.y,
          });
        }
      },
    },
  },
});

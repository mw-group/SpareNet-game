// Check game for joints and stacks of the physics layer: a weld that must stay stiff and keep its angle,
// hinge limits counted for the first body from its starting pose, and piles that must stand still.
import { defineGame, type Ctx } from '../../engine/api/core';
import { physics, type Body } from '../../engine/api/physics';

interface Lab { t: number; done: boolean; a: Body; b: Body; right: Body; left: Body; tilted: Body; pile: Body[]; pileX: number; house: Body[]; houseAt: { x: number; y: number }[] }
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
        const p = physics(ctx, { gravity: { x: 0, y: -1500 } });
        const rect = (x: number, y: number, w: number, h: number, color: string, angle = 0) => { const made = ctx.world.spawn({ x, y, shape: { kind: 'rect', width: w, height: h, color } }); made.angle = angle; return made; };
        p.wall(0, -260, 960, 20, { friction: 0.6 });

        // Two boxes at different angles, glued, dropped on a corner.
        const a = p.body(rect(-400, 0, 50, 30, '#4f8bff'), { density: 1 });
        const b = p.body(rect(-340, 20, 30, 30, '#ffd54a', 40), { density: 4 });
        p.weld(a, b);

        // Bars on hinges: one falls clockwise to its lower limit, one counter-clockwise to its upper limit,
        // one starts tilted and may go 20 degrees further down.
        const right = p.body(rect(-200, 150, 100, 10, '#e0506a'), {});
        p.pin(right, null, { x: -250, y: 150 }, { min: -30, max: 10 });
        const left = p.body(rect(-40, 150, 100, 10, '#e0506a'), {});
        p.pin(left, null, { x: 10, y: 150 }, { min: -30, max: 10 });
        const tilted = p.body(rect(120, 150, 100, 10, '#e0506a', 45), {});
        p.pin(tilted, null, { x: 120 - 50 * Math.SQRT1_2, y: 150 - 50 * Math.SQRT1_2 }, { min: -20, max: 0 });

        const pile: Body[] = [];
        for (let i = 0; i < 10; i++) pile.push(p.body(rect(300, -230 + i * 40, 40, 40, i % 2 ? '#7ad3a8' : '#4fb58a'), {}));
        const house: Body[] = [];
        for (let s = 0; s < 4; s++) {
          const y = -250 + s * 90;
          house.push(p.body(rect(400, y + 40, 12, 80, '#b5762a'), {}), p.body(rect(460, y + 40, 12, 80, '#b5762a'), {}), p.body(rect(430, y + 85, 90, 10, '#8a5a20'), {}));
        }
        lab = { t: 0, done: false, a, b, right, left, tilted, pile, pileX: 300, house, houseAt: house.map((h) => ({ x: h.actor.x, y: h.actor.y })) };
        ctx.platform.event('ready', {});
      },
      update(ctx: Ctx, dt: number) {
        const L = lab;
        if (!L || L.done) return;
        L.t += dt;
        if (L.t < 12) return;
        L.done = true;
        const turn = (d: number) => ((d % 360) + 540) % 360 - 180;
        ctx.platform.event('result', {
          weldGap: Math.hypot(L.a.actor.x - L.b.actor.x, L.a.actor.y - L.b.actor.y), weldAngle: turn(L.b.actor.angle - L.a.actor.angle), weldY: L.a.actor.y,
          right: turn(L.right.actor.angle), left: turn(L.left.actor.angle), tilted: turn(L.tilted.actor.angle),
          pileDrift: Math.max(...L.pile.map((b) => Math.abs(b.actor.x - L.pileX))), pileTop: L.pile[9].actor.y, pileSpeed: Math.max(...L.pile.map((b) => Math.hypot(b.vx, b.vy))),
          houseDrift: Math.max(...L.house.map((b, i) => Math.hypot(b.actor.x - L.houseAt[i].x, b.actor.y - L.houseAt[i].y))), houseSpeed: Math.max(...L.house.map((b) => Math.hypot(b.vx, b.vy))),
        });
      },
    },
  },
});

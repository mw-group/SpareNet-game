// Cocos implementation of the platformer module.
// It uses only the runtime's actors (position, size, velocity), no physics engine,
// so the same logic ports to another base engine unchanged.

import type { Actor, Vec2 } from '../api/core';
import type { Mover, MoverOpts, Platformer, PlatformerOpts, Tilemap, TilemapDef, WallOpts } from '../api/platformer';
import { ActorImpl, registerModule, type Runtime } from './runtime';

interface Wall { actor: ActorImpl; oneWay: boolean }

class MoverImpl implements Mover {
  touching = { left: false, right: false, up: false };
  onGround = false;
  sinceGround = Infinity;
  constructor(readonly actor: ActorImpl, readonly opts: Required<MoverOpts>) {}
  get grounded() { return this.onGround || this.sinceGround <= this.opts.coyoteTime; }
  jump(speed: number): boolean {
    if (!this.grounded) return false;
    this.actor.vy = speed;
    this.onGround = false;
    this.sinceGround = Infinity;
    return true;
  }
}

const half = (a: ActorImpl) => ({ w: (a.width * Math.abs(a.scaleX)) / 2, h: (a.height * Math.abs(a.scaleY)) / 2 });

function create(rt: Runtime, opts: PlatformerOpts | undefined) {
  const gravity: Vec2 = opts?.gravity ?? { x: 0, y: -1800 };
  let walls: Wall[] = [];
  let movers: MoverImpl[] = [];

  const api: Platformer = {
    get gravity() { return gravity; },
    set gravity(v) { gravity.x = v.x; gravity.y = v.y; },
    mover(actor: Actor, o?: MoverOpts): Mover {
      const a = actor as ActorImpl;
      a.external = true;
      const m = new MoverImpl(a, { gravityScale: o?.gravityScale ?? 1, bounce: o?.bounce ?? 0, coyoteTime: o?.coyoteTime ?? 0.08 });
      movers.push(m);
      return m;
    },
    wall(actor: Actor, o?: WallOpts): void {
      walls.push({ actor: actor as ActorImpl, oneWay: o?.oneWay ?? false });
    },
    tilemap(def: TilemapDef): Tilemap {
      const rows = def.rows.length, cols = Math.max(...def.rows.map((r) => r.length));
      const left = def.x ?? (-cols * def.tile) / 2, top = def.y ?? (rows * def.tile) / 2;
      const toWorld = (col: number, row: number) => ({ x: left + (col + 0.5) * def.tile, y: top - (row + 0.5) * def.tile });
      const made: Record<string, Mover> = {};
      def.rows.forEach((line, row) => {
        for (let col = 0; col < line.length; col++) {
          const ch = line[col];
          const tile = def.legend[ch];
          if (!tile) continue;
          const { role, ...actorDef } = tile;
          const actor = rt.spawn({ ...actorDef, ...toWorld(col, row) });
          if (role === 'wall') api.wall(actor);
          else if (role === 'oneWay') api.wall(actor, { oneWay: true });
          else if (role === 'mover') { const m = api.mover(actor); if (!made[ch]) made[ch] = m; }
        }
      });
      return {
        cols, rows, toWorld,
        toCell: (x, y) => ({ col: Math.floor((x - left) / def.tile), row: Math.floor((top - y) / def.tile) }),
        mover: (ch) => made[ch] ?? null,
      };
    },
  };

  function step(m: MoverImpl, dt: number) {
    const a = m.actor;
    a.vx += gravity.x * m.opts.gravityScale * dt;
    a.vy += gravity.y * m.opts.gravityScale * dt;
    const { w, h } = half(a);
    m.touching.left = m.touching.right = m.touching.up = false;
    m.onGround = false;

    // Horizontal move, then push out of any wall entered.
    a.x += a.vx * dt;
    for (const wall of walls) {
      if (wall.oneWay || !wall.actor.alive) continue;
      const b = wall.actor, hb = half(b);
      if (Math.abs(a.y - b.y) >= h + hb.h - 0.01 || Math.abs(a.x - b.x) >= w + hb.w) continue;
      if (a.x < b.x) { a.x = b.x - hb.w - w; m.touching.right = true; } else { a.x = b.x + hb.w + w; m.touching.left = true; }
      a.vx = -a.vx * m.opts.bounce;
    }

    // Vertical move.
    const prevBottom = a.y - h;
    a.y += a.vy * dt;
    for (const wall of walls) {
      if (!wall.actor.alive) continue;
      const b = wall.actor, hb = half(b);
      if (Math.abs(a.x - b.x) >= w + hb.w - 0.01 || Math.abs(a.y - b.y) >= h + hb.h) continue;
      const top = b.y + hb.h;
      if (wall.oneWay) {
        // A one-way platform only catches a mover that comes down onto its top.
        if (a.vy > 0 || prevBottom < top - 0.5) continue;
      }
      if (a.vy <= 0 && a.y >= b.y) { a.y = top + h; m.onGround = true; a.vy = Math.abs(a.vy) * m.opts.bounce; if (a.vy < 40) a.vy = 0; }
      else if (!wall.oneWay) { a.y = b.y - hb.h - h; m.touching.up = true; if (a.vy > 0) a.vy = 0; }
    }
    m.sinceGround = m.onGround ? 0 : m.sinceGround + dt;
  }

  return {
    api,
    update(dt: number) {
      walls = walls.filter((w) => w.actor.alive);
      movers = movers.filter((m) => m.actor.alive);
      for (const m of movers) step(m, dt);
    },
  };
}

registerModule('platformer', (rt, opts) => create(rt, opts as PlatformerOpts | undefined));

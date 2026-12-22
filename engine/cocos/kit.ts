// The general layer. It uses only the physics layer and the core, no base engine types,
// so it runs unchanged on any base engine that has a physics layer.

import type { Actor, Rect, Vec2 } from '../api/core';
import type { Breakable, Character, CharacterOpts, Kit, Platform, Zone } from '../api/kit';
import type { Body, Physics, PhysicsOpts } from '../api/physics';
import { registerModule, type ActorImpl, type Runtime } from './runtime';

function create(rt: Runtime, opts: PhysicsOpts | undefined) {
  const ctx = rt.ctx;
  const phys = ctx.use<Physics>('physics', opts);
  const ticks: ((dt: number) => void)[] = [];
  const inGroups = (b: Body, groups?: string[]) => !groups || groups.includes(b.group);
  const sizeOf = (a: Actor, b: { shape?: { kind: string; width?: number; height?: number; radius?: number } } | undefined) => {
    const s = b?.shape, A = a as ActorImpl;
    if (s?.kind === 'rect') return { w: s.width!, h: s.height! };
    if (s?.kind === 'circle') return { w: s.radius! * 2, h: s.radius! * 2 };
    if (A.hit) return A.hit.kind === 'rect' ? { w: A.hit.width * Math.abs(a.scaleX), h: A.hit.height * Math.abs(a.scaleY) } : { w: A.hit.radius * 2 * Math.abs(a.scaleX), h: A.hit.radius * 2 * Math.abs(a.scaleY) };
    return { w: (A.width || 16) * Math.abs(a.scaleX), h: (A.height || 16) * Math.abs(a.scaleY) };
  };

  function character(actor: Actor, o: CharacterOpts): Character {
    const side = (o.view ?? 'side') === 'side';
    const body = phys.body(actor, { friction: 0, ...o.body, kind: 'moving', fixedAngle: true });
    const { w, h } = sizeOf(actor, o.body);
    const response = o.response ?? 0.08, coyote = o.coyote ?? 0.1, buffer = o.buffer ?? 0.1;
    let wantX = 0, wantY = 0, ground: Body | null = null, sinceGround = 99, wantJump = 99, airLeft = o.airJumps ?? 0, stun = 0, rising = false;
    let facing: -1 | 1 = 1, lastBase = 0;
    const c = {
      actor, body, speed: o.speed,
      move(x: number, y = 0) { wantX = Math.max(-1, Math.min(1, x)); wantY = Math.max(-1, Math.min(1, y)); },
      jump() { wantJump = 0; return tryJump(); },
      cutJump() { if (rising && body.vy > 0) body.vy *= 0.45; rising = false; },
      get grounded() { return ground !== null; },
      get ground() { return ground; },
      get facing() { return facing; },
      knock(vx: number, vy: number, seconds = 0.3) { body.vx = vx; body.vy = vy; stun = seconds; ground = null; sinceGround = 99; },
      get stunned() { return stun > 0; },
    };
    function tryJump(): boolean {
      if (!side || !o.jump || stun > 0 || wantJump > buffer) return false;
      const onGround = sinceGround <= coyote;
      if (!onGround && airLeft <= 0) return false;
      if (!onGround) airLeft--;
      const g = Math.abs(phys.gravity.y) * body.gravity;
      body.vy = Math.sqrt(2 * g * o.jump) + (ground && onGround ? Math.max(0, ground.vy) : 0);
      wantJump = 99; sinceGround = 99; ground = null; rising = true;
      return true;
    }
    ticks.push((dt) => {
      if (!actor.alive) return;
      if (side) {
        // What is under the feet: three short rays, so standing half over an edge still counts.
        ground = null;
        if (body.vy <= 1 || !rising) {
          for (const dx of [0, -w / 2 + 2, w / 2 - 2]) {
            const hit = phys.ray({ x: actor.x + dx, y: actor.y - h / 2 + 2 }, { x: actor.x + dx, y: actor.y - h / 2 - 5 }, { skip: body });
            if (hit && !hit.body.sensor && hit.ny > 0.5) { ground = hit.body; break; }
          }
        }
        if (ground) { sinceGround = 0; airLeft = o.airJumps ?? 0; if (body.vy <= 0) rising = false; } else sinceGround += dt;
        wantJump += dt;
        tryJump();
      }
      if (stun > 0) { stun -= dt; return; }
      if (wantX !== 0) facing = wantX < 0 ? -1 : 1;
      // Speed is measured against what it stands on, so a lift carries it.
      // Only its speed against the ground eases in; a change of the ground's own speed is taken over at once.
      const baseX = ground ? ground.vx : 0;
      const k = Math.min(1, dt / (response * (side && !ground ? 3 : 1)));
      const own = body.vx - lastBase;
      body.vx = baseX + own + (wantX * c.speed - own) * k;
      lastBase = baseX;
      if (!side) body.vy += (wantY * c.speed - body.vy) * k;
      wantX = wantY = 0;
    });
    return c;
  }

  function zone(area: Rect, o: { groups?: string[]; onEnter?(body: Body): void; onLeave?(body: Body): void }): Zone {
    const body = phys.wall(area.x + area.width / 2, area.y + area.height / 2, area.width, area.height, { sensor: true });
    body.onTouch((other) => { if (inGroups(other, o.groups)) o.onEnter?.(other); });
    body.onLeave((other) => { if (inGroups(other, o.groups)) o.onLeave?.(other); });
    return { body, get inside() { return body.touching.filter((b) => inGroups(b, o.groups)); }, remove() { body.actor.kill(); } };
  }

  function pickup(actor: Actor, o: { by: string[]; onTake(taker: Body): void; magnet?: number }): Body {
    const body = phys.body(actor, { kind: 'driven', sensor: true });
    let taken = false;
    body.onTouch((other) => {
      if (taken || !o.by.includes(other.group)) return;
      taken = true;
      o.onTake(other);
      actor.kill();
    });
    if (o.magnet) {
      const reach = o.magnet;
      ticks.push((dt) => {
        if (!actor.alive || taken) return;
        for (const b of phys.inRect({ x: actor.x - reach, y: actor.y - reach, width: reach * 2, height: reach * 2 })) {
          if (!o.by.includes(b.group)) continue;
          const dx = b.actor.x - actor.x, dy = b.actor.y - actor.y, d = Math.hypot(dx, dy);
          if (d > reach || d < 1) continue;
          const step = Math.min(d, 600 * dt);
          actor.x += (dx / d) * step; actor.y += (dy / d) * step;
          break;
        }
      });
    }
    return body;
  }

  function breakable(actor: Actor, o: Parameters<Kit['breakable']>[1]): Breakable {
    const body = phys.body(actor, o.body);
    let broken = false;
    const self: Breakable = {
      body, health: o.health,
      get broken() { return broken; },
      hurt(damage: number) {
        if (broken || damage <= 0) return false;
        self.health = Math.max(0, self.health - damage);
        if (self.health > 0) return false;
        broken = true;
        const x = actor.x, y = actor.y, bvx = body.vx, bvy = body.vy;
        o.onBreak?.(self);
        actor.kill();
        if (o.pieces) {
          const s = o.pieces.size ?? 10;
          for (let i = 0; i < o.pieces.count; i++) {
            const piece = ctx.world.spawn({ x: x + ctx.random.range(-s, s), y: y + ctx.random.range(-s, s), shape: { kind: 'rect', width: s, height: s, color: o.pieces.color } });
            const pb = phys.body(piece, { density: 0.5, bounce: 0.3, group: 'debris' });
            pb.vx = bvx + ctx.random.range(-260, 260); pb.vy = bvy + ctx.random.range(80, 420); pb.spin = ctx.random.range(-720, 720);
            ctx.time.after(ctx.random.range(0.9, 1.6), () => piece.kill());
          }
        }
        return true;
      },
    };
    if (o.impact) {
      const { from, scale = 1 } = o.impact;
      // The speed just before the hit: after it the bodies have already bounced apart.
      let pvx = 0, pvy = 0;
      ticks.push(() => { if (actor.alive) { pvx = body.vx; pvy = body.vy; } });
      const before = new Map<Body, { vx: number; vy: number }>();
      ticks.push(() => { before.clear(); if (!actor.alive) return; for (const b of phys.inRect({ x: actor.x - 200, y: actor.y - 200, width: 400, height: 400 })) if (b !== body) before.set(b, { vx: b.vx, vy: b.vy }); });
      body.onTouch((other, touch) => {
        const ov = before.get(other) ?? { vx: other.vx, vy: other.vy };
        // How fast the two closed in on each other along the line of the hit.
        const closing = Math.abs((pvx - ov.vx) * touch.nx + (pvy - ov.vy) * touch.ny);
        if (closing > from) self.hurt((closing - from) * scale);
      });
    }
    return self;
  }

  function platform(actor: Actor, o: Parameters<Kit['platform']>[1]): Platform {
    const body = phys.body(actor, { friction: 1, ...o.body, kind: 'driven' });
    const points: Vec2[] = [{ x: actor.x, y: actor.y }, ...o.to];
    let next = 1, dir = 1, rest = 0, done = false;
    const p: Platform = { body, paused: false };
    ticks.push((dt) => {
      if (!actor.alive || p.paused || done || points.length < 2) return;
      if (rest > 0) { rest -= dt; return; }
      const t = points[next], dx = t.x - actor.x, dy = t.y - actor.y, d = Math.hypot(dx, dy), step = o.speed * dt;
      if (d > step) { actor.x += (dx / d) * step; actor.y += (dy / d) * step; return; }
      actor.x = t.x; actor.y = t.y;
      rest = o.wait ?? 0;
      const mode = o.mode ?? 'back';
      if (mode === 'round') next = (next + 1) % points.length;
      else if (next + dir < 0 || next + dir >= points.length) { if (mode === 'once') done = true; else { dir = -dir; next += dir; } }
      else next += dir;
    });
    return p;
  }

  function launch(def: Parameters<Kit['launch']>[0]): Body {
    const { vx, vy, body: bodyDef, life, skip, onHit, ...look } = def;
    const actor = ctx.world.spawn(look);
    const body = phys.body(actor, { fast: true, ...bodyDef });
    body.vx = vx; body.vy = vy;
    body.onTouch((other, touch) => {
      if (other === skip || !actor.alive) return;
      if (onHit?.(other, touch, body) !== false && !other.sensor) actor.kill();
    });
    ctx.time.after(life ?? 5, () => { if (actor.alive) actor.kill(); });
    return body;
  }

  function blast(x: number, y: number, radius: number, power: number, o: { skip?: Body; groups?: string[] } = {}) {
    const out: { body: Body; strength: number }[] = [];
    for (const b of phys.inRect({ x: x - radius, y: y - radius, width: radius * 2, height: radius * 2 })) {
      if (b === o.skip || !inGroups(b, o.groups)) continue;
      const dx = b.actor.x - x, dy = b.actor.y - y, d = Math.hypot(dx, dy);
      if (d > radius) continue;
      const strength = 1 - d / radius;
      if (b.kind === 'moving') { const n = d || 1; b.push((d ? dx / n : 0) * power * strength, (d ? dy / n : 1) * power * strength); }
      out.push({ body: b, strength });
    }
    return out;
  }

  function drag(o: { groups?: string[]; pull?: number; onGrab?(body: Body): void; onRelease?(body: Body): void } = {}) {
    let held: Body | null = null, off = false, gx = 0, gy = 0;
    const pull = o.pull ?? 12;
    ticks.push(() => {
      if (off) return;
      const p = ctx.input.pointer;
      if (!held && p.pressed) {
        held = phys.at(p.x, p.y).find((b) => b.kind === 'moving' && inGroups(b, o.groups)) ?? null;
        if (held) { gx = held.actor.x - p.x; gy = held.actor.y - p.y; o.onGrab?.(held); }
      }
      if (!held) return;
      if (!held.actor.alive) { held = null; return; }
      if (!p.down) { const b = held; held = null; o.onRelease?.(b); return; }
      // The body is steered by its speed, so it still collides on the way and keeps its swing when let go.
      held.vx = (p.x + gx - held.actor.x) * pull; held.vy = (p.y + gy - held.actor.y) * pull;
    });
    return () => { off = true; held = null; };
  }

  const api: Kit = { physics: phys, character, zone, pickup, breakable, platform, launch, blast, drag };
  return { api, update(dt: number) { if (dt > 0) for (const t of ticks) t(dt); } };
}

registerModule('kit', (rt, opts) => create(rt, opts as PhysicsOpts | undefined));

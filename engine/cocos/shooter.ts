// Cocos implementation of the shooter module.
// Like the other modules it uses only the runtime's actors, so the same logic ports to another base engine unchanged.

import type { Actor } from '../api/core';
import type { BulletDef, Shooter, ShooterOpts, Target, TargetOpts, WaveDef, Waves, Weapon, WeaponDef } from '../api/shooter';
import { ActorImpl, overlap, registerModule, type Runtime } from './runtime';

const RAD = Math.PI / 180;
const MARGIN = 100;

interface Bullet {
  actor: ActorImpl;
  def: BulletDef;
  left: number;
  pierce: number;
  /** Targets already hit, so a piercing bullet hurts each one once. */
  seen: Set<TargetImpl>;
}

class TargetImpl implements Target {
  health: number;
  readonly maxHealth: number;
  safeFor = 0;
  dead = false;
  constructor(readonly actor: ActorImpl, readonly opts: TargetOpts) { this.health = this.maxHealth = opts.health; }
  get alive() { return !this.dead && this.actor.alive; }
  get safe() { return this.safeFor > 0; }
  hurt(damage: number): boolean {
    if (!this.alive || this.safe || damage <= 0) return false;
    this.health = Math.max(0, this.health - damage);
    this.safeFor = this.opts.mercy ?? 0;
    if (this.health > 0) { this.opts.onHurt?.(this, damage); return true; }
    this.dead = true;
    if (this.opts.onDeath?.(this) !== false) this.actor.kill();
    return true;
  }
  heal(amount: number): void {
    if (this.alive && amount > 0) this.health = Math.min(this.maxHealth, this.health + amount);
  }
}

function create(rt: Runtime, opts: ShooterOpts | undefined) {
  let bullets: Bullet[] = [];
  let targets: TargetImpl[] = [];
  const byActor = new Map<ActorImpl, TargetImpl>();
  const weapons: { cool: number }[] = [];
  const running: { list: WaveDef[]; time: number; made: number[]; stopped: boolean }[] = [];

  function fire(def: BulletDef): ActorImpl {
    const { angle, speed, damage, life, pierce, radius, gravity, homing, face, onHit, ...look } = def;
    const actor = rt.spawn({ ...look, hit: { kind: 'circle', radius: 1 } });
    // The hit circle follows the appearance unless the game gave a radius.
    actor.hit = { kind: 'circle', radius: radius ?? (Math.min(actor.width, actor.height) / 2 || 4) };
    actor.vx = Math.cos(angle * RAD) * speed;
    actor.vy = Math.sin(angle * RAD) * speed;
    if (face !== false) actor.angle = angle;
    bullets.push({ actor, def, left: life ?? 4, pierce: pierce ?? 0, seen: new Set() });
    return actor;
  }

  function fan(def: BulletDef, count: number, arc: number, jitter: number): ActorImpl[] {
    const made: ActorImpl[] = [];
    for (let i = 0; i < count; i++) {
      const off = count > 1 ? -arc / 2 + (arc * i) / (count - 1) : 0;
      made.push(fire({ ...def, angle: def.angle + off + (jitter ? rt.ctx.random.range(-jitter, jitter) : 0) }));
    }
    return made;
  }

  const api: Shooter = {
    fire,
    spread: ({ count, arc, ...def }) => fan(def, Math.max(1, Math.floor(count)), arc, 0),
    weapon(def: WeaponDef): Weapon {
      let d = { ...def };
      const state = { cool: 0 };
      weapons.push(state);
      return {
        get ready() { return state.cool <= 0; },
        trigger(x, y, angle) {
          if (state.cool > 0) return false;
          state.cool = d.cooldown;
          const { cooldown, count, arc, jitter, sound, ...bullet } = d;
          fan({ ...bullet, x, y, angle }, Math.max(1, Math.floor(count ?? 1)), arc ?? 0, jitter ?? 0);
          if (sound) rt.ctx.audio.play(sound);
          return true;
        },
        set(change) { d = { ...d, ...change }; },
      };
    },
    target(actor: Actor, o: TargetOpts): Target {
      const a = actor as ActorImpl;
      // A target needs a hit area; without one it takes the size of its appearance.
      if (!a.hit) a.hit = { kind: 'rect', width: a.width, height: a.height };
      const t = new TargetImpl(a, o);
      targets.push(t);
      byActor.set(a, t);
      return t;
    },
    targetOf: (actor) => byActor.get(actor as ActorImpl) ?? null,
    waves(list: WaveDef[]): Waves {
      const run = { list, time: 0, made: list.map(() => 0), stopped: false };
      running.push(run);
      return {
        get done() { return run.stopped || run.list.every((w, i) => run.made[i] >= (w.count ?? 1)); },
        get time() { return run.time; },
        stop() { run.stopped = true; },
      };
    },
    get bullets() { return bullets.length; },
  };

  function steer(b: Bullet, dt: number) {
    const h = b.def.homing!;
    let best: TargetImpl | null = null, bestD = Infinity;
    for (const t of targets) {
      if (!t.alive || !t.actor.has(h.tag)) continue;
      const d = (t.actor.x - b.actor.x) ** 2 + (t.actor.y - b.actor.y) ** 2;
      if (d < bestD) { bestD = d; best = t; }
    }
    if (!best) return;
    const a = b.actor, speed = Math.hypot(a.vx, a.vy);
    const now = Math.atan2(a.vy, a.vx), want = Math.atan2(best.actor.y - a.y, best.actor.x - a.x);
    let diff = want - now;
    while (diff > Math.PI) diff -= 2 * Math.PI;
    while (diff < -Math.PI) diff += 2 * Math.PI;
    const max = h.turn * RAD * dt, next = now + Math.max(-max, Math.min(max, diff));
    a.vx = Math.cos(next) * speed; a.vy = Math.sin(next) * speed;
  }

  return {
    api,
    update(dt: number) {
      for (const w of weapons) if (w.cool > 0) w.cool -= dt;
      for (const t of targets) if (t.safeFor > 0) t.safeFor -= dt;

      for (const run of running) {
        if (run.stopped) continue;
        run.time += dt;
        run.list.forEach((w, i) => {
          const count = w.count ?? 1;
          // Catch up when a frame was long: every spawn whose time has come happens now.
          while (run.made[i] < count && run.time >= w.at + run.made[i] * (w.gap ?? 0)) w.spawn(run.made[i]++);
        });
      }

      // Where bullets may live. Computed each frame because the camera moves.
      const cam = rt.ctx.camera, hw = rt.def.screen.width / 2 / cam.zoom + MARGIN, hh = rt.def.screen.height / 2 / cam.zoom + MARGIN;
      const box = opts?.bounds
        ? { l: opts.bounds.x, r: opts.bounds.x + opts.bounds.width, b: opts.bounds.y, t: opts.bounds.y + opts.bounds.height }
        : { l: cam.x - hw, r: cam.x + hw, b: cam.y - hh, t: cam.y + hh };

      for (const b of bullets) {
        const a = b.actor;
        if (!a.alive) continue;
        b.left -= dt;
        if (b.left <= 0 || a.x < box.l || a.x > box.r || a.y < box.b || a.y > box.t) { a.kill(); continue; }
        if (b.def.gravity) { a.vx += b.def.gravity.x * dt; a.vy += b.def.gravity.y * dt; }
        if (b.def.homing) steer(b, dt);
        if (b.def.face !== false && (b.def.gravity || b.def.homing)) a.angle = Math.atan2(a.vy, a.vx) / RAD;
        for (const t of targets) {
          if (!t.alive || t.safe || b.seen.has(t) || !t.opts.hurtBy.some((tag) => a.has(tag)) || !overlap(a, t.actor)) continue;
          b.seen.add(t);
          b.def.onHit?.(a, t);
          t.hurt(b.def.damage ?? 1);
          if (b.pierce-- <= 0) { a.kill(); break; }
        }
      }
      bullets = bullets.filter((b) => b.actor.alive);
      if (targets.some((t) => !t.actor.alive)) {
        for (const t of targets) if (!t.actor.alive) byActor.delete(t.actor);
        targets = targets.filter((t) => t.actor.alive);
      }
    },
  };
}

registerModule('shooter', (rt, opts) => create(rt, opts as ShooterOpts | undefined));

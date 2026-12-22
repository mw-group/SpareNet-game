// Cocos implementation of the defence module.
// Like the other modules it uses only the runtime's actors, so the same logic ports to another base engine unchanged.

import type { Actor, Vec2 } from '../api/core';
import type { Defense, DefenseOpts, Tower, TowerDef, Walker, WalkerDef } from '../api/defense';
import { registerModule, type ActorImpl, type Runtime } from './runtime';

const DEG = 180 / Math.PI;

interface Road { points: Vec2[]; starts: number[]; length: number }

function makeRoad(points: Vec2[]): Road {
  const starts = [0];
  for (let i = 1; i < points.length; i++) starts.push(starts[i - 1] + Math.hypot(points[i].x - points[i - 1].x, points[i].y - points[i - 1].y));
  return { points, starts, length: starts[starts.length - 1] };
}

/** Place and direction on a road after `d` pixels. */
function along(r: Road, d: number): { x: number; y: number; angle: number } {
  const p = r.points;
  if (p.length === 1) return { x: p[0].x, y: p[0].y, angle: 0 };
  d = Math.max(0, Math.min(r.length, d));
  let i = 1;
  while (i < p.length - 1 && r.starts[i] < d) i++;
  const a = p[i - 1], b = p[i], len = r.starts[i] - r.starts[i - 1] || 1, t = (d - r.starts[i - 1]) / len;
  return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, angle: Math.atan2(b.y - a.y, b.x - a.x) * DEG };
}

function create(rt: Runtime, opts: DefenseOpts = {}) {
  const roads = new Map<string, Road>();
  let walkers: WalkerImpl[] = [];
  let towers: TowerImpl[] = [];
  let shots: { actor: ActorImpl; speed: number; to: WalkerImpl; from: TowerImpl }[] = [];
  const byActor = new Map<Actor, WalkerImpl>();
  const need = (name: string): Road => {
    const r = roads.get(name);
    if (!r) throw new Error(`defense: no road named "${name}"`);
    return r;
  };

  class WalkerImpl implements Walker {
    health: number;
    readonly maxHealth: number;
    speed: number;
    walked = 0;
    gone = false;
    slowBy = 1;
    slowLeft = 0;
    readonly data: unknown;
    constructor(readonly actor: ActorImpl, readonly road: string, readonly path: Road, readonly def: WalkerDef) {
      this.health = this.maxHealth = def.health;
      this.speed = def.speed;
      this.data = def.data;
    }
    get progress() { return this.path.length > 0 ? this.walked / this.path.length : 1; }
    get alive() { return !this.gone && this.actor.alive; }
    hurt(damage: number, by?: Tower): boolean {
      if (!this.alive || damage <= 0) return false;
      this.health = Math.max(0, this.health - damage);
      if (this.health > 0) return false;
      this.gone = true;
      if (by) (by as TowerImpl).kills++;
      opts.onKill?.(this, by ?? null);
      this.actor.kill();
      return true;
    }
    slow(factor: number, seconds: number): void {
      // A weaker slow-down never replaces a stronger one that is still running.
      if (this.slowLeft > 0 && factor > this.slowBy) return;
      this.slowBy = factor; this.slowLeft = seconds;
    }
  }

  class TowerImpl implements Tower {
    range: number; cooldown: number; damage: number;
    aim: NonNullable<TowerDef['aim']>;
    shots = 0; kills = 0; wait = 0; removed = false;
    constructor(readonly actor: ActorImpl, readonly def: TowerDef) {
      this.range = def.range; this.cooldown = def.cooldown; this.damage = def.damage; this.aim = def.aim ?? 'first';
    }
    remove(): void { this.removed = true; this.actor.kill(); }
  }

  function pick(t: TowerImpl): WalkerImpl | null {
    let best: WalkerImpl | null = null, bestScore = -Infinity;
    for (const w of walkers) {
      if (!w.alive) continue;
      const d = Math.hypot(w.actor.x - t.actor.x, w.actor.y - t.actor.y);
      if (d > t.range) continue;
      const score = t.aim === 'first' ? w.progress : t.aim === 'last' ? -w.progress : t.aim === 'near' ? -d : t.aim === 'strong' ? w.health : -w.health;
      if (score > bestScore) { bestScore = score; best = w; }
    }
    return best;
  }

  function land(t: TowerImpl, w: WalkerImpl) {
    const x = w.actor.x, y = w.actor.y;
    // The list is copied: a kill may make the game send new walkers from its callback.
    const hit = t.def.splash ? walkers.filter((o) => o.alive && Math.hypot(o.actor.x - x, o.actor.y - y) <= t.def.splash!) : [w];
    for (const o of hit) {
      if (t.def.slow) o.slow(t.def.slow.factor, t.def.slow.seconds);
      o.hurt(t.damage, t);
    }
  }

  const api: Defense = {
    road(name, points) {
      if (points.length === 0) throw new Error('defense: a road needs at least one point');
      roads.set(name, makeRoad(points.map((p) => ({ x: p.x, y: p.y }))));
    },
    length: (name) => need(name).length,
    pointAt(name, distance) { const p = along(need(name), distance); return { x: p.x, y: p.y }; },
    send(def) {
      const { road, speed, health, face, data, ...look } = def;
      void speed; void health; void face; void data;
      const path = need(road), start = along(path, 0);
      const actor = rt.spawn({ ...look, x: start.x, y: start.y });
      if (def.face) actor.angle = start.angle;
      const w = new WalkerImpl(actor, road, path, def);
      walkers.push(w);
      byActor.set(actor, w);
      return w;
    },
    tower(def) {
      const { range, cooldown, damage, aim, shot, splash, slow, face, sound, onFire, ...look } = def;
      void range; void cooldown; void damage; void aim; void shot; void splash; void slow; void face; void sound; void onFire;
      const t = new TowerImpl(rt.spawn(look), def);
      towers.push(t);
      return t;
    },
    get walkers() { return walkers.filter((w) => w.alive).sort((a, b) => b.progress - a.progress); },
    get towers() { return towers.filter((t) => !t.removed); },
    distanceToRoad(x, y) {
      let best = Infinity;
      for (const r of roads.values()) {
        if (r.points.length === 1) best = Math.min(best, Math.hypot(x - r.points[0].x, y - r.points[0].y));
        for (let i = 1; i < r.points.length; i++) {
          const a = r.points[i - 1], b = r.points[i], dx = b.x - a.x, dy = b.y - a.y, len2 = dx * dx + dy * dy || 1;
          const t = Math.max(0, Math.min(1, ((x - a.x) * dx + (y - a.y) * dy) / len2));
          best = Math.min(best, Math.hypot(x - (a.x + dx * t), y - (a.y + dy * t)));
        }
      }
      return best;
    },
    walkerOf: (actor) => { const w = byActor.get(actor); return w && w.alive ? w : null; },
  };

  return {
    api,
    update(dt: number) {
      if (dt <= 0) return;
      // Walkers.
      for (const w of [...walkers]) {
        if (!w.alive) continue;
        if (w.slowLeft > 0) { w.slowLeft -= dt; if (w.slowLeft <= 0) w.slowBy = 1; }
        w.walked = Math.min(w.path.length, w.walked + w.speed * w.slowBy * dt);
        const p = along(w.path, w.walked);
        w.actor.x = p.x; w.actor.y = p.y;
        if (w.def.face) w.actor.angle = p.angle;
        if (w.walked >= w.path.length) { w.gone = true; opts.onLeak?.(w); w.actor.kill(); }
      }
      // Towers.
      for (const t of [...towers]) {
        if (t.removed || !t.actor.alive) continue;
        t.wait -= dt;
        if (t.wait > 0) continue;
        const w = pick(t);
        if (!w) { t.wait = 0; continue; }
        t.wait = t.cooldown;
        t.shots++;
        if (t.def.face) t.actor.angle = Math.atan2(w.actor.y - t.actor.y, w.actor.x - t.actor.x) * DEG;
        if (t.def.sound) rt.ctx.audio.play(t.def.sound);
        t.def.onFire?.(t, w);
        if (t.def.shot) {
          const { speed, ...look } = t.def.shot;
          shots.push({ actor: rt.spawn({ ...look, x: t.actor.x, y: t.actor.y }), speed, to: w, from: t });
        } else land(t, w);
      }
      // Shots fly to their walker and land when they reach it.
      for (const s of shots) {
        if (!s.actor.alive) continue;
        if (!s.to.alive) { s.actor.kill(); continue; }
        const dx = s.to.actor.x - s.actor.x, dy = s.to.actor.y - s.actor.y, d = Math.hypot(dx, dy), step = s.speed * dt;
        if (d <= step) { s.actor.kill(); land(s.from, s.to); continue; }
        s.actor.x += (dx / d) * step; s.actor.y += (dy / d) * step;
        s.actor.angle = Math.atan2(dy, dx) * DEG;
      }
      shots = shots.filter((s) => s.actor.alive);
      for (const w of walkers) if (!w.alive) byActor.delete(w.actor);
      walkers = walkers.filter((w) => w.alive);
      towers = towers.filter((t) => !t.removed && t.actor.alive);
    },
  };
}

registerModule('defense', (rt, opts) => create(rt, opts as DefenseOpts | undefined));

// Bramblepost, the game on the screen: hands, steps of the world, what every event looks and sounds like.

import type { Ctx, SceneDef } from "../../../engine/api/core";
import { Eye } from "./camera";
import { still, STEP, type Wish } from "./hero";
import { Scene } from "./scene";
import { SORTS } from "./foes";
import { fresh, World, type News } from "./world";

const DEG = 180 / Math.PI;
export class Play {
  world: World; scene: Scene; eye: Eye; private ctx: Ctx; private left = 0; private wish: Wish = still(); private dodgeFor = 0; private sprint = false; ready = false;
  constructor(ctx: Ctx) {
    this.ctx = ctx; this.world = new World(fresh()); this.scene = new Scene(ctx, this.world); this.eye = new Eye(this.world, this.scene.stage);
    ctx.input.capture(true);
  }
  private hands(dt: number): void {
    const { input } = this.ctx, w = this.wish, s = input.stick("move"), a = this.eye.yaw / DEG, l = Math.hypot(s.x, s.y), k = l > 0.15 ? Math.min(1, l) / l : 0;
    w.x = (s.x * Math.cos(a) + s.y * Math.sin(a)) * k; w.z = (s.y * Math.cos(a) - s.x * Math.sin(a)) * k;
    w.jump ||= input.pressed("jump"); w.hold = input.down("jump"); w.light ||= input.pressed("light"); w.heavy ||= input.pressed("heavy"); w.heavyHold = input.down("heavy"); w.horn ||= input.pressed("horn");
    if (input.pressed("dodge")) w.dodge = true;
    // The dodge button kept down goes on as a sprint, until one stands still.
    this.dodgeFor = input.down("dodge") ? this.dodgeFor + dt : 0; if (this.dodgeFor > 0.28) this.sprint = true; if (l < 0.3 || (this.world.hero.tired && !input.down("dodge"))) this.sprint = false; w.sprint = this.sprint;
    if (input.pressed("use")) this.world.use();
  }
  update(dt: number): void {
    if (!this.ready) return;
    this.hands(dt); const w = this.world;
    this.left = Math.min(0.1, this.left + dt);
    while (this.left >= STEP) { this.left -= STEP; w.step(this.wish); const q = this.wish; q.jump = q.light = q.heavy = q.dodge = q.horn = false; }
    for (const n of w.take()) this.tell(n);
    this.eye.update(dt, this.ctx.input.look, this.ctx.input.device === "touch");
    const e = this.eye.seen; this.scene.see(e.x, e.z, this.eye.yaw, e.pitch, e.fov, this.ctx.screen.width / this.ctx.screen.height); this.scene.update(dt, w.stop > 0);
    this.scene.work(w.hero.x, w.hero.z, 105);
  }
  private tell(n: News): void {
    const w = this.world, h = w.hero, s = this.scene;
    switch (n.t) {
      case "blow": s.swing(n.name); if (n.name === "plunge") s.ring("wave", h.x, h.y + 0.15, h.z, 0, 3.4, 0.35); break;
      case "hit": s.burst(n.bark ? "chips" : "spark", n.x, n.y, n.z, n.heavy ? 1.3 : 0.9, 0.32); if (!n.bark && n.foe.hp > 0) s.burst("leaves", n.x, n.y, n.z, 0.6, 0.45); break;
      case "bark": s.burst("chips", n.foe.x, n.foe.y + 1.1, n.foe.z, 2, 0.7); break;
      case "killed": s.burst("leaves", n.foe.x, n.foe.y + SORTS[n.foe.kind].tall * 0.5, n.foe.z, n.foe.kind === "stump" ? 2.1 : 1.25, 0.8); s.burst("paper", n.foe.x, n.foe.y + 0.8, n.foe.z, 0.9, 0.9); break;
      case "stomp": s.ring("wave", n.foe.x, n.foe.y + 0.2, n.foe.z, 0, 4, 0.4, 0.05); break;
      case "horn": for (let i = 0; i < 4; i++) s.ring("gust", h.x + Math.sin(h.yaw / DEG) * 0.8, h.y + 1.1, h.z + Math.cos(h.yaw / DEG) * 0.8, h.yaw, 1.5 + i * 0.35, 0.5, 0.12 + i * 0.09); break;
      case "land": s.landed = (n.hard ?? 0) > 9 ? 0.26 : 0; break;
      case "bell": s.nudge(n.spot.id); s.ring("wave", n.spot.x, w.yOf(n.spot) + 1.4, n.spot.z, 0, 4, 0.7); break;
      case "heart": s.nudge(n.spot.id); s.burst("leaves", n.spot.x, w.yOf(n.spot) + 1.2, n.spot.z, 1.2, 0.5); break;
      case "healed": s.burst("petal", n.spot.x, w.yOf(n.spot) + 1, n.spot.z, 1, 1.6); break;
      case "caught": { const q = w.strays.find((x) => x.spot.id === n.id); if (q) s.burst("paper", q.x, q.y, q.z, 1, 0.8); break; }
      case "splash": s.ring("wave", h.x, 0.05, h.z, 0, 2, 0.6); break;
    }
  }
}
let play: Play | null = null;
export function playScene(): SceneDef {
  return {
    async enter(ctx) {
      play = null; const p = new Play(ctx), h = p.world.hero; let n = 0;
      while (p.scene.work(h.x, h.z, 105)) if (++n % 4 === 0) await ctx.time.wait(0.001);
      p.ready = true; play = p;
    },
    update(_ctx, dt) { play?.update(dt); },
    leave() { play = null; },
  };
}

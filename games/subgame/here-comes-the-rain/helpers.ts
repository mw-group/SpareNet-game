// What already stands on the roof and lends a hand when it is tapped: the cat, a chimney, a roof window, a
// flower pot. rules.ts knows what they do; here is how it looks. Each one shows by itself whether it is
// ready: the cat is awake, the chimney smokes, the window shines, the plant has grown back.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Emitter, Fx } from '../../../engine/api/fx';
import { LEAVES, LIGHT, PUFF, SMOKE, SWIPE, burst } from './effects';
import { LAYER, SIZES, UP, waterColor } from './look';
import { HELP, HELPERS, type Helper, type Water } from './rules';

const ease = (k: number): number => { const t = Math.max(0, Math.min(1, k)); return t * t * (3 - 2 * t); };
const LEAP = 0.32, BACK = 0.55, REACH = 0.3, DRINK = 0.45, SHRINK = 0.35;

export class HelperView {
  private body: Actor;
  private glow: Actor;
  private extra: Actor | null = null;
  private tail: Actor | null = null;
  private smoke: Emitter | null = null;
  private time: number;
  private nod = 0;
  /** Seconds since it was used, and where it reached. */
  private since = 99;
  private to = { x: 0, y: 0 };
  private aim: Water | null = null;
  private hit: { color: string; size: number } | null = null;

  constructor(private ctx: Ctx, private fire: Fx, readonly helper: Helper) {
    const { kind } = helper, x = helper.x, y = helper.y + UP;
    this.time = helper.c * 1.7 + helper.r;
    this.glow = ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 30, color: '#ffe9a8' }, layer: LAYER.floor });
    this.glow.alpha = 0;
    if (kind === 'cat') { this.tail = this.picture('cat-tail', x + 17, y - 8, LAYER.tool); this.extra = this.picture('cat-jump', x, y, LAYER.over + 2); }
    if (kind === 'skylight') this.extra = this.picture('skylight-open', x, y, LAYER.floor + 2);
    if (kind === 'plant') this.extra = this.picture('vine', x, y, LAYER.over + 1);
    this.body = this.picture(kind, x, y, kind === 'cat' ? LAYER.tool : LAYER.floor + 1);
    if (this.extra) this.extra.visible = false;
    if (kind === 'chimney') this.smoke = fire.emitter(SMOKE, { x, y: y + 6, rate: 1.6 });
  }
  private picture(name: string, x: number, y: number, layer: number): Actor { const [width, height] = SIZES[name]; return this.ctx.world.spawn({ x, y, image: name, size: { width, height }, layer }); }

  /** Nothing to do for it right now: it only nods. */
  no(): void { this.nod = 0.35; }

  use(met: Water[]): void {
    const { helper: h, fire } = this, x = h.x, y = h.y + UP, first = met[0];
    this.since = 0;
    this.aim = first ?? null;
    if (first) { this.to = { x: first.x, y: first.y + UP }; this.hit = { color: waterColor[first.kind], size: first.kind === 'storm' ? 2 : 1 }; }
    if (h.kind === 'chimney') { fire.burst(PUFF, x, y + 4); }
    if (h.kind === 'skylight') fire.burst(LIGHT(HELP.range), x, y);
  }

  update(dt: number): void {
    const { helper: h, body, extra } = this, x = h.x, y = h.y + UP, ready = h.wait <= 0, before = this.since;
    this.time += dt; this.since += dt; this.nod = Math.max(0, this.nod - dt);
    // Until it arrives it keeps its eye on the water, which goes on walking.
    if (this.aim && h.due > 0 && !this.aim.gone) this.to = { x: this.aim.x, y: this.aim.y + UP };
    const nod = Math.sin((this.nod / 0.35) * Math.PI), breath = Math.sin(this.time * 1.9);
    this.glow.alpha += ((ready ? 0.3 + 0.1 * breath : 0) - this.glow.alpha) * Math.min(1, dt * 4);
    this.glow.scaleX = this.glow.scaleY = 1.05 + 0.05 * breath;
    const at = before < 0.3 && this.since >= 0.3; // the moment it arrives
    if (h.kind === 'cat') this.cat(x, y, ready, nod, breath, at);
    else if (h.kind === 'chimney') {
      const push = Math.sin(Math.min(1, this.since / 0.4) * Math.PI);
      body.scaleX = 1 + 0.1 * push + 0.05 * nod; body.scaleY = 1 + 0.1 * push + 0.05 * nod;
      body.alpha = ready ? 1 : 0.8;
      if (ready && !this.smoke) this.smoke = this.fire.emitter(SMOKE, { x, y: y + 6, rate: 1.6 });
      if (!ready && this.smoke) { this.smoke.stop(); this.smoke = null; }
    } else if (h.kind === 'skylight') {
      const open = h.on > 0 ? ease(this.since / 0.35) * ease(h.on / 0.35) : 0;
      extra!.visible = open > 0; body.visible = open < 0.5;
      extra!.scaleX = 0.66 + 0.34 * open; extra!.alpha = Math.min(1, open * 3);
      body.alpha = ready ? 1 : 0.6; body.scaleX = body.scaleY = 1 + 0.06 * nod;
      if (h.on > 0) { this.glow.alpha = 0.28 * open; this.glow.scaleX = this.glow.scaleY = 2.1; }
    } else {
      // The plant grows back while it rests.
      const grown = ready ? 1 : 0.68 + 0.27 * (1 - h.wait / HELPERS.plant.every), t = this.since, len = t < REACH ? ease(t / REACH) : t < REACH + DRINK ? 1 : 1 - ease((t - REACH - DRINK) / SHRINK);
      const drinking = t > REACH && t < REACH + DRINK + SHRINK ? Math.sin(((t - REACH) / (DRINK + SHRINK)) * Math.PI) * 0.18 : 0;
      body.scaleX = grown + 0.02 * breath + drinking + 0.06 * nod; body.scaleY = grown - 0.02 * breath + drinking + 0.06 * nod; body.angle = 5 * Math.sin(this.time * 0.9);
      extra!.visible = len > 0.03;
      if (extra!.visible) {
        const dx = this.to.x - x, dy = this.to.y - y, far = Math.hypot(dx, dy) * len, a = Math.atan2(dy, dx);
        extra!.x = x + (Math.cos(a) * far) / 2; extra!.y = y + (Math.sin(a) * far) / 2; extra!.angle = (a * 180) / Math.PI;
        extra!.scaleX = far / SIZES.vine[0]; extra!.scaleY = 0.7 + 0.3 * len;
      }
      if (at) { this.splash(); this.fire.burst(LEAVES, this.to.x, this.to.y); }
    }
  }

  private splash(): void { if (this.hit) this.fire.burst(burst(this.hit.color, this.hit.size), this.to.x, this.to.y); }

  private cat(x: number, y: number, ready: boolean, nod: number, breath: number, at: boolean): void {
    const { body, extra, tail } = this, t = this.since, jump = t < LEAP + BACK;
    extra!.visible = jump; body.visible = !jump; tail!.visible = !jump && ready;
    if (jump) {
      const out = t < LEAP, k = out ? ease(t / LEAP) : 1 - ease((t - LEAP) / BACK), dx = this.to.x - x, dy = this.to.y - y;
      const left = (dx < 0) === out, tilt = Math.max(-35, Math.min(35, (Math.atan2(dy, Math.abs(dx)) * 180) / Math.PI)) * (out ? 1 : -1);
      const high = Math.sin(Math.min(1, out ? t / LEAP : (t - LEAP) / BACK) * Math.PI);
      extra!.x = x + dx * k; extra!.y = y + dy * k + high * 22;
      extra!.scaleX = (left ? -1 : 1) * (0.9 + 0.18 * high); extra!.scaleY = 0.9 + 0.18 * high;
      extra!.angle = left ? -tilt : tilt;
      if (at) { this.splash(); this.fire.burst(SWIPE, this.to.x, this.to.y); }
      return;
    }
    const want = ready ? 'cat-sit' : 'cat';
    if (body.state.image !== want) { body.state.image = want; body.setImage(want); if (ready) this.nod = 0.35; }
    body.x = x; body.y = y + (ready ? 3 + 4 * nod : 0);
    body.scaleX = (ready ? 1 : 1 + 0.025 * breath) - 0.04 * nod; body.scaleY = (ready ? 1 + 0.015 * breath : 1 + 0.035 * breath) + 0.07 * nod;
    if (tail!.visible) {
      // The tail turns at its root.
      const a = -28 + 20 * Math.sin(this.time * 1.5), rad = (a * Math.PI) / 180, half = SIZES['cat-tail'][1] / 2;
      tail!.angle = a; tail!.x = x + 15 - Math.sin(rad) * half; tail!.y = y - 14 + Math.cos(rad) * half;
    }
  }
}

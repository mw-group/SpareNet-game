// What the yard looks like while it moves: one View per thing, the lines of pull, the effects.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';
import { PAL, PICTURES } from './art';
import { clamp, pic } from './kit';
import * as R from './rules';

export const GROUND = -206;
/** The picture a kind starts with. */
const LOOKS: Record<R.Kind, string> = { barrel: 'barrel', engine: 'engine', car: 'car', pipe: 'pipe', cube: 'cube', dog: 'dog0', drum: 'drum0', dozer: 'dozer0', rubber: 'rubber0', plusbot: 'plusbot0', rat: 'rat0', tower: 'tower', truck: 'truck_full', press: 'press_shut', crane: 'crane', coil: 'coil_plus', furnace: 'furnace_shut' };
const WALKERS: R.Kind[] = ['dog', 'drum', 'dozer', 'rubber', 'plusbot', 'rat'];
/** Small things are drawn larger than they push, so that a finger finds them on a phone. */
export const grown = (k: R.Kind): number => (k === 'barrel' ? 1.4 : k === 'rat' ? 1.35 : R.SPEC[k].r < 35 && !R.fixed(k) ? 1.26 : k === 'car' || k === 'dozer' || k === 'cube' ? 1.12 : 1);
export const tall = (k: R.Kind): number => PICTURES[LOOKS[k]].h * grown(k);
/** Height of the middle of a thing on the screen. */
export const yOf = (t: R.Thing): number => GROUND + tall(t.kind) / 2 + t.h;

export const SHARDS: ParticleDef[] = [
  { look: 'shard', count: [7, 11], life: [0.5, 1], speed: [160, 520], angle: 90, spread: 170, gravity: 1100, size: [26, 14], color: [PAL.orange, '#c9651c', '#6b6f82'], pickColor: true, spin: [200, 700], alpha: [1, 1, 0] },
  { look: 'smoke', count: 6, life: [0.5, 0.9], speed: [20, 90], size: [34, 90], color: ['#f6dcae', '#8a6a5a'], alpha: [0.6, 0.35, 0] },
];
export const SPARKS: ParticleDef[] = [{ look: 'spark', count: [6, 10], life: [0.2, 0.45], speed: [240, 620], size: [30, 4], face: 'flight', color: ['#fffbe0', '#ffc65a', '#ff7a35'], gravity: 500 }];
export const DUST: ParticleDef[] = [{ look: 'smoke', count: 7, life: [0.35, 0.7], speed: [40, 170], angle: 90, spread: 180, size: [18, 60], color: ['#e8c28a', '#a47a50'], alpha: [0.6, 0.3, 0], drag: 2 }];
export const RED = '#ff8a6e', BLUE = '#8cc4ff';

export class View {
  readonly body: Actor;
  /** Seconds since the last blow: the thing is squeezed and springs back. */
  hit = 1;
  private shadow: Actor; private badge: Actor | null = null; private ring: Actor | null = null; private aura: Actor | null = null;
  private cable: Actor | null = null; private claw: Actor | null = null; private hook: Actor | null = null; private bar: Actor[] = [];
  private image: string; private badgeIs = ''; private ringIs = ''; private lean = 0; private walked = 0; private lastX: number; private age = 0;
  constructor(private ctx: Ctx, readonly t: R.Thing) {
    this.image = LOOKS[t.kind]; this.lastX = t.x;
    this.body = pic(ctx, this.image, t.x, yOf(t), 10);
    this.shadow = pic(ctx, 'shadow', t.x, GROUND - 2, 5, { width: R.SPEC[t.kind].r * 2.7 * grown(t.kind), height: 24 });
    if (t.hang) { this.cable = pic(ctx, 'cable', t.x, 262, 9, { width: 10, height: 210 }); this.claw = pic(ctx, 'claw', t.x, yOf(t) + 44, 11); }
    if (t.kind === 'crane') this.hook = pic(ctx, 'hook', t.x + (t.x < 0 ? 78 : -78), GROUND + 190, 9);
  }
  /** Where the sign of the thing is shown. */
  get top(): number { return yOf(this.t) + tall(this.t.kind) / 2 + (this.t.kind === 'crane' ? -86 : 24); }
  kill(): void { for (const a of [this.body, this.shadow, this.badge, this.ring, this.aura, this.cable, this.claw, this.hook, ...this.bar]) a?.kill(); }

  private face(y: R.Yard): string {
    const t = this.t, hurt = t.daze > 0.05 || Math.abs(t.v) > 90;
    if (WALKERS.includes(t.kind)) return t.kind + (hurt ? 2 : Math.floor(this.walked / 11) % 2);
    if (t.kind === 'truck') return hurt ? 'truck_hurt' : t.load ? 'truck_full' : 'truck_empty';
    if (t.kind === 'press') return this.hit < 0.35 ? 'press_hurt' : R.pressOpen(t) ? 'press_open' : 'press_shut';
    if (t.kind === 'crane') return this.hit < 0.35 ? 'crane_hurt' : 'crane';
    if (t.kind === 'coil') return t.gone ? 'coil_dead' : t.load > 0 ? 'coil_plus' : 'coil_minus';
    if (t.kind === 'furnace') return R.canAim(y, t) ? 'furnace_open' : 'furnace_shut';
    return this.image;
  }

  /** `dark`: the yard has no light, and what carries a sign comes out in front of the darkness. */
  draw(y: R.Yard, dt: number, clock: number, dark: boolean): void {
    const t = this.t, body = this.body, c = R.charge(y, t), scrap = R.isScrap(t.kind), still = R.fixed(t.kind), sway = t.hang ? Math.sin(clock * 1.3 + t.id) * 5 : 0;
    this.hit += dt; this.age += dt;
    const went = Math.abs(t.x - this.lastX); this.lastX = t.x; if (went < 8) this.walked += went;
    const image = this.face(y); if (image !== this.image) { body.setImage(image); this.image = image; }
    const float = t.mark && !t.hang && t.h < 5 && !still ? 10 + Math.sin(clock * 7 + t.id) * 2 : 0;
    const q = this.hit < 0.5 ? Math.exp(-7 * this.hit) * Math.cos(this.hit * 24) * (still ? 0.08 : 0.32) : 0, grow = Math.min(1, 0.4 + this.age * 5) * grown(t.kind);
    this.lean += ((still ? 0 : clamp(-t.v / 26, -24, 24)) - this.lean) * Math.min(1, dt * 12);
    body.x = t.x + sway; body.y = yOf(t) + float - q * 10;
    body.angle = t.kind === 'pipe' ? body.angle - (t.v * dt * 180) / Math.PI / 32 : this.lean + sway * 0.5;
    body.scaleX = (scrap || still ? 1 : t.dir) * (1 + q) * grow; body.scaleY = (1 - q) * grow;
    body.layer = (still ? 8 : scrap ? 10 : 12) + (dark && c.q ? 12 : 0) + (t.id % 50) * 0.01;
    this.shadow.x = t.x; this.shadow.alpha = clamp(1 - (t.h + float) / 420, 0.25, 1);
    if (this.cable && this.claw) {
      if (t.hang) { this.cable.x = t.x + sway * 0.6; this.claw.x = t.x + sway; this.claw.y = yOf(t) + 44; }
      else { const a = this.claw; this.cable.kill(); this.cable = this.claw = null; void a.tween({ y: 460 }, 0.7, 'in').then(() => a.kill()); }
    }
    if (this.hook) { this.hook.angle = Math.sin(clock * 1.6 + t.id) * 5 + (t.load ? 12 : 0); this.hook.y = GROUND + 190 - (t.load ? 40 : 0); }
    this.sign(y, c, float, clock);
    this.hardness();
  }

  /** A badge over the thing, a soft light round it, and a ring that shortens with the time left. */
  private sign(y: R.Yard, c: R.Charge, float: number, clock: number): void {
    const ctx = this.ctx, t = this.t, name = c.q > 0 ? 'plus' : 'minus', own = !!t.mark;
    const want = c.q && t.kind !== 'coil' && !(t.kind === 'furnace' && !R.canAim(y, t)) ? name + (own ? '!' : c.weak ? '~' : '.') : '';
    if (want !== this.badgeIs) {
      this.badgeIs = want; for (const a of [this.badge, this.aura, this.ring]) a?.kill(); this.badge = this.aura = this.ring = null; this.ringIs = '';
      if (want) {
        const s = own ? 58 : c.weak ? 30 : 42, wide = 90 + R.SPEC[t.kind].r * 2;
        this.badge = pic(ctx, name, t.x, this.top, 27, { width: s, height: s });
        if (own) { this.aura = pic(ctx, `aura_${name}`, t.x, this.body.y, 6, { width: wide, height: wide }); this.badge.scaleX = this.badge.scaleY = 1.9; void this.badge.tween({ scaleX: 1, scaleY: 1 }, 0.22, 'back'); }
      }
    }
    const b = this.badge; if (!b) return;
    b.x = this.hook ? this.hook.x : this.body.x; b.y = this.top + float - (c.weak ? 14 : 0);
    if (this.aura) { this.aura.x = this.body.x; this.aura.y = this.body.y; this.aura.alpha = 0.7 + Math.sin(clock * 6 + t.id) * 0.2; }
    if (!own) return;
    const r = `ring_${name}${clamp(Math.ceil((t.left / R.holdTime(y.gear)) * 12), 1, 12)}`;
    if (r !== this.ringIs) { this.ringIs = r; if (this.ring) this.ring.setImage(r); else this.ring = pic(ctx, r, b.x, b.y, 26, { width: 72, height: 72 }); }
    if (this.ring) { this.ring.x = b.x; this.ring.y = b.y; }
  }

  /** Hardness left, shown under the feet once something has taken a knock. */
  private hardness(): void {
    const t = this.t, full = R.SPEC[t.kind].hp;
    if (!full || t.hp > full - 0.1 || t.gone) { for (const a of this.bar) a.kill(); this.bar = []; return; }
    const wide = R.isBoss(t.kind) ? 120 : 46, k = clamp(t.hp / full, 0.02, 1), y = GROUND - 22;
    if (!this.bar.length) this.bar = [[wide + 8, 13, PAL.ink, 6], [wide, 6, '#ffc65a', 3]].map(([width, height, color, radius], i) => this.ctx.world.spawn({ x: 0, y, layer: 25 + i * 0.1, shape: { kind: 'rect', width: width as number, height: height as number, color: color as string, radius: radius as number } }));
    this.bar[0].x = t.x; this.bar[1].scaleX = k; this.bar[1].x = t.x - (wide * (1 - k)) / 2;
  }
}

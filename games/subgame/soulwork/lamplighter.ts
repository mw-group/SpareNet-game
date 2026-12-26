// The lamplighter on the stage: one figure, beside the lamp that is nearest, floating on a cord that is tied to its post. What she says: guide.ts.
// Until her file is there (07, docs/GUIDE.md) she is a plain shape of the same size.

import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import type { Look } from './camera';
import { floats, leaving, present, stand, turned, turns, waits } from './guide';
import { MODELS } from './models';
import type { Near, Who } from './near';
import { DEG, type Body, type Rest, type Spot } from './types';
import type { World } from './world';

/** Metres from which she is not drawn, and where another lamp takes her over. */
const FAR = 32;
/** Heights of the knot at her waist and of the one on the post, how much longer the cord is than its way when she stands, and its half of thickness. */
const WAIST = 1.08, POST = 1.02, SLACK = 0.12, THIN = 0.013;
/** So far away he does not notice that she has come or gone. */
const UNSEEN = 25;
/** How large the light round her lamp is: it must not reach her dress, on which it would have an edge. */
const GLOW = 0.13;
/** From here on her simple form is enough. */
const SIMPLE = 12;
/** What she does as long as a movement of its own has not come: the poses of the first model. */
const POSE: Record<string, string> = { idle: 'lamp', look: 'you', talk: 'you', farewell: 'you' };
/** Seconds she looks after him when he goes. */
const FAREWELL = 2.6;

export class Lamplighter {
  private stage: Stage3D; private near: Near; private root: Thing; private man: Thing | null = null; private afar: Thing | null = null; private plain: Thing; private shade: Thing; private cord: Thing[]; private at: Rest | null = null; private up = -1; /** Which way she is turned, in degrees. */ private way = 0; private time = 0;
  private after = 0; private spoke = false; private passing = 0;
  constructor(stage: Stage3D, near: Near) {
    this.stage = stage; this.near = near; this.root = stage.add(null, { visible: false });
    stage.model('guide-plain', [
      { kind: 'cylinder', radius: 0.36, top: 0.15, height: 0.95, sides: 14, at: [0, 0.58, 0], color: '#e9e6df' }, { kind: 'cylinder', radius: 0.15, top: 0.19, height: 0.42, sides: 12, at: [0, 1.24, 0], color: '#f1eee7' },
      { kind: 'sphere', radius: 0.11, scale: [0.9, 1.15, 0.95], detail: 12, at: [0, 1.6, 0.02], color: '#d9c4ae' }, { kind: 'sphere', radius: 0.13, scale: [1, 1.1, 0.9], detail: 12, at: [0, 1.63, -0.035], color: '#2b2927' },
      { kind: 'cylinder', radius: 0.05, top: 0.12, height: 0.75, sides: 10, at: [0, 1.25, -0.13], color: '#2b2927' }, { kind: 'cylinder', radius: 0.055, height: 0.14, sides: 8, at: [0, 1.16, 0.27], color: '#ffc05a', bright: true },
    ]);
    stage.model('guide-cord', [{ kind: 'cylinder', radius: THIN, height: 1, sides: 6, at: [0, 0, 0.5], turn: [90, 0, 0], color: '#c9bfa9' }]);
    this.plain = stage.add('guide-plain', { parent: this.root }); this.shade = stage.add('shadow', { visible: false }); this.cord = [0, 1].map(() => stage.add('guide-cord', { visible: false }));
    stage.add('glow', { parent: this.plain, y: 1.16, z: 0.27, scale: 0.32 });
  }
  /** What the stage has to fetch for her. */
  who(): Who[] { return this.at && this.here && MODELS.guide ? [{ files: ['guide', 'guide-far'].filter((n) => MODELS[n]), at: this.spot(), folk: true }] : []; }
  strip(file: string): void { if (file === 'guide' && this.man) { this.man.remove(); this.man = null; } if (file === 'guide-far' && this.afar) { this.afar.remove(); this.afar = null; } }
  private spot(): Spot { const [x, y, z] = stand(this.at!); return { x, y, z }; }
  /** She says something in passing, for so long. */
  says(seconds: number): void { this.passing = seconds; }
  /** The lamp she is at. */
  get lamp(): Rest | null { return this.at; }

  /** She is with the lamp nearest to the hero, but does not vanish from one before his eyes. */
  private choose(w: World): void {
    const h = w.hero, d = (r: Rest): number => Math.hypot(r.at[0] - h.x, (r.at[1] - h.y) * 2, r.at[2] - h.z); let best: Rest | null = null;
    for (const a of w.areas) for (const r of a.rests) if (waits(a, r, w.deeds) && (!best || d(r) < d(best))) best = r;
    if (best?.id === this.at?.id && best) { this.at = best; return; } if (this.at && this.root.visible && w.areas.some((a) => a.rests.includes(this.at!)) && best && d(best) > 12) return;
    this.at = best; this.up = -1; if (best) this.way = stand(best)[3];
  }
  /** Whether she is there at all just now. */
  private here = false;
  update(dt: number, w: World, look: Look, speaking: boolean, covered: (b: Pick<Body, 'id' | 'r' | 'x' | 'y' | 'z' | 'lift' | 'tall'>, d: number) => boolean): void {
    this.time += dt; this.choose(w); const on = (it: Thing, v: boolean): void => { if (it.visible !== v) it.visible = v; };
    this.here = present(w.deeds); w.guest = null; const hide = (): void => { if (turns(w.deeds) && !speaking && (!leaving(w.deeds) || !this.at || Math.hypot(w.hero.x - this.at.at[0], w.hero.z - this.at.at[2]) > UNSEEN)) turned(w.deeds); on(this.root, false); on(this.shade, false); for (const c of this.cord) on(c, false); }; if (!this.at) { hide(); return; }
    const [x, y, z, yaw] = stand(this.at), dx = x - look.eye.x, dz = z - look.eye.z, d = Math.hypot(dx, y + 1 - look.eye.y, dz), h = w.hero;
    if (d > FAR || (d > 4 && dx * (look.at.x - look.eye.x) + dz * (look.at.z - look.eye.z) < 0) || covered({ id: -500, r: 0.5, x, y, z, lift: 0, tall: 1.9 }, d)) { hide(); if (this.here && this.at) w.guest = stand(this.at); return; }
    if (this.here) w.guest = [x, y, z];
    const to = floats(w.deeds); this.up = this.up < 0 ? to : this.up + (to - this.up) * (1 - Math.exp(-0.8 * dt));
    // The lighter she is, the more the air moves her.
    const free = this.up / 0.1, feet = y + this.up + Math.sin(this.time * 0.8) * 0.02 * free, sway = Math.sin(this.time * 0.5) * 0.03 * free, sx = x + sway * Math.cos(yaw / DEG), sz = z - sway * Math.sin(yaw / DEG);
    // She floats, so she turns as a whole to whoever is with her, and slowly back when he goes.
    const near = speaking || this.after > 0 || (Math.hypot(h.x - x, h.z - z) < 5 && Math.abs(h.y - y) < 2), goal = near ? Math.atan2(h.x - x, h.z - z) * DEG : yaw; this.way += (((goal - this.way) % 360 + 540) % 360 - 180) * (1 - Math.exp(-(near ? 3 : 1.2) * dt));
    on(this.root, this.here); this.root.x = sx; this.root.y = feet; this.root.z = sz; this.root.ry = this.way;
    on(this.shade, this.here); this.shade.x = sx; this.shade.y = y + 0.03; this.shade.z = sz; const wide = 0.34 - 0.08 * free; this.shade.scale(wide, 1, wide);
    // The cord is taut while she floats, and hangs down a little as she needs it less.
    const [px, py, pz] = this.at.at, a = { x: px, y: py + POST, z: pz }, b = { x: sx, y: feet + WAIST, z: sz }, m = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 - 0.015 - SLACK * (1 - free), z: (a.z + b.z) / 2 };
    // While she is away it hangs from the post, its end on the ground.
    if (!this.here) { m.x = a.x + (x - px) * 0.2; m.z = a.z + (z - pz) * 0.2; m.y = y + 0.02; b.x = a.x + (x - px) * 0.62; b.z = a.z + (z - pz) * 0.62; b.y = y + 0.02; }
    this.tie(this.cord[0], a, m); this.tie(this.cord[1], m, b); for (const c of this.cord) on(c, true);
    if (!this.man && MODELS.guide && this.near.has(['guide'])) this.man = this.lit(this.stage.add('guide', { parent: this.root })); if (!this.afar && MODELS['guide-far'] && this.near.has(['guide-far'])) this.afar = this.lit(this.stage.add('guide-far', { parent: this.root }));
    const far = !!this.afar && (!this.man || (d > SIMPLE && !speaking)); if (this.man) on(this.man, !far); if (this.afar) on(this.afar, far); on(this.plain, !MODELS.guide);
    // Until her file has come there is nobody, and nobody to talk to.
    if (MODELS.guide && !this.man && !this.afar) { on(this.root, false); on(this.shade, false); for (const c of this.cord) on(c, false); w.guest = null; return; }
    this.passing = Math.max(0, this.passing - dt); this.after = Math.max(0, this.after - dt); if (this.spoke && !speaking) this.after = FAREWELL; this.spoke = speaking;
    if (!this.here) return; const clip = speaking || this.passing ? 'talk' : this.after ? 'farewell' : Math.hypot(h.x - x, h.z - z) < 5 && Math.abs(h.y - y) < 2 ? 'look' : 'idle';
    for (const it of [this.man, this.afar]) if (it) { const name = [clip, POSE[clip], 'idle'].find((n) => it.clips.includes(n)); if (name) it.play(name, { loop: clip !== 'farewell', fade: 0.4 }); }
  }
  /** The light round the small lamp in her hands. */
  private lit(it: Thing): Thing { this.stage.add('glow', { parent: it.joint('flame'), scale: GLOW }); return it; }
  private tie(it: Thing, a: Spot, b: Spot): void { const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, flat = Math.hypot(dx, dz); it.x = a.x; it.y = a.y; it.z = a.z; it.ry = Math.atan2(dx, dz) * DEG; it.rx = -Math.atan2(dy, flat) * DEG; it.scale(1, 1, Math.hypot(flat, dy)); }
}

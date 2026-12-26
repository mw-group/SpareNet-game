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
/** Heights of the knot at her waist and of the one on the post, how much longer the cord is than the way between them, and how deep its file hangs (art/air.mjs). */
const WAIST = 1.08, POST = 1.02, SLACK = 0.17, DEEP = 0.25;
/** The air carries her up and down by so much and back, and to the side, and in so many seconds. */
const RISES = 0.055, DRIFTS = 0.045, BOB = 5.2;
/** So far away he does not notice that she has come or gone. */
const UNSEEN = 25;
/** How large the light round her lamp is: it must not reach her dress, on which it would have an edge. */
const GLOW = 0.13;
/** From here on her simple form is enough. */
const SIMPLE = 12;
/** What she does as long as a movement of its own has not come: the poses of the first model. */
const POSE: Record<string, string> = { idle: 'lamp', look: 'you', talk: 'you', farewell: 'you' };
/** Movements that run once, how long, and with which of the ones above they begin. */
const ONCE: Record<string, { long: number; like: 'idle' | 'look' }> = { up: { long: 1.2, like: 'look' }, raise: { long: 2.4, like: 'look' }, nod: { long: 1.8, like: 'look' }, cord: { long: 2.4, like: 'idle' }, sway: { long: 2.6, like: 'look' } };
/** What she does while she talks, one phrase after the other, and how long. */
const TALKS: [string, number][] = [['talk', 8], ['talk2', 9], ['talk3', 9]];
/** Seconds between two breaths of air that lift her to the end of her cord. */
const BREATH = [22, 50];
/** Seconds she looks after him when he goes. */
const FAREWELL = 2.6;

export class Lamplighter {
  private stage: Stage3D; private near: Near; private root: Thing; private man: Thing | null = null; private afar: Thing | null = null; private plain: Thing; private shade: Thing; private cord: Thing; private bent: Thing; private at: Rest | null = null; private up = -1; private time = 0;
  /** What runs once just now and for how much longer; who has only just come and takes his first pose at once. */
  private once = ''; private left = 0; private fresh = new Set<Thing>(); private breath = 30; private turn = 0; private turnT = 0; private met = false;
  private after = 0; private spoke = false; private passing = 0;
  constructor(stage: Stage3D, near: Near) {
    this.stage = stage; this.near = near; this.root = stage.add(null, { visible: false });
    stage.model('guide-plain', [
      { kind: 'cylinder', radius: 0.36, top: 0.15, height: 0.95, sides: 14, at: [0, 0.58, 0], color: '#e9e6df' }, { kind: 'cylinder', radius: 0.15, top: 0.19, height: 0.42, sides: 12, at: [0, 1.24, 0], color: '#f1eee7' },
      { kind: 'sphere', radius: 0.11, scale: [0.9, 1.15, 0.95], detail: 12, at: [0, 1.6, 0.02], color: '#d9c4ae' }, { kind: 'sphere', radius: 0.13, scale: [1, 1.1, 0.9], detail: 12, at: [0, 1.63, -0.035], color: '#2b2927' },
      { kind: 'cylinder', radius: 0.05, top: 0.12, height: 0.75, sides: 10, at: [0, 1.25, -0.13], color: '#2b2927' }, { kind: 'cylinder', radius: 0.055, height: 0.14, sides: 8, at: [0, 1.16, 0.27], color: '#ffc05a', bright: true },
    ]);
    stage.model('guide-cord', [{ kind: 'glb', name: 'cord-bent' }], { twoSided: true });
    this.plain = stage.add('guide-plain', { parent: this.root }); this.shade = stage.add('shadow', { visible: false }); this.cord = stage.add(null, { visible: false }); this.bent = stage.add('guide-cord', { parent: this.cord });
    stage.add('glow', { parent: this.plain, y: 1.16, z: 0.27, scale: 0.32 });
  }
  /** What the stage has to fetch for her. */
  who(): Who[] { return this.at && this.here && MODELS.guide ? [{ files: ['guide', 'guide-far'].filter((n) => MODELS[n]), at: this.spot(), folk: true }] : []; }
  strip(file: string): void { if (file === 'guide' && this.man) { this.man.remove(); this.man = null; } if (file === 'guide-far' && this.afar) { this.afar.remove(); this.afar = null; } }
  private spot(): Spot { const [x, y, z] = stand(this.at!); return { x, y, z }; }
  /** She says something in passing, for so long. */
  says(seconds: number): void { this.passing = seconds; }
  /** One movement that runs once: she lifts her lamp to see who has come back, nods, or a blow goes by that cannot touch her. */
  does(name: 'raise' | 'nod' | 'sway'): void { if (this.root.visible && !(this.once === name && this.left > 0.4)) { this.once = name; this.left = ONCE[name].long; } }
  /** Where she stands, while she is seen. */
  get place(): Spot | null { return this.root.visible && this.here ? { x: this.root.x, y: this.root.y, z: this.root.z } : null; }
  /** The lamp she is at. */
  get lamp(): Rest | null { return this.at; }

  /** She is with the lamp nearest to the hero, but does not vanish from one before his eyes. */
  private choose(w: World): void {
    const h = w.hero, d = (r: Rest): number => Math.hypot(r.at[0] - h.x, (r.at[1] - h.y) * 2, r.at[2] - h.z); let best: Rest | null = null;
    for (const a of w.areas) for (const r of a.rests) if (waits(a, r, w.deeds) && (!best || d(r) < d(best))) best = r;
    if (best?.id === this.at?.id && best) { this.at = best; return; } if (this.at && this.root.visible && w.areas.some((a) => a.rests.includes(this.at!)) && best && d(best) > 12) return;
    this.at = best; this.up = -1;
  }
  /** Whether she is there at all just now. */
  private here = false;
  update(dt: number, w: World, look: Look, speaking: boolean, covered: (b: Pick<Body, 'id' | 'r' | 'x' | 'y' | 'z' | 'lift' | 'tall'>, d: number) => boolean): void {
    this.time += dt; this.choose(w); const on = (it: Thing, v: boolean): void => { if (it.visible !== v) it.visible = v; };
    this.here = present(w.deeds); w.guest = null; const hide = (): void => { if (turns(w.deeds) && !speaking && (!leaving(w.deeds) || !this.at || Math.hypot(w.hero.x - this.at.at[0], w.hero.z - this.at.at[2]) > UNSEEN)) turned(w.deeds); on(this.root, false); on(this.shade, false); on(this.cord, false); }; if (!this.at) { hide(); return; }
    const [x, y, z, yaw] = stand(this.at), dx = x - look.eye.x, dz = z - look.eye.z, d = Math.hypot(dx, y + 1 - look.eye.y, dz), h = w.hero;
    if (d > FAR || (d > 4 && dx * (look.at.x - look.eye.x) + dz * (look.at.z - look.eye.z) < 0) || covered({ id: -500, r: 0.5, x, y, z, lift: 0, tall: 1.9 }, d)) { hide(); if (this.here && this.at) w.guest = stand(this.at); return; }
    if (this.here) w.guest = [x, y, z];
    const to = floats(w.deeds); this.up = this.up < 0 ? to : this.up + (to - this.up) * (1 - Math.exp(-0.8 * dt));
    // She is as light as air: it lifts her and lets her down again, never quite evenly, and never as far as the ground as long as it has any hold on her.
    const free = this.up / 0.1, air = Math.min(1, this.up / 0.02), beat = this.time * 2 * Math.PI / BOB, wave = (t: number): number => 0.8 * Math.sin(t) + 0.2 * Math.sin(t * 0.43 + 1), feet = y + this.up + RISES * air * (1 + wave(beat)), sway = Math.sin(beat * 0.61) * DRIFTS * air, sx = x + sway * Math.cos(yaw / DEG), sz = z - sway * Math.sin(yaw / DEG);
    // She never turns to him: she stands as the map says, whoever comes and wherever he goes.
    on(this.root, this.here); this.root.x = sx; this.root.y = feet; this.root.z = sz; this.root.ry = yaw;
    on(this.shade, this.here); this.shade.x = sx; this.shade.y = y + 0.03; this.shade.z = sz; const wide = 0.34 - 0.08 * free; this.shade.scale(wide, 1, wide);
    // The cord hangs in a bow from knot to knot and swings after her, a little late; a breath of air that lifts her to its end draws it tight for a moment.
    const [px, py, pz] = this.at.at, a = { x: px, y: py + POST, z: pz }, b = { x: sx, y: feet + WAIST, z: sz }, way = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), gone = this.once === 'cord' && this.left ? ONCE.cord.long - this.left : 9, tight = Math.exp(-(((gone - 0.75) / 0.4) ** 2));
    let hang = Math.sqrt(0.375 * SLACK * way) * (1 - 0.7 * tight) - 0.035 * air * Math.cos(beat - 0.7), swing = 24 * air * Math.sin(beat * 0.61 - 0.9) + 9 * Math.sin(this.time * 1.7);
    // While she is away it hangs from the post, its end on the ground.
    if (!this.here) { b.x = a.x + (x - px) * 0.62; b.z = a.z + (z - pz) * 0.62; b.y = y + 0.02; hang = 0.2; swing = 0; }
    this.tie(a, b, hang, swing); on(this.cord, true);
    if (!this.man && MODELS.guide && this.near.has(['guide'])) this.man = this.lit(this.stage.add('guide', { parent: this.root })); if (!this.afar && MODELS['guide-far'] && this.near.has(['guide-far'])) this.afar = this.lit(this.stage.add('guide-far', { parent: this.root }));
    const far = !!this.afar && (!this.man || (d > SIMPLE && !speaking)); if (this.man) on(this.man, !far); if (this.afar) on(this.afar, far); on(this.plain, !MODELS.guide);
    // Until her file has come there is nobody, and nobody to talk to.
    if (MODELS.guide && !this.man && !this.afar) { on(this.root, false); on(this.shade, false); on(this.cord, false); w.guest = null; return; }
    this.passing = Math.max(0, this.passing - dt); this.after = Math.max(0, this.after - dt); if (this.spoke && !speaking) this.after = FAREWELL; this.spoke = speaking;
    if (!this.here) return; const by = Math.hypot(h.x - x, h.z - z) < 5 && Math.abs(h.y - y) < 2, down = to <= 0.001;
    if (speaking || this.passing) { if ((this.turnT -= dt) <= 0) { this.turn = (this.turn + 1) % TALKS.length; this.turnT = TALKS[this.turn][1]; } } else { this.turn = TALKS.length - 1; this.turnT = 0; }
    const base = speaking || this.passing ? TALKS[this.turn][0] : this.after ? 'farewell' : by ? 'look' : 'idle';
    // She raises her head when he comes; now and then a breath of air lifts her while she waits. Standing on the ground nothing of this moves her.
    if (by && !this.met && base === 'look' && !this.left) { this.once = 'up'; this.left = ONCE.up.long; } this.met = by;
    if (base === 'idle' && !down && (this.breath -= dt) <= 0) { this.breath = BREATH[0] + Math.random() * (BREATH[1] - BREATH[0]); this.once = 'cord'; this.left = ONCE.cord.long; }
    this.left = Math.max(0, this.left - dt); if (this.left && ((base !== 'look' && ONCE[this.once].like === 'look' && this.once !== 'nod' && !(this.once === 'raise' && speaking)) || (base !== 'idle' && ONCE[this.once].like === 'idle') || (down && this.once !== 'nod'))) this.left = 0;
    w.guestDoes = this.left ? this.once : base;
    for (const it of [this.man, this.afar]) if (it) {
      const simple = base.replace(/\d$/, ''), names = [...(this.left ? [this.once] : []), ...(down ? ['ground-' + simple] : []), base, simple, POSE[simple], 'idle'], name = names.find((n) => it.clips.includes(n)); if (!name) continue;
      // Else she would come out of the spread arms in which the file keeps her.
      it.play(name, { loop: !ONCE[name] && name !== 'farewell', fade: this.fresh.delete(it) ? 0 : 0.4 });
    }
  }
  /** The light round the small lamp in her hands. */
  private lit(it: Thing): Thing { this.fresh.add(it); this.stage.add('glow', { parent: it.joint('flame'), scale: GLOW }); return it; }
  private tie(a: Spot, b: Spot, hang: number, swing: number): void { const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, flat = Math.hypot(dx, dz), it = this.cord; it.x = a.x; it.y = a.y; it.z = a.z; it.ry = Math.atan2(dx, dz) * DEG; it.rx = -Math.atan2(dy, flat) * DEG; this.bent.rz = swing; this.bent.scale(1, hang / DEEP, Math.hypot(flat, dy)); }
}

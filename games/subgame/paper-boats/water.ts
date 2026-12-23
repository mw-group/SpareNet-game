// The stream on the screen: grows ahead of the camera, moves boats, ducks, foam and light.
import type { Ctx } from '../../../engine/api/core';
import type { Effect, Fx, Tune } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { SPRAY, STEAM, splash } from './effects';
import { LIGHT, MOODS, fallModel, makeModels, reach, spotModel } from './look';
import { duckAt, flowAt, markAt, type Bar, type Race, type Stream } from './rules';

const DEG = 180 / Math.PI;
const FAR = 78;
interface Held { thing: Thing; end: number; bar?: Bar; model?: string; more?: Thing[] }
/** A patch of foam left behind a boat. */
interface Bit { thing: Thing; life: number; long: number; grow: number }
interface Hull { joint: Thing; paper: Thing; dream: Thing; tilt: number; dip: number; hop: number; y: number; foam: number; stage: number }

export class Water {
  readonly stage: Stage3D;
  private held: Held[] = [];
  private queue: { s: number; make: () => Held[] }[] = [];
  private hulls: Hull[] = [];
  private arrow: Thing;
  private bits: Bit[] = [];
  private free: Thing[] = [];
  private streaks: { thing: Thing; s: number; x: number }[] = [];
  private time = 0;
  private cam: { x: number; turn: number; y: number } | null = null;

  constructor(private ctx: Ctx, private t: Stream, mood: number, private race: Race, private fire: Fx) {
    const s = (this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT }));
    makeModels(s);
    // Lengths of ten metres, cut where the stream falls.
    const cuts = [...new Set([...Array.from({ length: Math.ceil((t.marks.length - 1) / 10) }, (_, i) => i * 10), ...t.falls.map((f) => f.s), t.marks.length - 2])].sort((a, b) => a - b);
    cuts.slice(0, -1).forEach((a, i) => {
      const b = cuts[i + 1];
      for (const side of [0, -1, 1] as const) this.queue.push({ s: a, make: () => { const name = `reach${a}/${side}`, lamps = reach(s, name, t, a, b, mood, side); return [{ thing: this.put(name, a, 0), end: b, more: lamps ? [this.put(name + 'lamps', a, 0)] : [] }]; } });
    });
    t.spots.forEach((p, i) => this.queue.push({ s: p.s, make: () => { spotModel(s, 'spot' + i, t, i); const list: Held[] = [{ thing: this.put('spot' + i, p.s, 0), end: p.s + p.len }]; if (p.sun) list.push({ thing: this.put(`spot${i}rays`, p.s, 0), end: p.s + p.len }); return list; } }));
    t.falls.forEach((f, i) => this.queue.push({ s: f.s - 8, make: () => { const m = markAt(t, f.s - 0.5); fallModel(s, 'fall' + i, m.half, f.x, f.hw); return [{ thing: this.put('fall' + i, f.s - 0.5, 0, 0, true), end: f.s + 3 }]; } }));
    t.bars.forEach((b, i) => this.queue.push({ s: b.s, make: () => {
      const thing = this.put(b.kind, b.s, b.x);
      thing.scale(b.kind === 'duck' ? 1 : b.r); if (b.kind !== 'duck') thing.ry = (b.phase * 60) % 360;
      return [{ thing, end: b.s + 2, bar: b, more: b.kind === 'pad' && i % 3 === 0 ? [this.put('padFlower', b.s, b.x)] : [] }];
    } }));
    this.queue.push({ s: t.finish, make: () => [{ thing: this.put('goal', t.finish, 0, 0, true), end: t.finish + 3 }] });
    this.queue.sort((a, b) => a.s - b.s);
    race.boats.forEach((_, i) => {
      const joint = s.add(null), paper = s.add(`+boat${i}-0`, { parent: joint });
      s.add('crew' + i, { parent: joint, y: 0.12, z: -1.02, scale: 1.1 }); s.add('shine', { parent: joint, y: 0.02, scale: 1 });
      const dream = s.add('dream', { y: 1.5, visible: false });
      this.hulls.push({ joint, paper, dream, tilt: 0, dip: 0, hop: 0, y: 0, foam: 0, stage: 0 });
    });
    this.arrow = s.add('arrow');
    for (let i = 0; i < 44; i++) this.streaks.push({ thing: s.add('streak'), s: -99, x: 0 });
  }

  /** Put a model on the water at s, x. `along` turns it with the stream. */
  private put(model: string, s: number, x: number, y = 0, along = false): Thing {
    const m = markAt(this.t, s), thing = this.stage.add(model);
    thing.x = m.x + Math.cos(m.turn) * x; thing.z = m.z - Math.sin(m.turn) * x; thing.y = m.y + y;
    if (along) thing.ry = m.turn * DEG;
    return thing;
  }
  private set(thing: Thing, s: number, x: number, y: number, turn = 0): void {
    const m = markAt(this.t, s);
    thing.x = m.x + Math.cos(m.turn) * x; thing.z = m.z - Math.sin(m.turn) * x; thing.y = m.y + y; thing.ry = (m.turn + turn) * DEG;
  }

  /** `dreams` says who is making a mistake, `eye` which boat the camera follows. */
  update(dt: number, dreams: boolean[], eye = 0, wide = 0): void {
    this.time += dt;
    const { t, race } = this, { random } = this.ctx, me = race.boats[eye], limit = t.marks.length - 3;
    // After the first picture only one new piece a frame, so that the game never stops for a moment.
    for (let n = this.held.length ? 1 : 999; n > 0 && this.queue.length && this.queue[0].s < me.s + FAR; n--) this.held.push(...this.queue.shift()!.make());
    this.held = this.held.filter((h) => {
      if (h.end < me.s - 14) { h.thing.remove(); h.more?.forEach((q) => q.remove()); return false; }
      const b = h.bar;
      if (b?.kind === 'duck') { const right = Math.cos(race.time * 0.75 + b.phase) > 0; this.set(h.thing, b.s, duckAt(b, race.time), Math.sin(this.time * 3) * 0.05, ((right ? 1 : -1) * Math.PI) / 2.3); }
      else if (b?.kind === 'pad') h.thing.y = markAt(t, b.s).y + Math.sin(this.time * 1.6 + b.phase) * 0.03;
      return true;
    });

    race.boats.forEach((b, i) => {
      const h = this.hulls[i], s = Math.min(b.s, limit), m = markAt(t, s);
      if (h.y === 0) h.y = m.y;
      // A boat drops over the edge of a fall in an arc.
      if (h.y > m.y + 0.02) { h.hop += 16 * dt; h.y = Math.max(m.y, h.y - h.hop * dt); } else { if (h.hop > 2) this.show(splash(i === eye ? 1.2 : 0.6), i, 0.1); h.hop = 0; h.y = m.y; }
      h.dip += (b.wet * 0.2 - h.dip) * Math.min(1, dt * 3);
      h.tilt += (b.vx * 5 - h.tilt) * Math.min(1, dt * 8);
      const rough = b.on === 'white' ? 3 : 1;
      this.set(h.joint, s, b.x, h.y - m.y - 0.02 - h.dip + Math.sin(this.time * 3.1 + i * 2) * 0.04 * rough, Math.atan2(b.vx, Math.max(5, b.v)));
      h.joint.rz = -h.tilt + Math.sin(this.time * 2.3 + i) * 2 * rough; h.joint.rx = Math.sin(this.time * 2.7 + i * 1.3) * 2.5 * rough + h.hop * 3;
      const k = b.wet < 0.3 ? 0 : b.wet < 0.65 ? 1 : 2;
      if (k !== h.stage) { h.stage = k; h.paper.model(`+boat${i}-${k}`); }
      h.dream.visible = !!dreams[i] && !b.time;
      if (h.dream.visible) { this.set(h.dream, s, b.x + 0.2, h.y - m.y + 1.5 + Math.sin(this.time * 5) * 0.06); }
      h.foam -= dt * b.v;
      if (h.foam < 0 && Math.abs(b.s - me.s) < 45) {
        h.foam = 1.1;
        this.foam(b.s - 0.9, b.x + random.range(-0.25, 0.25), b.wake || b.on === 'white' ? 1.4 : 1);
        if (b.on === 'white') this.show(SPRAY, i, 0.2, { scale: i === eye ? 1 : 0.6 });
        if (b.on === 'sun' && b.wet > 0.05) this.show(STEAM, i, 0.6, { scale: i === eye ? 1 : 0.6 });
      }
    });
    const mine = this.hulls[eye].joint;
    this.arrow.x = mine.x; this.arrow.y = mine.y + 2.25 + Math.sin(this.time * 4) * 0.1; this.arrow.z = mine.z; this.arrow.ry = this.cam ? this.cam.turn * DEG : 0; this.arrow.visible = !me.time;

    for (const q of this.streaks) {
      if (q.s < me.s - 8 || q.s > me.s + 60) {
        q.s = me.s + (q.s < -50 ? random.range(-6, 58) : random.range(45, 58));
        const m = markAt(t, q.s);
        q.x = random.chance(0.6) ? m.flow + random.range(-1.2, 1.2) : random.range(-m.half + 0.5, m.half - 0.5);
        q.thing.scale(1, 1, 0.5);
      }
      const m = markAt(t, q.s), v = flowAt(m, q.x);
      q.s += v * dt;
      q.thing.visible = q.s < limit;
      this.set(q.thing, Math.min(q.s, limit), q.x, 0.015);
      q.thing.scale(1, 1, v / 4.5);
    }
    this.bits = this.bits.filter((b) => {
      b.life -= dt;
      const f = b.life / b.long;
      b.thing.scale(b.grow * (1.6 - f) * Math.min(1, f * 2.5) + 0.01);
      if (b.life > 0) return true;
      b.thing.visible = false; this.free.push(b.thing);
      return false;
    });

    // The camera stays behind and turns a little later than the stream.
    const at = Math.min(me.s, limit), ahead = markAt(t, Math.min(at + 6, limit)), m = markAt(t, at), x = me.x * 0.75;
    this.cam ??= { x, turn: ahead.turn, y: m.y };
    const c = this.cam, soft = Math.min(1, dt * 5);
    c.x += (x - c.x) * soft; c.turn += (ahead.turn - c.turn) * Math.min(1, dt * 3.2); c.y += (this.hulls[eye].y - c.y) * Math.min(1, dt * 4);
    const px = m.x + Math.cos(m.turn) * c.x, pz = m.z - Math.sin(m.turn) * c.x, turn = c.turn + wide * 2.4, back = 8.6 - wide * 2.6, up = 6.1 - wide * 2.6, sin = Math.sin(turn), cos = Math.cos(turn), to = 5.5 * (1 - wide);
    this.stage.view.fov = 62;
    this.stage.view.look({ x: px - sin * back, y: c.y + up, z: pz - cos * back }, { x: px + sin * to, y: c.y + 0.6 - wide * 1.4, z: pz + cos * to });
  }

  private foam(s: number, x: number, grow: number): void {
    const m = markAt(this.t, Math.max(0, s)), thing = this.free.pop() ?? this.stage.add('foam');
    thing.visible = true; thing.scale(0.01);
    thing.x = m.x + Math.cos(m.turn) * x; thing.y = m.y + 0.03; thing.z = m.z - Math.sin(m.turn) * x;
    this.bits.push({ thing, life: 0.9, long: 0.9, grow });
  }
  /** Play an effect at a boat, smaller the further away it is. */
  show(effect: Effect, i: number, up = 0.4, tune: Tune = {}): void {
    const p = this.screen(i, up), far = Math.max(0, this.race.boats[i].s - this.race.boats[0].s);
    if (p && far < 40) this.fire.burst(effect, p.x, p.y, { ...tune, scale: (tune.scale ?? 1) * Math.min(1, 9 / (8 + far)) });
  }
  /** Where a boat is on the screen. */
  screen(i: number, up = 1): { x: number; y: number } | null { const j = this.hulls[i].joint; return this.stage.toScreen(j.x, j.y + up, j.z); }
}

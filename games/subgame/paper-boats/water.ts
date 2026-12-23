// The stream on the screen: grows ahead of the camera, moves boats, ducks, foam and light.
import type { Ctx } from '../../../engine/api/core';
import type { Effect, Fx, Tune } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { DRAFT, FEATHERS, GRASS, RING, SPRAY, STEAM, splash } from './effects';
import { LIGHT, MOODS, fallModel, makeModels, reach, spotModel } from './look';
import { duckAt, flowAt, markAt, type Bar, type Boat, type News, type Race, type Stream } from './rules';
import { hear } from './sounds';

const DEG = 180 / Math.PI;
const FAR = 78;
interface Held { thing: Thing; end: number; bar?: Bar; more?: Thing[]; /** A duck: which way it looks, and seconds left of flapping. A pad: how far it is pressed down, and where. */ look?: number; fright?: number; down?: number; tipX?: number; tipZ?: number }
/** A patch of foam left behind a boat. */
interface Bit { thing: Thing; life: number; long: number; grow: number }
/** `act` is what the crew does for a moment, `jolt` the seconds since the last knock and `from` its side. */
interface Hull { crew: Thing; act: { clip: string; left: number } | null; jolt: number; from: number; draft: number; pull: number; ahead: boolean; joint: Thing; paper: Thing; dream: Thing; tilt: number; dip: number; hop: number; y: number; foam: number; stage: number }

export class Water {
  readonly stage: Stage3D;
  private held: Held[] = [];
  private queue: { s: number; make: () => Held[] }[] = [];
  private hulls: Hull[] = [];
  private arrows: Thing[];
  private bits: Bit[] = [];
  private free: Thing[] = [];
  private streaks: { thing: Thing; s: number; x: number }[] = [];
  private time = 0;
  /** Whether the strokes of the own boat are heard: in a race, not behind the title. */
  sounding = false;
  private stroke = 0;
  private goal: Held | null = null;
  /** Seconds since the first boat went under the flags. */
  private won = -1;
  private cams: ({ x: number; turn: number; y: number } | null)[] = [];

  /**
   * `eyes` are the boats that the viewers follow: one, or two with the screen cut into an upper and a lower half.
   * `turned`: the upper half stands on its head, for two who sit face to face.
   */
  constructor(private ctx: Ctx, private t: Stream, mood: number, private race: Race, private fire: Fx, readonly eyes: number[] = [0], private turned = false) {
    const s = (this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT }));
    makeModels(s);
    if (eyes.length > 1) s.split('rows');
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
    this.queue.push({ s: t.finish, make: () => [(this.goal = { thing: this.put('goal', t.finish, 0, 0, true), end: t.finish + 3 })] });
    this.queue.sort((a, b) => a.s - b.s);
    race.boats.forEach((_, i) => {
      const joint = s.add(null), paper = s.add(`+boat${i}-0`, { parent: joint });
      const crew = s.add('crew' + i, { parent: joint, y: 0.12, z: -1.02, scale: 1.1 }); s.add('shine', { parent: joint, y: 0.02, scale: 1 });
      const dream = s.add('dream', { y: 1.5, visible: false });
      this.hulls.push({ crew, act: null, jolt: 9, from: 1, draft: 0, pull: 0, ahead: false, joint, paper, dream, tilt: 0, dip: 0, hop: 0, y: 0, foam: 0, stage: 0 });
    });
    this.arrows = eyes.map((i) => s.add('arrow' + i));
    for (let i = 0; i < 8 * eyes.length; i++) this.streaks.push({ thing: s.add('streak' + (i % 3)), s: -99, x: 0 });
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

  /** The nearest of the followed boats. */
  private near(s: number): Boat { const { boats } = this.race, [a, b = a] = this.eyes; return Math.abs(boats[b].s - s) < Math.abs(boats[a].s - s) ? boats[b] : boats[a]; }

  /** `dreams` says who is making a mistake, `wide` (0 to 1, for each viewer) how far the camera has gone round to look at who arrived. */
  update(dt: number, dreams: boolean[], wide: number[] = []): void {
    this.time += dt;
    const { t, race } = this, { random } = this.ctx, { eyes } = this, all = eyes.map((i) => race.boats[i].s), first = Math.max(...all), last = Math.min(...all), limit = t.marks.length - 3;
    // After the first picture only one new piece a frame, so that the game never stops for a moment.
    for (let n = this.held.length ? 1 : 999; n > 0 && this.queue.length && this.queue[0].s < first + FAR; n--) this.held.push(...this.queue.shift()!.make());
    this.held = this.held.filter((h) => {
      if (h.end < last - 14) { h.thing.remove(); h.more?.forEach((q) => q.remove()); if (h === this.goal) this.goal = null; return false; }
      const b = h.bar;
      if (b?.kind === 'duck') {
        // It turns round at the end of its way, and flaps when a boat runs into it.
        const way = Math.cos(race.time * 0.75 + b.phase) > 0 ? 1 : -1;
        h.look = (h.look ?? way) + (way - (h.look ?? way)) * Math.min(1, dt * 4);
        h.fright = Math.max(0, (h.fright ?? 0) - dt);
        this.set(h.thing, b.s, duckAt(b, race.time), Math.sin(this.time * 3) * 0.05, (h.look * Math.PI) / 2.3);
        h.thing.play(h.fright ? 'flap' : 'swim', { loop: !h.fright, fade: 0.12 });
      } else if (b?.kind === 'pad') {
        // A boat on it presses it under, on the side where the boat is.
        const on = race.boats.find((o) => Math.hypot(o.s - b.s, o.x - b.x) < b.r + 0.75), soft = Math.min(1, dt * (on ? 9 : 3.5));
        h.down = (h.down ?? 0) + ((on ? 1 : 0) - (h.down ?? 0)) * soft;
        h.tipX = (h.tipX ?? 0) + ((on ? (on.x - b.x) / b.r : 0) - (h.tipX ?? 0)) * soft; h.tipZ = (h.tipZ ?? 0) + ((on ? (on.s - b.s) / b.r : 0) - (h.tipZ ?? 0)) * soft;
        const wave = Math.sin(this.time * 1.6 + b.phase);
        for (const q of [h.thing, ...(h.more ?? [])]) { q.y = markAt(t, b.s).y + wave * 0.03 - h.down * 0.13; q.rx = h.tipZ * 11; q.rz = -h.tipX * 11 + wave * 1.5; }
      }
      return true;
    });

    race.boats.forEach((b, i) => {
      const h = this.hulls[i], s = Math.min(b.s, limit), m = markAt(t, s);
      if (h.y === 0) h.y = m.y;
      // A boat drops over the edge of a fall in an arc.
      if (h.y > m.y + 0.02) { h.hop += 16 * dt; h.y = Math.max(m.y, h.y - h.hop * dt); } else { if (h.hop > 2) this.show(splash(eyes.includes(i) ? 1.2 : 0.6), i, 0.1); h.hop = 0; h.y = m.y; }
      h.dip += (b.wet * 0.2 - h.dip) * Math.min(1, dt * 3);
      h.tilt += (b.vx * 5 - h.tilt) * Math.min(1, dt * 8);
      const rough = b.on === 'white' ? 3 : 1;
      // A knock tips the boat over to one side and lets it swing out, and the paper gives a little.
      h.jolt += dt;
      const swing = h.jolt < 1.6 ? Math.sin(h.jolt * 7.5) * Math.exp(-2.6 * h.jolt) * 17 * h.from : 0, give = h.jolt < 0.3 ? Math.sin((h.jolt / 0.3) * Math.PI) : 0;
      h.paper.scale(1 + give * 0.05, 1 - give * 0.08, 1 - give * 0.12);
      this.set(h.joint, s, b.x, h.y - m.y - 0.02 - h.dip + Math.sin(this.time * 3.1 + i * 2) * 0.04 * rough, Math.atan2(b.vx, Math.max(5, b.v)));
      h.joint.rz = -h.tilt + swing + Math.sin(this.time * 2.3 + i) * 2 * rough; h.joint.rx = Math.sin(this.time * 2.7 + i * 1.3) * 2.5 * rough + h.hop * 3;
      this.crew(dt, i);
      const k = b.wet < 0.3 ? 0 : b.wet < 0.65 ? 1 : 2;
      if (k !== h.stage) { h.stage = k; h.paper.model(`+boat${i}-${k}`); }
      h.dream.visible = !!dreams[i] && !b.time;
      if (h.dream.visible) { this.set(h.dream, s, b.x + 0.2, h.y - m.y + 1.5 + Math.sin(this.time * 5) * 0.06); }
      h.foam -= dt * b.v;
      if (h.foam < 0 && Math.abs(b.s - this.near(b.s).s) < 45) {
        // The others leave fewer patches, but larger ones.
        const own = eyes.includes(i);
        h.foam = own ? 1.1 : 1.9;
        this.foam(b.s - 0.9, b.x + random.range(-0.25, 0.25), (b.wake || b.on === 'white' ? 1.4 : 1) * (own ? 1 : 1.3));
        if (b.on === 'white') this.show(SPRAY, i, 0.2, { scale: eyes.includes(i) ? 1 : 0.6 });
        if (b.on === 'sun' && b.wet > 0.05) this.show(STEAM, i, 0.6, { scale: eyes.includes(i) ? 1 : 0.6 });
      }
    });
    this.arrows.forEach((a, k) => { const mine = this.hulls[eyes[k]].joint; a.x = mine.x; a.y = mine.y + 2.25 + Math.sin(this.time * 4) * 0.1; a.z = mine.z; a.ry = (this.cams[k]?.turn ?? 0) * DEG; a.visible = !race.boats[eyes[k]].time; });

    if (this.won < 0) { if (race.boats.some((b) => b.time)) this.won = 0; } else this.won += dt;
    if (this.goal && this.won >= 0) this.goal.thing.rx = Math.sin(this.won * 5) * 8 * Math.exp(-1.1 * this.won);

    this.streaks.forEach((q, i) => {
      const me = race.boats[eyes[i % eyes.length]];
      if (q.s < me.s - 8 || q.s > me.s + 60) {
        q.s = me.s + (q.s < -50 ? random.range(-6, 58) : random.range(45, 58));
        const m = markAt(t, q.s);
        q.x = random.chance(0.6) ? m.flow + random.range(-1.2, 1.2) : random.range(-m.half + 1.4, m.half - 1.4);
        q.thing.scale(1, 1, 0.5);
      }
      const m = markAt(t, q.s), v = flowAt(m, q.x);
      q.s += v * dt;
      q.thing.visible = q.s < limit;
      this.set(q.thing, Math.min(q.s, limit), q.x, 0.015);
      q.thing.scale(1, 1, v / 4.5);
    });
    this.bits = this.bits.filter((b) => {
      b.life -= dt;
      const f = b.life / b.long;
      b.thing.scale(b.grow * (1.6 - f) * Math.min(1, f * 2.5) + 0.01);
      if (b.life > 0) return true;
      b.thing.visible = false; this.free.push(b.thing);
      return false;
    });

    eyes.forEach((_, k) => this.follow(dt, k, wide[k] ?? 0, limit));
  }

  /** The camera stays behind and turns a little later than the stream. */
  private follow(dt: number, k: number, wide: number, limit: number): void {
    const { t, race, eyes } = this, me = race.boats[eyes[k]], two = eyes.length > 1, view = this.stage.views[k];
    const at = Math.min(me.s, limit), ahead = markAt(t, Math.min(at + 6, limit)), m = markAt(t, at), x = me.x * 0.75;
    const c = (this.cams[k] ??= { x, turn: ahead.turn, y: m.y }), soft = Math.min(1, dt * 5);
    c.x += (x - c.x) * soft; c.turn += (ahead.turn - c.turn) * Math.min(1, dt * 3.2); c.y += (this.hulls[eyes[k]].y - c.y) * Math.min(1, dt * 4);
    const px = m.x + Math.cos(m.turn) * c.x, pz = m.z - Math.sin(m.turn) * c.x, turn = c.turn + wide * 2.4, back = (two ? 6.8 : 8.6) - wide * 2.6, up = (two ? 4.7 : 6.1) - wide * 2.6, sin = Math.sin(turn), cos = Math.cos(turn), to = 5.5 * (1 - wide);
    view.fov = two ? 52 : 62;
    view.roll = this.turned && k === 0 ? 180 : 0;
    view.look({ x: px - sin * back, y: c.y + up, z: pz - cos * back }, { x: px + sin * to, y: c.y + 0.6 - wide * 1.4, z: pz + cos * to });
  }

  /** What the one in the boat does: rests before the start, rows, steers, shivers when soaked, looks at who comes past. */
  private crew(dt: number, i: number): void {
    const { race } = this, b = race.boats[i], own = this.eyes.includes(i), me = own ? b : this.near(b.s), h = this.hulls[i];
    if (h.act && (h.act.left -= dt) <= 0) h.act = null;
    if (!own) {
      const ahead = b.s > me.s;
      if (ahead !== h.ahead && race.time > 1.5 && !me.time && Math.abs(b.x - me.x) < 4) {
        // One goes past the other: both turn their heads.
        const right = b.x > me.x, mine = this.hulls[race.boats.indexOf(me)];
        mine.act ??= { clip: right ? 'glanceR' : 'glanceL', left: 0.95 }; h.act ??= { clip: right ? 'glanceL' : 'glanceR', left: 0.95 };
      }
      h.ahead = ahead;
    }
    const near = Math.abs(b.s - me.s) < 40, size = own ? 1 : 0.6, hard = Math.abs(b.vx) > 1.6;
    h.draft = b.wake && !b.time ? h.draft + dt : 0;
    if (h.draft > 0.15 && near) { h.draft = 0.03; this.show(DRAFT, i, 0.5, { scale: size }); }
    h.pull -= dt;
    if (hard && h.pull < 0 && near && !b.time) { h.pull = 0.8; this.show(RING, i, 0, { scale: size * 0.8 }, -Math.sign(b.vx) * 1.1); }
    const clip = b.time ? 'cheer' : h.act ? h.act.clip : race.time === 0 ? 'wait' : hard ? (b.vx > 0 ? 'right' : 'left') : b.wet > 0.65 ? 'cold' : 'row';
    const speed = clip === 'row' ? 0.7 + b.v / 18 : 1;
    h.crew.play(clip, { loop: !h.act || !!b.time, fade: 0.14, speed });
    // The leaves of the own boat are heard, once in each stroke.
    if (i === this.eyes[0] && this.sounding && clip === 'row' && (this.stroke += (dt * speed) / 0.95) >= 1) { this.stroke %= 1; hear(this.ctx, 'row', { volume: 0.5 }); }
  }
  /** Something happened to a boat: who sits in it and what was hit show it. */
  react(n: News): void {
    if (n.what === 'finish' || n.what === 'glide') return;
    const b = this.race.boats[n.boat], h = this.hulls[n.boat], hit = (q: Hull, from: number, much = 0): void => { q.jolt = much; q.from = from; q.act = { clip: 'hit', left: 0.75 }; };
    if (n.what === 'pad') { this.show(RING, n.boat, 0.1); return; }
    if (n.what === 'knock') {
      // Side by side they touch again and again: one answer a second is enough.
      if (h.jolt < 1 || this.hulls[n.other].jolt < 1) return;
      const o = this.race.boats[n.other], side = o.x > b.x ? 1 : -1;
      h.jolt = this.hulls[n.other].jolt = 0; h.from = side; this.hulls[n.other].from = -side;
      h.act = { clip: side > 0 ? 'glanceR' : 'glanceL', left: 0.95 }; this.hulls[n.other].act = { clip: side > 0 ? 'glanceL' : 'glanceR', left: 0.95 };
      this.show(RING, n.boat, 0.2, {}, side * 0.5);
      return;
    }
    hit(h, b.vx >= 0 ? -1 : 1);
    if (n.what === 'bank') this.show(GRASS, n.boat, 0.4, {}, Math.sign(b.x) * 0.7);
    if (n.what !== 'bump') return;
    const duck = this.held.find((q) => q.bar?.kind === 'duck' && Math.abs(q.bar.s - b.s) < 2.5);
    if (duck && !duck.fright) { duck.fright = 1.2; this.show(FEATHERS, n.boat, 0.8); }
  }

  private foam(s: number, x: number, grow: number): void {
    const m = markAt(this.t, Math.max(0, s)), thing = this.free.pop() ?? this.stage.add('foam');
    thing.visible = true; thing.scale(0.01);
    thing.x = m.x + Math.cos(m.turn) * x; thing.y = m.y + 0.03; thing.z = m.z - Math.sin(m.turn) * x;
    this.bits.push({ thing, life: 0.9, long: 0.9, grow });
  }
  /** Play an effect at a boat, smaller the further away it is. */
  show(effect: Effect, i: number, up = 0.4, tune: Tune = {}, side = 0): void {
    this.eyes.forEach((eye, k) => {
      const p = this.screen(i, up, side, k), far = Math.max(0, this.race.boats[i].s - this.race.boats[eye].s), two = this.eyes.length > 1;
      // With two viewers it stays in its half, and stands on its head where the picture does.
      if (!p || far >= 40 || (two && (k ? p.y > -30 : p.y < 30))) return;
      this.fire.burst(effect, p.x, p.y, { ...tune, angle: (tune.angle ?? 0) + (this.turned && !k ? 180 : 0), scale: (tune.scale ?? 1) * (two ? 0.7 : 1) * Math.min(1, 9 / (8 + far)) });
    });
  }
  /** Where a boat is on the screen, or a place `side` metres to the right of it. */
  screen(i: number, up = 1, side = 0, view = 0): { x: number; y: number } | null { const j = this.hulls[i].joint, a = j.ry / DEG; return this.stage.toScreen(j.x + Math.cos(a) * side, j.y + up, j.z - Math.sin(a) * side, view); }
}

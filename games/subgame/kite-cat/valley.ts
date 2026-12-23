// The valley on the screen: grows ahead of the kite, moves the air marks, the cat and the camera.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { LIGHT, MOODS, TILE, airModel, makeModels, ridgeModel } from './look';
import { CEILING, EDGE, SINK, balloonY, type Air, type Fish, type Flight, type Ridge } from './rules';

const FAR = 104;
interface Held { things: Thing[]; end: number; tick?: (time: number) => void }
interface Mark { thing: Thing; air: Air; x: number; z: number; y: number }

export class Valley {
  readonly stage: Stage3D;
  private held: Held[] = [];
  private queue: { z: number; make: () => Held }[] = [];
  private tiles: Thing[] = [];
  private marks: Mark[] = [];
  private root: Thing;
  private kite: Thing;
  private tail: Thing;
  private bows: Thing[];
  private shadow: Thing;
  private sparks: { thing: Thing; x: number; y: number; z: number; vx: number; vy: number; vz: number; life: number }[] = [];
  private spare: Thing[] = [];
  private lean = 0;
  private pitch = 0;
  private time = 0;
  /** The camera: every value is eased twice, so it never starts or stops suddenly. */
  private eye: { x: number; y: number; z: number; v: number; wx: number; wy: number } | null = null;

  constructor(private ctx: Ctx, private f: Flight, mood: number) {
    const s = (this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT })), t = f.route, { random } = ctx;
    makeModels(s, mood === 4);
    for (let i = 0; i < 8; i++) this.tiles.push(s.add('land' + (i % 3), { z: (i - 1) * TILE }));
    const put = (z: number, end: number, make: () => Thing[] | Held): void => { this.queue.push({ z, make: () => { const h = make(); return Array.isArray(h) ? { things: h, end } : h; } }); };
    t.airs.forEach((a, i) => put(a.z, a.z + a.len, () => {
      airModel(s, 'air' + i, a);
      const list = [s.add('air' + i, { x: a.x, z: a.z })];
      if (a.lift > 0 && a.x === 0) for (let k = 0; k < 4; k++) list.push(s.add('stack', { x: k % 2 ? 0.7 : -0.7, z: a.z + 3 + (k * (a.len - 6)) / 3 }));
      const n = a.lift > 0 ? 20 : 26;
      for (let k = 0; k < n; k++) this.marks.push({ thing: s.add(a.lift > 0 ? 'up' : 'down'), air: a, x: a.x + random.range(-a.hw + 0.5, a.hw - 0.5), z: a.z + 1 + ((k + 0.5) / n) * (a.len - 2), y: random.range(1, CEILING) });
      return list;
    }));
    t.solids.forEach((o, i) => put(o.z, o.z + 3, () => {
      if (o.kind === 'tree') { const thing = s.add('tree', { x: o.x, z: o.z, ry: i * 77 }); thing.scale(1, o.h / 5.5, 1); return [thing]; }
      if (o.kind === 'house') return [s.add('house' + (i % 3), { x: o.x, z: o.z })];
      const sails = s.add('sails', { x: o.x, y: 6.9, z: o.z - 1.5 });
      return { things: [s.add('mill', { x: o.x, z: o.z }), sails], end: o.z + 3, tick: (time) => { sails.rz = (time * 14 + i * 40) % 360; } };
    }));
    t.ridges.forEach((r, i) => put(r.z - 4, r.z + 3, () => this.ridge(r, i)));
    t.balloons.forEach((b) => put(b.z, b.z + 3, () => {
      const thing = s.add('balloon', { x: b.x, z: b.z }), rope = s.add('rope', { x: b.x, z: b.z });
      return { things: [thing, rope], end: b.z + 3, tick: () => { thing.y = balloonY(b, f.time); rope.scale(1, Math.max(0.1, thing.y - 3.1), 1); } };
    }));
    t.fish.forEach((q) => put(q.z, q.z + 2, () => this.fish(q)));
    put(t.goal - 11, t.goal + 60, () => [s.add('goal', { y: 0.1, z: t.goal }), s.add('friend', { x: -4.6, z: t.goal + 9.5 }), s.add('friend', { x: 4.8, z: t.goal + 9.3 })]);
    // Trees along the sides, out of the way.
    for (let z = 6; z < t.goal + 120; z += 5) put(z, z + 3, () => [-1, 1].filter(() => random.chance(0.7)).map((d) => { const thing = s.add(random.chance(0.6) ? 'pine' : 'tree', { x: d * (EDGE + 3 + random.next() * 9), z: z + random.range(-2, 2), ry: random.range(0, 360) }); thing.scale(random.range(0.7, 1.1)); return thing; }));
    this.queue.sort((a, b) => a.z - b.z);

    this.root = s.add(null); this.root.scale(0.82);
    s.add('cat', { parent: this.root });
    this.tail = s.add('tail', { parent: this.root, y: -0.3, z: -0.26 });
    this.kite = s.add('kite', { parent: this.root, y: 2.1, z: 0.7, rx: 70 });
    for (const d of [-1, 1]) { const line = s.add('line', { parent: this.root, x: d * 0.5, y: 0.98, z: 0.08, rx: 33, rz: d * -12 }); line.scale(1, 1.4, 1); }
    this.bows = [0, 1, 2].map(() => { const b = s.add('bow', { parent: this.root }); b.scale(0.62); return b; });
    this.shadow = s.add('shadow');
  }

  private ridge(r: Ridge, i: number): Held {
    const s = this.stage;
    ridgeModel(s, 'ridge' + i, r);
    const flags = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5].filter((x) => Math.abs(x - r.x) > r.hw + 1.6).map((x) => s.add('under', { x, y: r.h, z: r.z }));
    let over = false;
    return { things: [s.add('ridge' + i, { z: r.z }), ...flags], end: r.z + 3, tick: () => {
      const can = this.f.y - (SINK * Math.max(0, r.z - this.f.z)) / 9 > r.h + 0.8;
      if (can !== over && this.f.z < r.z) { over = can; for (const g of flags) g.model(can ? 'over' : 'under'); }
    } };
  }
  private fish(q: Fish): Held {
    const thing = this.stage.add('fish', { x: q.x, y: q.y, z: q.z });
    return { things: [thing], end: q.z + 2, tick: (time) => { thing.visible = !q.got; thing.y = q.y + Math.sin(time * 1.2 + q.z) * 0.12; thing.ry = Math.sin(time * 0.9 + q.z) * 22; } };
  }

  update(dt: number, dive: number): void {
    this.time += dt;
    const { f, time } = this, { random } = this.ctx;
    while (this.queue.length && this.queue[0].z < f.z + FAR) this.held.push(this.queue.shift()!.make());
    this.held = this.held.filter((h) => { h.tick?.(time); if (h.end > f.z - 9) return true; for (const q of h.things) q.remove(); return false; });
    for (const q of this.tiles) while (q.z < f.z - TILE * 1.6) q.z += TILE * this.tiles.length;
    this.marks = this.marks.filter((m) => {
      if (m.z < f.z - 6) { m.thing.remove(); return false; }
      const up = m.air.lift > 0;
      m.y += dt * (up ? 2.6 : -1.7);
      if (m.y > CEILING) m.y = 0.8; else if (m.y < 0.8) m.y = CEILING;
      m.thing.x = m.x; m.thing.y = m.y; m.thing.z = m.z;
      // They fade in and out by size, never at once, and stay small close to the eye.
      m.thing.scale(Math.min(1, (CEILING - m.y) * 0.6, (m.y - 0.7) * 0.8, Math.max(0.01, (m.z - f.z + 5) * 0.16)) + 0.01);
      return true;
    });

    const down = f.state !== 'fly';
    this.lean += ((down ? 0 : f.vx * 3.2) - this.lean) * Math.min(1, dt * 4);
    this.pitch += ((down ? 0 : dive * 26 - f.vy * 3) - this.pitch) * Math.min(1, dt * 3);
    this.root.x = f.x; this.root.y = f.y + 0.5; this.root.z = f.z; this.root.rz = -this.lean; this.root.ry = this.lean * 0.5;
    this.kite.rx = (down ? 84 : 70) + this.pitch * 0.5; this.root.rx = this.pitch * 0.5;
    this.tail.rx = 18 + Math.sin(time * 1.7) * 7; this.tail.rz = Math.sin(time * 1.3) * 16;
    this.bows.forEach((b, i) => { b.x = Math.sin(time * 1.5 - i * 0.8) * 0.13 * (i + 1); b.y = 1.62 + Math.sin(time * 1.2 - i * 0.9) * 0.05; b.z = -0.6 - i * 0.45; b.rz = Math.sin(time * 1.5 - i) * 18; });
    this.shadow.x = f.x; this.shadow.z = f.z; this.shadow.y = 0.36; this.shadow.scale(1.25 - Math.min(1, f.y / 20));
    this.sparks = this.sparks.filter((p) => {
      p.life -= dt; p.vy -= 5 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt;
      p.thing.x = p.x; p.thing.y = p.y; p.thing.z = p.z; p.thing.scale(Math.max(0.01, Math.min(1, p.life * 2.5)));
      if (p.life > 0) return true;
      p.thing.visible = false; this.spare.push(p.thing); return false;
    });

    const e = (this.eye ??= { x: f.x * 0.8, y: f.y, z: f.z, v: f.v, wx: f.x * 0.8, wy: f.y }), low = down ? 1.2 : 0;
    e.wx += (f.x * 0.8 - e.wx) * Math.min(1, dt * 5); e.x += (e.wx - e.x) * Math.min(1, dt * 5);
    e.wy += (Math.max(1.5, f.y) + low - e.wy) * Math.min(1, dt * 3.2); e.y += (e.wy - e.y) * Math.min(1, dt * 3.2);
    // Along the valley the camera has its own speed, which follows slowly, so a bump does not stop the picture.
    e.v += ((down ? 0 : f.v) - e.v) * Math.min(1, dt * 2.5); e.z += e.v * dt + (f.z - e.z) * Math.min(1, dt * 1.2);
    this.stage.view.fov = 58;
    this.stage.view.look({ x: e.x, y: e.y + 3.3, z: e.z - 8.6 }, { x: e.x, y: e.y - 0.9, z: e.z + 7 });
  }

  burst(n: number): void {
    const { random: q } = this.ctx, { f } = this;
    for (let i = 0; i < n; i++) {
      const thing = this.spare.pop() ?? this.stage.add('spark');
      thing.visible = true;
      this.sparks.push({ thing, x: f.x, y: f.y + 0.9, z: f.z, vx: q.range(-3, 3), vy: q.range(0, 4), vz: f.v + q.range(-2, 2), life: q.range(0.4, 0.8) });
    }
  }
}

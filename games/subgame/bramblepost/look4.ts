// Bramblepost, what is seen only on the high pass: the cable with its cabins, levers and great wheel, the sledge and its tracks,
// whirls where the wind rises, the crooked mast with the bell line, mountains all round. The rules behind it are in pass.ts.

import type { Part, Thing } from '../../../engine/api/stage3d';
import { pass, running, sledgeThere } from './pass';
import { CABIN, LINE_Z, MAST, ROPE, ropeAt, SLOPE, STRETCHES } from './rope';
import { PAINTED } from './look';
import { dark, show, soft, type Scene } from './scene';
import type { Play } from './play';
import type { View } from './views';
import type { World } from './world';

const DEG = 180 / Math.PI;
/** How far the rope runs beside the middle of the cabins. */
const ASIDE = 0.75;
/** A straight thin line between two points, as a part of a model that stands at 0, 0, 0. */
function line(a: number[], b: number[], thick: number, color: string): Part {
  const x = b[0] - a[0], y = b[1] - a[1], z = b[2] - a[2], flat = Math.hypot(x, z);
  return { kind: 'box', size: [Math.hypot(flat, y), thick, thick], color, bright: true, at: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], turn: [0, -Math.atan2(z, x) * DEG, Math.atan2(y, flat) * DEG] };
}
/** The same line hanging through. */
function sag(a: number[], b: number[], deep: number, thick: number, color: string): Part[] {
  const at = (t: number): number[] => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - deep * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t], out: Part[] = [];
  for (let i = 0; i < 8; i++) out.push(line(at(i / 8), at((i + 1) / 8), thick, color));
  return out;
}

export function view(s: Scene, w: World): View {
  const g = s.stage, h = w.hero, o = pass(w), ground = w.ground;
  /** Several files worked into one model: one thing to draw. */
  const one = (name: string, parts: Part[]): string => { g.model(name, parts, parts.some((q) => q.kind === 'glb' && PAINTED.has(q.name)) ? s.sheet : {}); return name; };
  const file = (name: string, more: object = {}): Part => ({ kind: 'glb', name, bright: PAINTED.has(name), ...more }) as Part;
  const station = w.houses.find((p) => p.model === 'm4-station')!, hall = station.y + 5.35;

  // The two ropes, the wheel they run round, and the wind sock.
  // They run a little beside the middle of the cabins, or they would cut in two whoever stands on a roof with the eye behind.
  const rope: Part[] = [], knots = [ROPE[0], [-18, ropeAt(-18).y, ropeAt(-18).off - ASIDE], ...ROPE.slice(1).map(([x, y, off]) => [x, y, off - ASIDE])];
  for (let i = 0; i + 1 < knots.length; i++) for (const q of [1, -1]) rope.push(line([knots[i][0], knots[i][1], LINE_Z + q * knots[i][2]], [knots[i + 1][0], knots[i + 1][1], LINE_Z + q * knots[i + 1][2]], 0.045, '#4c5563'));
  g.add(one('m4-ropes', rope));
  const wheel = g.add(s.one('m4-bullwheel'), { x: ROPE[0][0], y: ROPE[0][1], z: LINE_Z, scale: 0.83 }), sock = g.add(s.one('m4-sock'), { x: station.x - 3.3, y: station.y + 15.3, z: station.z + 1.9 });
  g.add(s.wrap('bell'), { x: station.x + 1.2, y: hall, z: station.z - 2.62, ry: 90, scale: 0.6 }); const cup = g.add(s.wrap('bell-cup'), { x: station.x + 1.2, y: hall + 1.1, z: station.z - 2.62, ry: 90, scale: 0.6 }); let rung = 0, rings = 0, ringT = 0, play: Play | null = null;
  // Cabins: the fourth carries the most snow.
  one('m4-hung', [file('m4-cabin')]); one('m4-hung-snow', [file('m4-cabin'), file('m4-drift', { at: [0, CABIN.roof - 0.05, -0.75], scale: 0.42 })]);
  const hung = (most: boolean, c: { x: number; y: number; z: number }): Thing => { const it = g.add(most ? 'm4-hung-snow' : 'm4-hung', { x: c.x, y: c.y, z: c.z, ry: 90 }); it.scale(1, 1, CABIN.long); return it; };
  const cabins = o.cabins.map((c) => ({ c, it: hung(c.stretch < 0, c) }));

  // The crooked mast on the ridge, and the line of the bells over it to the far side.
  const mast = g.add(one('m4-crooked', [file('m4-mast')]), { x: MAST.x, y: MAST.y, z: MAST.z, ry: MAST.ry, rz: MAST.lean }), top = [MAST.x - Math.sin(MAST.lean / DEG) * 9.4 * Math.cos(MAST.ry / DEG), MAST.y + 9.4, MAST.z];
  g.add(one('m4-bell-line', [...sag([station.x + 3.4, station.y + 11.6, station.z + 2.4], top, 5, 0.045, '#8a7356'), ...sag(top, [262, 82, LINE_Z + 4], 7, 0.045, '#8a7356')]));
  // Mountains all round, and the station of the far side on one of them.
  g.add(one('m4-ring', [file('m4-peaks'), file('m4-far-station', { at: [262, 71, LINE_Z], turn: [0, 270, 0] })]));
  const window = g.add(one('m4-answer', [{ kind: 'sphere', radius: 1.1, color: '#ffd98a', bright: true }, { kind: 'sphere', radius: 2.1, color: '#ffb24a40', bright: true }]), { x: 256, y: 78, z: LINE_Z, visible: false });

  // Tracks in the snow: two grooves that bend to the left, and one row of boots from the benches to the bell stairs.
  const groove: Part[] = [], P = SLOPE.points; let gx = -55.4, gz = -85.2, ga = Math.atan2(P[1][0] - P[0][0], P[1][1] - P[0][1]);
  for (let i = 0; i < 26; i++) { const nx = gx + Math.sin(ga) * 1.3, nz = gz + Math.cos(ga) * 1.3; for (const q of [-0.32, 0.32]) { const a = [gx + Math.cos(ga) * q, 0, gz - Math.sin(ga) * q], b = [nx + Math.cos(ga) * q, 0, nz - Math.sin(ga) * q]; a[1] = ground.at(a[0], a[2]) + 0.015; b[1] = ground.at(b[0], b[2]) + 0.015; groove.push(line(a, b, 0.09, '#b4c6dc')); } gx = nx; gz = nz; ga -= 0.0125; }
  const tracks = g.add(one('m4-tracks', groove));

  // Where the wind rises a small whirl turns; three pages of old paper dance over it.
  one('m4-whirl-1', [file('m4-whirl')]); one('m4-sails-1', [file('m4-whirl-sails')]);
  const whirls = w.place.vents.map((v, i) => { const x = v.x + 1.5, z = v.z + (i % 2 ? 1.2 : -1.2), y = ground.at(x, z), up = Math.max(y, v.y - 2); return { x, z, post: g.add('m4-whirl-1', { x, y: up, z, visible: false }), sails: g.add('m4-sails-1', { x, y: up + 3, z, visible: false }) }; });

  // The bakery: snow on its roof while the oven is cold, smoke from the chimney when it burns, crates when there is flour.
  const bakery = w.houses.find((p) => p.model === 'm4-house-b')!, bx = (u: number, v: number): [number, number] => { const a = bakery.ry / DEG; return [bakery.x + u * Math.cos(a) + v * Math.sin(a), bakery.z + v * Math.cos(a) - u * Math.sin(a)]; };
  const heavy = g.add(one('m4-roof-snow', [-1.6, 0.2, 2].flatMap((v) => [file('m4-drift', { at: [2.1, 5.9, v], turn: [0, v * 40, -36], scale: 0.95 }), file('m4-drift', { at: [-2.1, 5.9, v - 0.3], turn: [0, 180 + v * 40, 36], scale: 0.95 })])), { x: bakery.x, y: bakery.y, z: bakery.z, ry: bakery.ry, visible: !w.did('heart-spring') });
  g.model('m4-puff', [{ kind: 'sphere', radius: 0.5, detail: 6, smooth: true, color: '#f4f1ee70', bright: true }], 'clear');
  const [sx, sz] = bx(1.53, -1.04), smoke = [0, 1, 2, 3].map(() => g.add('m4-puff', { x: sx, z: sz, visible: false }));
  const [cx, cz] = bx(-1.2, 5.2), flour = g.add(one('m4-flour', [file('crate', { bright: true }), file('crate', { at: [1.15, 0, 0.2], turn: [0, 20, 0], bright: true }), file('crate', { at: [0.5, 0.98, 0.1], turn: [0, 50, 0], scale: 0.9, bright: true })]), { x: cx, y: ground.at(cx, cz), z: cz, ry: bakery.ry, visible: false });

  const levers = new Map<string, { it: Thing; k: number; a: number }>(), sled = g.add(one('m4-sled-1', [file('m4-sled')]), { visible: false }); let spray = 0;
  return {
    spark: 'm4-page',
    far: /^m4-(wall-long|wall-end|pillar|gate|rock-b)/,
    // The owl walks only while nobody is about. The boar trots, and runs on for as long as it charges.
    clip: (who, clip) => (!('nest' in who) ? null : who.kind === 'owl' ? (who.awake && who.lift > 0.3 && (clip === 'idle' || clip === 'walk') ? 'fly' : null) : who.kind === 'boar' && who.alive ? (who.state === 'charge' ? 'charge' : clip === 'walk' && Math.hypot(who.vx, who.vz) > 2.6 ? 'run' : null) : null),
    lit: (pane) => ({
      'm4-house-a': [...pane(1.13, 1.35, 2.37, 0.75, 0.75), ...pane(1.3, 3.55, 2.46, 0.7, 0.8), ...pane(-1.3, 3.55, 2.46, 0.7, 0.8), ...pane(0, 3.55, -2.46, 0.7, 0.8, 180)],
      'm4-house-b': [...pane(1.43, 1.35, 2.67, 0.75, 0.75), ...pane(1.63, 3.55, 2.76, 0.7, 0.8), ...pane(-1.63, 3.55, 2.76, 0.7, 0.8), ...pane(0, 3.55, -2.76, 0.7, 0.8, 180)],
      'm4-station': [...pane(1.7, 2.2, 4.07, 0.8, 0.9), ...[1.8, -1.8].flatMap((z) => [...pane(4.57, 2.2, z, 0.8, 0.9, 90), ...pane(-4.57, 2.2, z, 0.8, 0.9, -90)])],
    }),
    plant(kind, r, long, bloom, roll) {
      if (kind !== 'snow') return null;
      if (bloom * 0.55 > r) return ['m4-star', 0.7 + roll * 0.4];
      return long * 0.62 > r || r > 0.972 ? ['m4-tuft', 0.75 + roll * 0.6] : null;
    },
    spot(q, y) {
      const at = { x: q.x, y, z: q.z, ry: q.ry ?? 0 };
      if (q.kind === 'lever') { const base = g.add(s.one('m4-lever-base'), at), k = STRETCHES.findIndex((e) => e.lever === q.id); levers.set(q.id, { it: g.add(s.one('m4-lever'), { parent: base, y: 1 }), k, a: 0 }); return base; }
      return null;
    },
    update(dt) {
      const t = s.now, runs = running(w), pulls = o.pulled.some((p) => p > 0), night = dark(w.clock);
      wheel.ry += dt * (runs ? 90 : pulls ? 40 : 0); sock.ry = Math.sin(t * 0.31) * 26 + Math.sin(t * 1.7) * 5; sock.rz = Math.sin(t * 2.3) * 3;
      for (const { c, it } of cabins) { show(it, Math.hypot(c.x - h.x, c.z - h.z) < 170 && s.seen(c.x, c.z, 4)); it.x = c.x; it.y = c.y; it.z = c.z; it.rx = c.swing; it.ry = c.turn; }
      for (const l of levers.values()) { const p = o.pulled[l.k]; l.a = soft(l.a, p > 0 ? 25 : -25, 9, dt); l.it.rx = l.a; }
      // Once the bell line is free the far side is heard here: three times, I am here.
      if (rings && (ringT -= dt) <= 0) { rings--; ringT = 0.8; rung = 1; play?.sound('bell', undefined, 0.8); }
      rung = Math.max(0, rung - dt * 0.4); cup.rx = Math.sin(t * 6) * 22 * rung;
      show(window, night || w.did('heart-mast')); show(mast, s.seen(MAST.x, MAST.z, 8) && Math.hypot(MAST.x - h.x, MAST.z - h.z) < 420);
      show(tracks, Math.hypot(h.x + 66, h.z + 96) < 70);
      for (const q of whirls) { const on = Math.hypot(q.x - h.x, q.z - h.z) < 80 && s.seen(q.x, q.z, 3); show(q.post, on); show(q.sails, on); if (on) q.sails.ry = (t * 160) % 360; }
      const warm = w.did('heart-spring'), near = Math.hypot(sx - h.x, sz - h.z) < 130;
      show(heavy, !warm && near); show(flour, w.did('thanks-tobit') && warm && near);
      smoke.forEach((it, i) => { const p = (t * 0.16 + i / 4) % 1; show(it, warm && near); if (!it.visible) return; it.y = bakery.y + 8.4 + p * 5; it.x = sx + p * p * 2.4; it.scale(0.5 + p * 1.5); });
      const q = o.sledge; show(sled, sledgeThere(w) && Math.hypot(q.x - h.x, q.z - h.z) < 90);
      if (sled.visible) { sled.x = q.x; sled.z = q.z; sled.y = q.y; sled.ry = q.yaw; sled.rx = q.pitch; }
      if (q.aboard && q.v > 5 && (spray -= dt) <= 0) { spray = 0.16; s.burst('dust', q.x - Math.sin(q.yaw / DEG), q.y + 0.2, q.z - Math.cos(q.yaw / DEG), 0.6 + q.v * 0.06, 0.45); }
    },
    pose: () => (o.sledge.aboard ? 'float' : null),
    tell(n, p) {
      const u = p.hud, say = (k: string): string => p.s.say(k), q = n.spot;
      switch (n.name) {
        case 'lever': p.sound('groan', undefined, 0.7); p.sound('clank', undefined, 0.6); if (q) s.ring('wave', q.x, w.yOf(q) + 1.4, q.z, 0, 1.2, 0.5); u.tell(say('cabins'), 2.5); p.save(); break;
        case 'halt': p.sound('thump', undefined, 0.6, 0.8); break;
        case 'cable': rings = 3; ringT = 0.6; play = p; u.tell(say('cable4'), 5); break;
        case 'aboard': p.sound('land'); break;
        case 'bump': p.sound('land', undefined, 0.9); s.burst('dust', n.x!, n.y! + 0.2, n.z!, 1.6, 0.5); break;
        case 'off': p.sound('land', undefined, 0.6); s.burst('dust', n.x!, n.y! + 0.3, n.z!, 1.2, 0.5); break;
        case 'tumble': p.sound('slam', undefined, 0.6); s.burst('dust', n.x!, n.y! + 0.5, n.z!, 2.4, 0.7); break;
      }
    },
  };
}

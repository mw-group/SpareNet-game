// Bramblepost, what is seen and heard only on the drowned coast: posts, bell, wheels, shutters, the boat, and the signs that
// three people live here again. The rules behind it are in coast.ts.

import type { Part, Thing } from '../../../engine/api/stage3d';
import { coast, MARK } from './coast';
import { Foe } from './foes';
import { dark, show, type Scene } from './scene';
import { SPOTS } from './things';
import type { View } from './views';
import type { World } from './world';

const DEG = 180 / Math.PI;
/** Femke's roof. */
const ROOF = { x: -21, z: -46 };
export function view(s: Scene, w: World): View {
  const g = s.stage, h = w.hero, c = coast(w), house = SPOTS.find((q) => q.id === 'femke')!; let ring = 0, roll = 0;
  const near = (q: { x: number; z: number }, far: number, r = 3): boolean => Math.hypot(q.x - h.x, q.z - h.z) < far && s.seen(q.x, q.z, r), put = (it: Thing, on: boolean): boolean => { show(it, on); return on; };
  const bell = g.add(s.wrap('m3-bell'), { x: MARK.x - 1.54, y: MARK.y + 14.6, z: MARK.z }), boat = g.add(s.one('m3-rowboat'), { visible: false }), oars = [1, -1].map((side) => ({ side, it: g.add(s.one('m3-oar'), { visible: false }) })); let reach = -78, sink = 2;
  const shutters = c.doors.map((d) => ({ d, it: g.add(s.wrap('m3-shutter'), { x: d.x, y: d.room.y + 1.38, z: d.z, ry: d.room.ry }) }));
  // Smoke over a roof, lamps along the outermost rocks and one far out at sea.
  g.model('puff', [{ kind: 'sphere', radius: 0.5, color: '#efe8ddb0', bright: true }], 'clear');
  const smoke = [0, 1, 2, 3].map(() => g.add('puff', { x: ROOF.x, z: ROOF.z, visible: false }));
  const lamp = (r: number): Part[] => [{ kind: 'sphere', radius: r, color: '#fff0c0', bright: true }, { kind: 'sphere', radius: r * 2.1, color: '#ffb24a48', bright: true }];
  g.model('rocklamp', lamp(0.2), 'glow'); g.model('shiplamp', lamp(0.8), 'glow');
  const lights = ([[-166, 20], [-149, 20], [-166, 7], [-150, 7], [-156, 27]] as const).map(([x, z]) => ({ x, z, it: g.add('rocklamp', { x, y: w.place.floor(x, z, 99).y + 0.4, z, visible: false }) }));
  const ship = g.add('shiplamp', { x: -330, y: 6, z: 210, visible: false });
  // Her sister has come over from the moor, with a present of peat.
  const guests: { it: Thing; x: number; z: number }[] = [];
  if (w.did('thanks-ebba') && w.did('thanks-femke')) {
    const a = house.ry! / DEG, side = (u: number, v: number): { x: number; y: number; z: number } => ({ x: house.x + Math.cos(a) * u + Math.sin(a) * v, y: house.y!, z: house.z - Math.sin(a) * u + Math.cos(a) * v }), e = side(1.5, 0);
    guests.push({ it: g.add('m2-ebba', { ...e, ry: house.ry! - 60 }), x: e.x, z: e.z });
    for (let i = 0; i < 2; i++) { const p = side(2.9, -0.4 - i * 1.3), it = g.add(s.wrap('m2-peat'), { ...p, ry: i * 40 }); it.scale(0.45); guests.push({ it, x: p.x, z: p.z }); }
  }
  return {
    lit: (pane) => ({ 'm3-house-a': [...pane(1.22, 4.4, 2.1, 0.7, 0.7), ...pane(0, 4.4, -2.1, 0.7, 0.7, 180)], 'm3-house-b': [...pane(1.62, 4.4, 2.2, 0.7, 0.7), ...pane(0, 4.4, -2.2, 0.7, 0.7, 180)] }),
    far: /^m3-(room|gate|wall-long|wall-end|jetty|stack-a|stack-b|wreck)/,
    plant(kind, r, long, _bloom, roll, x, z) {
      if (!['grass', 'dry', 'wood', 'sand'].includes(kind) || w.ground.at(x, z) < 2.9) return null;
      if (kind === 'wood') return r > 0.93 ? ['tuft', 0.9 + roll * 0.55, '#b9d8b0'] : null;
      return long * 0.5 <= r ? null : r > 0.4 ? ['tuft', 0.9 + roll * 0.55, '#ffe9b0'] : ['m3-dune', 0.55 + roll * 0.4];
    },
    spot: (q, y) => (q.kind === 'tidepost' || q.kind === 'wheel' ? g.add(s.one('m3-' + q.kind), { x: q.x, y, z: q.z, ry: q.ry ?? 0 }) : null),
    clip(who, clip) {
      if (who instanceof Foe) return who.hid ? 'hide' : who.kind === 'gull' && who.lift > 0.25 && (clip === 'idle' || clip === 'walk') ? 'fly' : null;
      return who.id !== 'tenant' ? null : clip === 'talk' || w.did('letter-tenant') || Math.hypot(who.x - h.x, who.z - h.z) > 9 ? 'idle' : 'hide';
    },
    update(dt) {
      const t = s.now, b = c.boat;
      if (put(bell, near(MARK, 190, 5))) { ring = Math.max(0, ring - dt * 0.2); bell.rz = Math.sin(t * 3.1) * 24 * ring; }
      for (const { d, it } of shutters) { if (!put(it, near(d, 110))) continue; const k = d.open * d.open * (3 - 2 * d.open), far = k * 2.72, a = d.room.ry / DEG; it.x = d.x + Math.cos(a) * far; it.z = d.z - Math.sin(a) * far; it.rz = -(far / 1.35) * DEG; }
      if (put(boat, c.floats && near(b, 150))) {
        const afloat = c.aboard || w.place.sea - w.ground.at(b.x, b.z) > 0.3 ? 1 : 0; roll += (afloat - roll) * Math.min(1, dt * 2);
        boat.x = b.x; boat.z = b.z; boat.y = b.y + 0.04 * Math.sin(t * 1.3) * roll; boat.ry = b.yaw; boat.rz = Math.sin(t * 0.9) * 1.6 * roll; boat.rx = -b.v * 0.35;
        // Half of a stroke goes back through the water, half of it forward over it; left alone the oars lie along the sides.
        const k = c.dip / 1.15, rows = c.aboard && b.v > 1.5, to = !c.aboard ? -78 : rows ? 38 * Math.cos(k * 2 * Math.PI) : 0, deep = !c.aboard ? 2 : rows && k < 0.5 ? 27 : 13, ease = Math.min(1, dt * 12), a = b.yaw / DEG;
        reach += (to - reach) * ease; sink += (deep - sink) * ease;
        for (const { side, it } of oars) { const x = 0.84 * side, z = 0.1; it.x = b.x + Math.cos(a) * x + Math.sin(a) * z; it.z = b.z - Math.sin(a) * x + Math.cos(a) * z; it.y = boat.y + 0.84; it.ry = b.yaw + side * (90 - reach); it.rx = sink; }
      }
      for (const { it } of oars) show(it, boat.visible);
      const home = w.did('thanks-femke') && near(ROOF, 170, 8);
      smoke.forEach((o, i) => { if (!put(o, home)) return; const k = (t * 0.12 + i / 4) % 1; o.y = 10.2 + k * 6; o.x = ROOF.x + Math.sin(t * 0.3 + i) * 0.3 + k * 1.6; o.z = ROOF.z + k * 0.8; o.scale((0.7 + k * 1.7) * Math.min(1, (1 - k) * 4)); });
      const lit = dark(w.clock) && w.did('thanks-mirre'); for (const l of lights) show(l.it, lit && near(l, 190));
      // The ship answers: on, off, on, as slowly as somebody lifts a blanket.
      if (put(ship, lit)) ship.scale(0.02 + 0.98 * Math.min(1, Math.max(0, 0.5 + 1.6 * Math.sin(t * 0.7))));
      guests.forEach((q, i) => { if (put(q.it, near(q, 48)) && !i) q.it.play('idle', { fade: 0.3 }); });
    },
    tell(n, p) {
      const o = n.spot, say = (k: string, v: number | string = '', q: number | string = ''): string => p.s.say(k, v, q), tell = (k: string, long: number): void => p.hud.tell(say(k), long);
      switch (n.name) {
        case 'tideLow': case 'tideHigh': p.sound('splash', undefined, 0.45, 0.6); tell(n.name, 3); break;
        case 'tidebell': ring = 1; p.sound('bell', o, 1, 0.62); s.ring('wave', o!.x, w.yOf(o!) + 2, o!.z, 0, 6, 1.1); if (n.n) tell('tideFirst', 5.5); p.save(); break;
        case 'wheel': p.sound('groan', o, 0.9, 1.2); tell(n.n ? 'wheelsLeft' : 'wheelsDone', 5); p.save(); break;
        case 'shutter': p.sound('gate', { x: n.x!, z: n.z! }, 0.6, 1.25); break;
        case 'aboard': p.sound('land', undefined, 0.6, 0.8); if (!w.did('try-boat')) { w.mark('try-boat'); p.hud.tell(say('tryBoat', p.s.key('jump'), p.s.key('move')), 6); } break;
        case 'ashore': p.save(); break;
        case 'row': p.sound('stroke', undefined, 0.5, 0.85); s.ring('wave', h.x - Math.sin(h.yaw / DEG) * 1.6, w.place.sea + 0.05, h.z - Math.cos(h.yaw / DEG) * 1.6, 0, 1.8, 1); break;
        case 'aground': p.sound('land', undefined, 0.6, 0.7); tell('aground', 3); break;
      }
    },
  };
}

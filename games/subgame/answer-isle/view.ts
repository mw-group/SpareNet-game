// The island on the screen: ground, water, houses, plants, people, light and weather. Reads the rules, never changes them.
import type { Ctx, Vec2 } from '../../../engine/api/core';
import type { Emitter, Fx, ParticleDef } from '../../../engine/api/fx';
import { stage3d, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { DECOR_IDS, PEOPLE, STUFF, type Who } from './data';
import { FIGURE, H, LIGHT, W, isDark, moodOf } from './look';
import { BEDS, BRIDGE, DECOR, DRIFT, FRUITS, GROWTH, PATHS, PIER, PLACES, SHELLS, Ways, ground, toPath, type PlaceId, type Spot } from './map';
import type { Isle } from './rules';

const RAD = Math.PI / 180;
export const turnTo = (dx: number, dz: number): number => Math.atan2(dx, dz) / RAD;
const near = (a: number, b: number): number => ((((b - a) % 360) + 540) % 360) - 180;

export const LAMPS: Spot[] = [{ x: 1.9, z: -15.4 }, { x: -1.7, z: -9.6 }, { x: 4.7, z: -5.9 }, { x: -4.8, z: -6 }, { x: 2.1, z: 2.2 }, { x: -3.6, z: 4.8 }, { x: 4.6, z: 9.4 }, { x: 10.8, z: 13 }];
export const BENCHES: (Spot & { turn: number })[] = [{ x: -2.6, z: -14.2, turn: 180 }, { x: 2.7, z: 5.6, turn: 180 }, { x: 8.6, z: 13.2, turn: 150 }];
/** Where a building stands, for the bubbles over it. */
export const SITE_HEIGHT: Partial<Record<PlaceId, number>> = { pier: 1.2, board: 1.2, bell: 1.8, mud: 0.4 };

const RAIN: ParticleDef = { look: 'spark', life: [0.5, 0.7], speed: [900, 1100], angle: 262, spread: 3, size: [40, 40], sizeVary: 0.2, color: '#eaf6ff', alpha: [0, 0.42, 0.42], face: 'flight' };
const SNOW: ParticleDef = { look: 'dot', life: [6, 8], speed: [70, 130], angle: 262, spread: 26, size: [9, 9], sizeVary: 0.5, color: '#ffffff', alpha: [0, 0.9, 0.9, 0] };
const LEAF: ParticleDef = { look: 'leaf', life: [4, 6], speed: [130, 200], angle: 196, spread: 24, size: [18, 18], sizeVary: 0.4, color: ['#a9c94f', '#e0a83c', '#ffc2d6'], pickColor: true, alpha: [0, 1, 1, 0], spin: [40, 120] };
export const TWINKLE: ParticleDef = { look: 'star', count: 1, life: 1.4, size: [4, 26], color: '#fffbe0', alpha: [0, 0.95, 0], sizeVary: 0.1 };
export const RIPPLE: ParticleDef = { look: 'ring', count: 1, life: 1.5, size: [10, 64], grow: 'out', color: '#ffffff', alpha: [0.6, 0], sizeVary: 0.1 };

interface Crop { bed: Thing; plant: Thing; key: string }
export class Walker {
  path: Spot[] = [];
  x: number; z: number; y = 0;
  turn = 180;
  /** Direction to turn to while standing. */
  want: number | null = null;
  /** Whether this one is on the island today; far outside of the picture nobody is drawn. */
  here = true;
  /** A clip that runs once, or as long as it is asked for. */
  clip = '';
  private once = 0;
  moving = false;
  wades = false;
  constructor(readonly thing: Thing, private ways: Ways, at: Spot, private speed: number, readonly shadow: Thing) { this.x = at.x; this.z = at.z; this.y = ways.height(at.x, at.z); }
  act(clip: string, seconds: number): void { this.once = seconds; this.thing.play(clip, { loop: false, restart: true, fade: 0.1 }); }
  face(at: Spot): void { this.want = turnTo(at.x - this.x, at.z - this.z); }
  /** `push` is the direction of a stick, in the world. */
  step(dt: number, sea: number, push?: Spot): void {
    const { ways } = this;
    // Water up to the knees makes slow.
    this.wades = this.y < sea - 0.05;
    let left = this.speed * dt * (this.wades ? 0.58 : 1), dx = 0, dz = 0;
    this.moving = false;
    if (push && Math.hypot(push.x, push.z) > 0.15) {
      this.path = [];
      const k = left / Math.max(1, Math.hypot(push.x, push.z));
      const can = (x: number, z: number): boolean => ways.free(ways.cellAt(x, z), sea);
      const nx = this.x + push.x * k, nz = this.z + push.z * k;
      dx = push.x; dz = push.z;
      if (can(nx, nz)) { this.x = nx; this.z = nz; } else if (can(nx, this.z)) this.x = nx; else if (can(this.x, nz)) this.z = nz;
      this.moving = true;
    } else while (this.path.length && left > 0) {
      const p = this.path[0], d = Math.hypot(p.x - this.x, p.z - this.z);
      if (d < 1e-3) { this.path.shift(); continue; }
      const go = Math.min(left, d);
      dx = p.x - this.x; dz = p.z - this.z;
      this.x += (dx / d) * go; this.z += (dz / d) * go; left -= go;
      this.moving = true;
      if (go === d) this.path.shift();
    }
    if (this.moving) { this.want = turnTo(dx, dz); this.once = 0; }
    if (this.want !== null) this.turn += near(this.turn, this.want) * Math.min(1, dt * 11);
    const floor = Math.max(ways.height(this.x, this.z), sea - 0.34);
    this.y += (floor - this.y) * Math.min(1, dt * 14);
    this.once -= dt;
    if (this.once <= 0) this.thing.play(this.moving ? 'walk' : this.clip || 'stand', { fade: 0.18, speed: this.moving ? (this.speed / 2.5) * (this.wades ? 0.62 : 1) : 1 });
    const t = this.thing;
    t.x = this.x; t.y = this.y; t.z = this.z; t.ry = this.turn;
    this.shadow.x = this.x; this.shadow.z = this.z; this.shadow.y = this.y + 0.03;
  }
}

/** How the picture is taken: where the eye stands from the place it looks at, and how wide. */
/** Houses that are high enough to hide the hero, and how high they are. */
const HIGH = { hut: 3.4, oto: 3.1, shed: 2.3, guest: 3.7, stall: 2.6 } as const;
/** The rod in the hero's hand: where, how far it leans forwards and outwards, and how long it is. */
const ROD = { x: 0.4, y: 0.68, z: 0.25, lean: 30, out: 25, long: 1.88 };
const SHOTS = { walk: [0, 11.6, -14.2, 41], far: [0, 74, -54, 48], talk: [0, 4.6, -8.2, 38], fish: [0, 8.2, -11.5, 42], bell: [0, 5.4, -13.5, 42], title: [-15, 15, -40, 40], land: [-8.5, 8.5, -14, 46] } as const;
export type Shot = keyof typeof SHOTS;

export class View {
  readonly stage: Stage3D;
  readonly ways: Ways;
  readonly hero: Walker;
  readonly folk = new Map<Who, Walker>();
  private things = new Map<string, Thing>();
  private zones: { thing: Thing; small: boolean; x0: number; x1: number; z0: number; z1: number }[] = [];
  private crops: Crop[] = [];
  private drift: Thing[] = [];
  private shells: Thing[] = [];
  private oranges: Thing[] = [];
  private sea: Thing;
  private foam: Thing;
  private vane: Thing | null = null;
  private glow: Thing;
  private ring: Thing;
  private wade: Thing;
  private light0: Thing;
  /** Where the next aim is, or null. */
  aim: Spot | null = null;
  /** The ferry shows itself although there is no pier yet. */
  passing = false;
  readonly buoy: Thing;
  private line: Thing;
  private rod: Thing;
  private can: Thing;
  private ferry: Thing;
  ferryOut = 0; // metres the ferry has gone away
  private grow: { thing: Thing; age: number }[] = [];
  /** How far each house has made itself small, from 0 to 1. */
  private low: Record<string, number> = {};
  private weather: Emitter | null = null;
  private twinkle = 0;
  private time = 0;
  private built = '';
  private cam = { x: 0, y: 0, z: 0, ex: 0, ey: 11.6, ez: -14.2, fov: 41 };
  shot: Shot = 'walk';
  /** What a picture other than 'walk' looks at. */
  private target: { x: number; y: number; z: number } | null = null;
  /** Where the eye stands in a conversation: beside the two, so that neither hides the other. */
  private side = { x: 0, y: 4.6, z: -8.2 };
  /** Two people talk. */
  between(a: Spot, b: Spot, y: number): void {
    const dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz) || 1, s = dx < 0 || (dx === 0 && dz > 0) ? -1 : 1;
    // Across the line between them, and a little from the front, where the picture is always taken from.
    const x = (s * dz) / l, z = (-s * dx) / l - 0.75, wide = Math.max(1, (l / 2 + 0.95) / 1.5), k = (8.2 * wide) / Math.hypot(x, z);
    // The further apart they stand, the further back the eye: both have to be in the picture.
    this.side = { x: x * k, y: 4.6 * wide, z: z * k };
    this.shoot('talk', { x: (a.x + b.x) / 2, y, z: (a.z + b.z) / 2 });
  }

  constructor(private ctx: Ctx, readonly isle: Isle, private fire: Fx, private hour: () => number) {
    const s = isle.season, st = (this.stage = stage3d(ctx, { ...moodOf(hour(), isle.s.weather, s), light: LIGHT }));
    const has = (id: string): boolean => isle.has(id);
    this.ways = new Ways(has);
    const model = (name: string): string => { st.model('+' + name, [{ kind: 'glb', name }]); return '+' + name; };
    st.model('+land', [{ kind: 'glb', name: 'land' + s }]);
    st.add('+land');
    // Everything that grows, in twelve pieces, so that what lies outside of the picture is not drawn; shadows under it in another.
    // The small things in the grass are pieces of their own: from far away nobody sees them.
    const green = (x: number, z: number, small = 12): Part[] => zones[small + (x < -5 ? 0 : x < 5 ? 1 : 2) + (z < -9 ? 0 : z < 0 ? 3 : z < 9 ? 6 : 9)];
    const zones: Part[][] = Array.from({ length: 24 }, () => []), shade: Part[] = [];
    // Three discs, each smaller than the one below: the edge is soft. The sun stands on the left, so it falls to the right.
    const dark = (x: number, z: number, r: number): void => { const a = x + r * 0.34, b = z + r * 0.2; [1.12, 0.86, 0.58].forEach((k, i) => shade.push({ kind: 'cylinder', radius: r * k, height: 0.002, at: [a, ground(a, b) + 0.05 + i * 0.006, b], color: '#24365012', sides: 16, bright: true })); };
    for (const [kind, x, z, size] of GROWTH) {
      const name = kind === 'leaf' || kind === 'bush' ? kind + s : kind === 'pine' ? (s === 3 ? 'pine3' : 'pine0') : kind;
      green(x, z, 0).push({ kind: 'glb', name, at: [x, ground(x, z) - 0.02, z], turn: [0, (x * 73 + z * 41) % 360, 0], scale: size * (kind === 'leaf' ? 1.25 : kind === 'pine' ? 1.2 : 1) });
      if (kind !== 'reed') dark(x, z, (kind === 'leaf' ? 1.1 : kind === 'pine' ? 0.95 : 0.65) * size);
    }
    // Small things in the grass: tufts, patches of the season, pebbles.
    for (let i = 0; i < 150; i++) {
      const x = -15 + ((i * 37.7) % 31), z = -14 + ((i * 53.3) % 37), y = ground(x, z), name = i % 5 === 1 || i % 5 === 3 ? 'posy' + s : i % 10 === 4 ? 'pebble' : 'tuft' + s;
      if (y > 0.75 && toPath(x, z) > 1.35 && !this.taken(x, z)) green(x, z).push({ kind: 'glb', name, at: [x, y, z], turn: [0, i * 47, 0], scale: 0.85 + (i % 5) * 0.1 });
    }
    // Grass that hangs over the edges of the paths, here and there.
    PATHS.forEach((way, n) => {
      for (let i = 1; i < way.length; i++) {
        const [ax, az] = way[i - 1], [bx, bz] = way[i], l = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / l, uz = (bz - az) / l;
        for (let k = 0, t = 0.5; t < l - 0.2; k++, t += 0.75 + ((k * 7 + n * 3) % 5) * 0.28) {
          const e = (k + n) % 2 ? 1 : -1, x = ax + ux * t - uz * e * 0.88, z = az + uz * t + ux * e * 0.88, y = ground(x, z);
          if (y > 0.8 && toPath(x, z) > 0.84 && !this.taken(x, z)) green(x, z).push({ kind: 'glb', name: 'edge' + s, at: [x, y, z], turn: [0, (Math.atan2(uz * e, -ux * e) * 180) / Math.PI, 0], scale: 0.85 + (k % 3) * 0.15 });
        }
      }
    });
    zones.forEach((parts, i) => {
      if (!parts.length) return;
      const at = parts.map((p) => (p as unknown as { at: number[] }).at), side = (k: number, f: (...v: number[]) => number): number => f(...at.map((a) => a[k]));
      st.model('green' + i, parts);
      this.zones.push({ thing: st.add('green' + i), small: i >= 12, x0: side(0, Math.min), x1: side(0, Math.max), z0: side(2, Math.min), z1: side(2, Math.max) });
    });
    for (const [id, r] of [['hut', 2.3], ['oto', 1.9], ['shed', 1.6]] as const) dark(PLACES[id].x, PLACES[id].z, r);
    st.model('shade', shade, 'clear'); st.add('shade');
    // Water: one clear sheet, a second a hand higher that only shows as a light line along the shore, and the deep below.
    st.model('sea', [{ kind: 'box', size: [120, 0.001, 120], at: [-6, 0, 0], color: '#4cc3dd70', bright: true }], { paint: 'clear', cut: 6 });
    st.model('foam', [{ kind: 'box', size: [120, 0.001, 120], at: [-6, 0, 0], color: '#ffffff4c', bright: true }], { paint: 'clear', cut: 6 });
    st.model('deep', [{ kind: 'box', size: [420, 0.1, 420], at: [0, -3.3, 0], color: '#2b8fb8', bright: true }], { paint: 'solid', cut: 14 });
    st.add('deep'); this.sea = st.add('sea'); this.foam = st.add('foam');
    st.model('blob', [0.46, 0.36, 0.26].map((radius, i) => ({ kind: 'cylinder', radius, height: 0.002, at: [0, i * 0.004, 0], color: '#1c2c4820', sides: 18, bright: true }) as Part), 'clear');
    st.model('ring', [{ kind: 'ring', radius: 0.8, thick: 0.07, at: [0, 0.06, 0], color: '#fff2a8', bright: true, sides: 28 }], 'shine');
    st.model('glows', LAMPS.flatMap((p) => { const y = ground(p.x, p.z); return [{ kind: 'sphere', radius: 0.42, at: [p.x, y + 1.88, p.z], color: '#ffdf9070', bright: true } as Part, ...[1.9, 1.3, 0.7].map((radius, i) => ({ kind: 'cylinder', radius, height: 0.002, at: [p.x, y + 0.07 + i * 0.01, p.z], color: '#ffd07a2c', bright: true, sides: 20 }) as Part)]; }), 'clear');
    // Rings on the water around the legs, and the calm light where the next aim is.
    st.model('wade', [[0.34, 0.05, '#ffffff8c'], [0.56, 0.035, '#ffffff55'], [0.8, 0.025, '#ffffff2c']].map(([radius, thick, color]) => ({ kind: 'ring', radius, thick, color, sides: 20, bright: true }) as Part), 'clear');
    this.wade = st.add('wade', { visible: false });
    st.model('light', [[1.15, '#fff3b01e'], [0.86, '#fff3b030'], [0.52, '#fff8d048']].map(([radius, color], i) => ({ kind: 'cylinder', radius, height: 0.002, at: [0, 0.07 + i * 0.008, 0], color, sides: 22, bright: true }) as Part), 'clear');
    this.light0 = st.add('light', { visible: false });
    this.glow = st.add('glows', { visible: false });
    this.ring = st.add('ring', { visible: false });
    this.buoy = st.add(model('buoy'), { visible: false, scale: 1.7 });
    st.model('line', [{ kind: 'box', size: [0.018, 0.018, 1], at: [0, 0, 0.5], color: '#ffffff', bright: true }]);
    this.line = st.add('line', { visible: false });
    // Houses.
    for (const id of ['hut', 'oto', 'shed', 'board', 'shrine'] as const) { const p = PLACES[id === 'shrine' ? 'islet' : id], t = st.add(model(id), { x: p.x, z: p.z, y: ground(p.x, p.z), ry: 180 }); this.things.set(id, t); this.keep(t, true, p, 3); }
    st.add(model('rowboat'), { x: PLACES.boat.x, y: ground(PLACES.boat.x, PLACES.boat.z) + 0.02, z: PLACES.boat.z, ry: 70 });
    for (const n of ['pier0', 'pier1', 'bridge', 'well0', 'well1', 'stall', 'guest', 'glass', 'pump', 'vane', 'bath', 'mud0', 'mud1', 'stump', 'frame', 'bell', 'site', 'fruit', 'oranges', 'ferry', 'bibiboat', 'bed0', 'bed1', 'sprout', 'young', 'can', 'rod']) model(n);
    st.model('lamps', LAMPS.map((p) => ({ kind: 'glb', name: 'lamp', at: [p.x, ground(p.x, p.z), p.z] })));
    st.model('benches', BENCHES.map((p) => ({ kind: 'glb', name: 'bench', at: [p.x, ground(p.x, p.z), p.z], turn: [0, p.turn, 0] })));
    this.ferry = st.add('+ferry', { ry: 180, visible: false });
    for (const [i, b] of BEDS.entries()) {
      const y = ground(b.x, b.z), k = i < 12 ? 1 : 0.72;
      this.crops.push({ bed: st.add('+bed0', { x: b.x, y, z: b.z, scale: k, visible: false }), plant: st.add('+sprout', { x: b.x, y: y + 0.02, z: b.z, scale: k, visible: false }), key: '' });
    }
    for (const n of [...STUFF, 'curio', 'clam', 'crab', 'kelp']) model('d-' + n);
    for (const p of DRIFT) this.drift.push(st.add('+d-wood', { x: p.x, y: ground(p.x, p.z), z: p.z, ry: (p.x * 90) % 360, visible: false }));
    for (const p of SHELLS) this.shells.push(st.add('+d-clam', { x: p.x, y: ground(p.x, p.z), z: p.z, ry: 180, scale: 1.25, visible: false }));
    // People.
    const last = isle.s.at ?? { x: -6.4, z: -5 }, at = this.ways.near(last.x, last.z, isle.sea), spot = at >= 0 ? this.ways.spot(at) : { x: 0, z: -5 };
    this.hero = new Walker(st.add('hero'), this.ways, spot, 4.3, st.add('blob'));
    // It hangs on the whole figure, not on the arm: it leans outwards and forwards, clear of the face.
    this.rod = st.add('+rod', { parent: this.hero.thing, x: ROD.x, y: ROD.y, z: ROD.z, rx: ROD.lean, rz: -ROD.out, visible: false });
    this.can = st.add('+can', { parent: this.hero.thing.joint('armR'), x: 0.22, y: -0.5, z: 0.12, visible: false });
    this.hero.y = this.ways.height(spot.x, spot.z);
    this.refresh();
    Object.assign(this.cam, { x: this.hero.x, y: this.hero.y + 0.8, z: this.hero.z });
    this.sky();
  }
  /** Whether something stands or may be built there. */
  private taken(x: number, z: number): boolean {
    if (!this.ways.free(this.ways.cellAt(x, z), -9)) return true;
    if (Object.values(PLACES).some((p) => p.w && Math.abs(p.x - x) < p.w + 0.3 && Math.abs(p.z - z) < p.d + 0.3)) return true;
    return BEDS.some((b) => Math.abs(b.x - x) < 1.3 && Math.abs(b.z - z) < 1.3);
  }

  /** Chooses another picture; `target` is what it looks at, the hero if left out. */
  shoot(shot: Shot, target: { x: number; y: number; z: number } | null = null): void { this.shot = shot; this.target = target; this.light(0.6); }
  light(seconds = 0): void {
    this.stage.mood(moodOf(this.hour(), this.isle.s.weather, this.isle.season, this.shot === 'far' ? (this.isle.s.weather === 'fog' ? 9 : 6) : this.shot === 'title' ? 2 : 1), seconds);
    this.glow.visible = this.isle.has('lamps') && isDark(this.hour());
  }
  /** Light and weather, when the weather has changed. */
  sky(seconds = 0): void {
    const { fire } = this, w = this.isle.s.weather;
    this.light(seconds);
    this.weather?.stop(); this.weather = null;
    if (w === 'rain') this.weather = fire.emitter(RAIN, { x: 40, y: H / 2 + 20, rate: 60, layer: 10, scale: 1 });
    if (w === 'snow') this.weather = fire.emitter(SNOW, { x: 60, y: H / 2 + 20, rate: 14, layer: 10 });
    if (w === 'wind') this.weather = fire.emitter(LEAF, { x: W / 2 + 40, y: 100, rate: 1.6, layer: 10 });
  }

  private put(name: string, model: string | null, at?: Spot & { y?: number; turn?: number }): Thing | null {
    let t = this.things.get(name) ?? null;
    if (!model) { if (t) this.keep(t, false, t); return t; }
    if (!t) {
      t = this.stage.add(model, { x: at!.x, y: at!.y ?? ground(at!.x, at!.z), z: at!.z, ry: at!.turn ?? 180 });
      this.things.set(name, t);
      this.keep(t, true, at!, name === 'lamps' || name === 'benches' || name.startsWith('pier') || name === 'bridge' ? 40 : 3.4);
      if (this.built) { t.scale(0.01); this.grow.push({ thing: t, age: 0 }); }
    } else { if (!this.isOn(t) && this.built) this.grow.push({ thing: t, age: 0 }); this.keep(t, true, t); t.model(model); }
    return t;
  }
  /** Brings the island up to what the rules say: after a repair, a harvest, a new day. */
  refresh(): void {
    const { isle, stage } = this, s = isle.s, has = (id: string): boolean => isle.has(id);
    this.places.clear();
    const key = s.built.join() + '|' + (s.site?.id ?? '') + '|' + DECOR_IDS.filter((d) => has('x-' + d)).join();
    if (key !== this.built) {
      this.ways.set(has);
      const pier = { x: PIER.x, y: 0, z: PIER.from, turn: 180 };
      this.put('pier0', has('pier') ? null : '+pier0', pier); if (has('pier')) this.put('pier1', '+pier1', pier);
      if (has('bridge')) this.put('bridge', '+bridge', { x: (BRIDGE.from + BRIDGE.to) / 2, y: 0, z: BRIDGE.z, turn: 0 });
      this.put('well', has('well') ? '+well1' : '+well0', PLACES.well);
      for (const id of ['stall', 'guest', 'bath'] as const) if (has(id)) this.put(id, '+' + id, PLACES[id]);
      if (has('glass')) this.put('glass', '+glass', { ...PLACES.glass, z: 5.4 });
      if (has('pump') && !this.vane) { const p = this.put('pump', '+pump', PLACES.pump)!; this.vane = stage.add('+vane', { parent: p, y: 3.3, z: 0.38 }); }
      if (has('lamps')) this.put('lamps', 'lamps', { x: 0, y: 0, z: 0, turn: 0 });
      for (const d of DECOR_IDS) { const at = DECOR[d]; if (has('x-' + d)) stage.model('+x-' + d, [{ kind: 'glb', name: 'x-' + d }]); this.put('x-' + d, has('x-' + d) ? '+x-' + d : null, { x: at.x, z: at.z }); }
      if (has('benches')) this.put('benches', 'benches', { x: 0, y: 0, z: 0, turn: 0 });
      this.put('mud', has('raised') ? null : '+mud0', PLACES.mud);
      this.put('up', has('raised') && !has('frame') ? '+mud1' : null, { x: 8.3, z: 16.6 });
      this.put('stump', has('frame') ? null : '+stump', PLACES.bell);
      if (has('frame')) { this.put('frame', '+frame', PLACES.bell); this.put('bell', '+bell', { x: PLACES.bell.x, z: PLACES.bell.z, y: ground(PLACES.bell.x, PLACES.bell.z) + 2.56 }); }
      if (has('orchard')) FRUITS.forEach((f, i) => { this.put('tree' + i, '+fruit', f); this.oranges[i] ??= stage.add('+oranges', { x: f.x, y: ground(f.x, f.z), z: f.z, ry: 180, visible: false }); });
      const site = s.site && { pier: 'pier', stall: 'stall', guest: 'guest', well: null, orchard: 'orchard', bath: 'bath', glass: 'glass', pump: 'pump', frame: null, bridge: 'bridge', benches: null, lamps: null, beds: null, raised: null }[s.site.id];
      const old = this.things.get('site'); if (old) { this.kept.delete(old); old.remove(); this.things.delete('site'); }
      if (site) { const p = PLACES[site as PlaceId]; const t = this.put('site', '+site', p)!; t.x = p.x; t.z = p.z; t.y = ground(p.x, p.z); }
      if (has('pier')) { this.put('bibiboat', '+bibiboat', { x: -3.2, y: 0, z: -25, turn: 180 }); }
      this.glow.visible = has('lamps') && isDark(this.hour());
      this.built = key;
    }
    this.crops.forEach((c, i) => {
      const b = s.beds[i], open = isle.bedOpen(i), g = isle.growth(i), ripe = isle.ripe(i);
      const plant = !b.crop ? '' : ripe ? 'c-' + b.crop : g < 0.34 ? 'sprout' : 'young', k = `${open}${b.wet && !!b.crop}${plant}`;
      if (k === c.key) return;
      c.key = k;
      this.keep(c.bed, open, BEDS[i]); c.bed.model(b.wet && b.crop ? '+bed1' : '+bed0');
      this.keep(c.plant, !!plant, BEDS[i]);
      if (plant) { stage.model('+' + plant, [{ kind: 'glb', name: plant }]); c.plant.model('+' + plant); this.grow.push({ thing: c.plant, age: 0.15 }); }
    });
    this.drift.forEach((t, i) => { const d = s.drift[i]; this.keep(t, !!d, DRIFT[i]); if (d) t.model('+d-' + ((STUFF as readonly string[]).includes(d) ? d : 'curio')); });
    this.shells.forEach((t, i) => { const d = s.shells[i]; this.keep(t, !!d, SHELLS[i]); if (d) t.model('+d-' + d); });
    this.oranges.forEach((t, i) => { this.keep(t, isle.fruitReady(i), FRUITS[i]); });
    for (const w of PEOPLE) {
      const here = isle.here(w) && !(w === 'maro' && s.whistled);
      let f = this.folk.get(w);
      if (here && !f) {
        const p = this.placeOf(w);
        f = new Walker(stage.add(FIGURE[w]), this.ways, p, w === 'teo' ? 2.6 : 1.7, stage.add('blob'));
        f.turn = 180; f.want = p.turn ?? 180; f.y = this.ways.height(p.x, p.z);
        if (w === 'teo') f.thing.scale(0.76); else if (w === 'oto') f.thing.scale(0.9);
        this.folk.set(w, f);
      }
      if (f) { f.here = here; if (!here) f.thing.visible = f.shadow.visible = false; }
    }
    this.ferry.visible = has('pier') && this.ferryOut < 90;
  }
  /** Where somebody likes to be, by hour and tide. */
  placeOf(w: Who): Spot & { turn?: number; clip?: string } { let p = this.places.get(w); if (!p) this.places.set(w, (p = this.find(w))); return p; }
  /** Found once a second at most: `refresh` forgets them. */
  private places = new Map<Who, Spot & { turn?: number; clip?: string }>();
  private find(w: Who): Spot & { turn?: number; clip?: string } {
    const h = this.hour(), late = h >= 16 || h < 5, low = this.isle.isLow, { isle } = this;
    let p: Spot & { turn?: number; clip?: string };
    if (isle.told('lune4') && !isle.told('bell') && isle.s.day >= 23) p = { oto: { x: 5, z: 15.4 }, maro: { x: 0.8, z: -28 }, bibi: { x: 2.9, z: 15.3 }, teo: { x: 3.9, z: 14.4 }, ines: { x: 8.3, z: 16.4 }, rui: { x: 8.6, z: 14.9 }, pell: { x: 7.4, z: 13.8 }, lune: { x: 6.9, z: 15 } }[w];
    else switch (w) {
      case 'oto': p = !isle.told('oto1') ? { x: -1.4, z: -16.9 } : late && isle.told('oto5') ? { x: 4.4, z: 15.6 } : late ? { x: 1.9, z: 4.6 } : { x: 1.7, z: 4.9 }; break;
      case 'maro': p = { x: 0.8, z: -28 }; break;
      case 'bibi': p = { x: -0.8, z: -24.6 }; break;
      case 'teo': p = !low && !late && isle.has('x-swing') ? { x: -7.4, z: -9.1 } : low ? { x: -13.4, z: -1.6 } : late ? { x: 1.8, z: -7 } : { x: 3.6, z: -15.6 }; break;
      case 'ines': p = isle.s.site ? { x: PLACES.shed.x + 1.9, z: -0.2, clip: 'work' } : { x: -9.6, z: 0.7 }; break;
      case 'rui': p = { x: 4, z: -10.4 }; break;
      case 'pell': p = low ? { x: -15.6, z: 0.4 } : { x: -11.6, z: -3.6 }; break;
      case 'lune': p = late && isle.has('x-telescope') ? { x: 3.6, z: 16.4, turn: 0 } : late ? { x: 0.8, z: -21.8 } : { x: 4.8, z: 7.2 }; break;
    }
    const c = this.ways.near(p.x, p.z, this.isle.sea), q = this.ways.spot(c);
    return Math.hypot(q.x - p.x, q.z - p.z) < 0.6 ? p : { ...p, x: q.x, z: q.z };
  }
  /** Shows what the hero holds. */
  hold(what: 'rod' | 'can' | ''): void { this.rod.visible = what === 'rod'; this.can.visible = what === 'can'; }
  mark(at: Spot | null, size = 1): void { this.ring.visible = !!at; if (at) { this.ring.x = at.x; this.ring.z = at.z; this.ring.y = Math.max(this.ways.height(at.x, at.z), this.isle.sea) + 0.06; this.ring.scale(size); } }
  /** The line from the tip of the rod to the float. */
  cast(on: boolean): void { this.buoy.visible = this.line.visible = on; this.hold(on ? 'rod' : ''); }

  update(dt: number, push?: Spot, still = false): void {
    const { isle, hero, cam } = this, sea = isle.sea;
    this.time += dt;
    this.sea.y = sea; this.foam.y = sea + 0.035 + 0.03 * Math.sin(this.time * 0.9);
    const h0 = this.hero, wet = h0.y < sea - 0.05, a0 = this.aim;
    this.wade.visible = wet; if (wet) { this.wade.x = h0.x; this.wade.z = h0.z; this.wade.y = sea + 0.04; this.wade.scale(1 + 0.14 * Math.sin(this.time * 2)); }
    this.light0.visible = !!a0; if (a0) { this.light0.x = a0.x; this.light0.z = a0.z; this.light0.y = Math.max(this.ways.height(a0.x, a0.z), sea); this.light0.scale(1 + 0.09 * Math.sin(this.time * 1.7)); }
    if (this.vane) this.vane.rz = -(this.time * (isle.s.weather === 'wind' ? 70 : 32)) % 360;
    hero.step(dt, sea, push);
    for (const [w, f] of this.folk) {
      if (!f.here) continue;
      f.thing.visible = f.shadow.visible = this.seen(f.x, f.z);
      if (!still) {
        const p = this.placeOf(w);
        if (!f.path.length && Math.hypot(p.x - f.x, p.z - f.z) > 0.9) f.path = this.ways.path(f, p, sea);
        else if (!f.path.length) { f.clip = p.clip ?? ''; if (Math.hypot(hero.x - f.x, hero.z - f.z) < 3) f.face(hero); else f.want = p.turn ?? 180; }
      }
      f.step(dt, sea);
    }
    this.ferry.x = 4.2; this.ferry.z = -27.5 - this.ferryOut; this.ferry.y = sea - 0.62;
    this.ferry.visible = (isle.has('pier') || this.passing) && this.ferryOut < 90;
    const boat = this.things.get('bibiboat'); if (boat) boat.y = Math.max(sea - 0.18, ground(boat.x, boat.z) + 0.02);
    for (const q of this.zones) q.thing.visible = !(q.small && (this.shot === 'title' || this.shot === 'far')) && this.seen(q.x0, q.z0, q.x1, q.z1);
    for (const [t, k] of this.kept) t.visible = k.on && this.seen(k.x - k.r, k.z - k.r, k.x + k.r, k.z + k.r);
    // A house between the eye and the hero goes down into the ground for as long as it would hide the hero.
    for (const [id, high] of Object.entries(HIGH)) {
      const t = this.things.get(id); if (!t) continue;
      const p = PLACES[id as PlaceId], dz = hero.z - p.z, was = this.low[id] ?? 0;
      const goal = this.shot === 'walk' && Math.abs(hero.x - p.x) < p.w + 0.9 && dz > p.d - 0.2 && dz < high * 1.1 + 0.5 ? 1 : 0;
      if (was === goal) continue;
      const now = goal > was ? Math.min(1, was + dt * 2.6) : Math.max(0, was - dt * 2.6);
      this.low[id] = now; t.y = ground(p.x, p.z) - (high - 0.7) * now * now * (3 - 2 * now);
    }
    // New things rise out of the ground, softly and once.
    this.grow = this.grow.filter((g) => { g.age += dt; const t = Math.min(1, g.age / 0.5), k = 1 - (1 - t) ** 3, full = this.crops.some((c, i) => i >= 12 && c.plant === g.thing) ? 0.72 : 1; g.thing.scale(k * full); return t < 1; });
    // A twinkle now and then on what lies on the beach.
    if ((this.twinkle -= dt) < 0 && this.shot === 'walk') {
      this.twinkle = 0.5;
      const lying = [...DRIFT.filter((_, i) => isle.s.drift[i]), ...(isle.isLow ? SHELLS.filter((_, i) => isle.s.shells[i]) : [])].filter((p) => Math.hypot(p.x - hero.x, p.z - hero.z) < 11);
      if (lying.length) { const p = lying[Math.floor(this.time * 2) % lying.length], q = this.stage.toScreen(p.x, ground(p.x, p.z) + 0.35, p.z); if (q) this.fire.burst(TWINKLE, q.x, q.y, { layer: 11 }); }
      if (hero.moving && hero.y < sea - 0.02) { const q = this.stage.toScreen(hero.x, sea, hero.z); if (q) this.fire.burst(RIPPLE, q.x, q.y, { layer: 9 }); }
    }
    // The eye glides after the hero.
    const [sx, sy, sz, fov] = SHOTS[this.shot], talk = this.shot === 'talk';
    // On the beach behind the ferry the eye rises, or the ship would stand in front of the hero.
    const hid = this.shot === 'walk' && this.ferry.visible ? Math.max(0, Math.min(1, (-15.5 - hero.z) / 3)) * Math.max(0, Math.min(1, (5 - Math.abs(hero.x - this.ferry.x)) / 1.6)) : 0;
    const ox = talk ? this.side.x : sx, oy = talk ? this.side.y : sy + hid * 5.4, oz = talk ? this.side.z : sz + hid * 7, to = this.shot !== 'walk' && this.target ? this.target : { x: hero.x, y: hero.y + 0.8, z: hero.z + 1.7 }, k = 1 - Math.exp(-dt * (this.shot === 'walk' ? 5 : 3.2));
    cam.x += (to.x - cam.x) * k; cam.y += (to.y - cam.y) * k; cam.z += (to.z - cam.z) * k;
    cam.ex += (ox - cam.ex) * k; cam.ey += (oy - cam.ey) * k; cam.ez += (oz - cam.ez) * k; cam.fov += (fov - cam.fov) * k;
    this.stage.view.fov = cam.fov;
    this.stage.view.look({ x: cam.x + cam.ex, y: cam.y + cam.ey, z: cam.z + cam.ez }, cam);
    if (this.line.visible) {
      // From the tip of the rod.
      const a = hero.turn * RAD, up = ROD.long * Math.cos(ROD.lean * RAD), side = ROD.x + up * Math.sin(ROD.out * RAD), on = ROD.z + ROD.long * Math.sin(ROD.lean * RAD), b = this.buoy;
      const from = { x: hero.x + side * Math.cos(a) + on * Math.sin(a), y: hero.y + ROD.y + up * Math.cos(ROD.out * RAD), z: hero.z - side * Math.sin(a) + on * Math.cos(a) };
      const dx = b.x - from.x, dy = b.y + 0.3 - from.y, dz = b.z - from.z, flat = Math.hypot(dx, dz);
      Object.assign(this.line, from);
      this.line.ry = turnTo(dx, dz); this.line.rx = Math.atan2(-dy, flat) / RAD; this.line.scale(1, 1, Math.hypot(flat, dy));
    }
  }
  /** What belongs on the island now; it is drawn only while it can be in the picture. */
  private kept = new Map<Thing, Spot & { on: boolean; r: number }>();
  private keep(t: Thing, on: boolean, at: Spot, r = 1): void { const k = this.kept.get(t); if (k) k.on = on; else this.kept.set(t, { on, x: at.x, z: at.z, r }); t.visible = on; }
  private isOn(t: Thing): boolean { return this.kept.get(t)?.on ?? t.visible; }
  /** Whether something there, or in a field from there to x1, z1, can be in the picture. Generous: trees are tall and throw shadows. */
  private seen(x: number, z: number, x1 = x, z1 = z): boolean {
    const { cam, shot } = this;
    if (shot === 'far' || shot === 'title' || cam.ey > 24) return true;
    if (shot === 'talk' || shot === 'land') return x1 > cam.x - 26 && x < cam.x + 26 && z1 > cam.z - 24 && z < cam.z + 30;
    // The field in the picture widens with the distance.
    const wide = 6.5 + 0.21 * Math.max(0, Math.min(z1 - cam.z, 28));
    return x1 > cam.x - wide && x < cam.x + wide && z1 > cam.z - 9 && z < cam.z + 28;
  }
  /** Puts the eye where it belongs at once. */
  jump(): void { for (let i = 0; i < 4; i++) this.update(1); }

  /** The place of the ground under a point of the screen. */
  under(p: Vec2): Spot | null {
    const c = this.cam, k = H / 2 / Math.tan((c.fov * RAD) / 2), l = Math.hypot(c.ex, c.ey, c.ez), f = [-c.ex / l, -c.ey / l, -c.ez / l];
    // Right and up of the picture; the eye never leans.
    const rl = Math.hypot(f[0], f[2]), r = [f[2] / rl, 0, -f[0] / rl], u = [(-f[1] * f[0]) / rl, rl, (-f[1] * f[2]) / rl];
    const d = [0, 1, 2].map((i) => f[i] * k + r[i] * p.x + u[i] * p.y), n = Math.hypot(d[0], d[1], d[2]);
    const at = [c.x + c.ex, c.y + c.ey, c.z + c.ez];
    for (let t = 2; t < 140; t += 0.25) { const x = at[0] + (d[0] / n) * t, y = at[1] + (d[1] / n) * t, z = at[2] + (d[2] / n) * t; if (y <= Math.max(this.ways.height(x, z), this.isle.sea - 0.1)) return { x, z }; }
    return null;
  }
}

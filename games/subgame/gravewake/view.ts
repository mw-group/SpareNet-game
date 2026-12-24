// Gravewake, how the world and the bodies in it are seen. Everything is built from plain blocks on purpose.
// The world is one model per region (floors, walls, standing things), so the whole of it costs one drawing per region;
// only what moves or can vanish (bodies, doors, mist, things to pick up) is placed by itself.

import type { Color } from '../../../engine/api/core';
import type { Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { PARRY_TO, type Fighter } from './rules';
import { LOOK } from './sorts';
import { DOORS, FLOORS, LINKS, PROPS, REGIONS, WALLS, WORLD, regionAt } from './world';

const FLOOR: Record<string, Color> = {
  grass: '#3e4a3c', road: '#56564e', paving: '#4c4a48', dirt: '#4a4034', wood: '#4e3c2c', metal: '#3a4648', bridge: '#5a564c',
  moss: '#34503a', ice: '#8fb4c4', lake: '#5a8aa4', rock: '#55504a', stone: '#8a8474', marble: '#c8c4b8',
};
const WALL: Record<string, Color> = {
  wall: '#3a3d42', low: '#6c706c', dark: '#23252a', frame: '#2c3a3c', glass: '#4a6a5c', icewall: '#6f98ac', pale: '#a8a08a', hedge: '#2c4630', door: '#6b4a2a', rock: '#5a554c', metal: '#3a4648',
};
const WARN = '#ff9a3c', GRAB = '#b78cff';

/** Standing things, as parts around their own foot. */
const PROP: Record<string, Part[]> = {
  stone: [{ kind: 'box', size: [0.7, 1.0, 0.18], at: [0, 0.5, 0], color: '#7d817c', bevel: 0.06 }],
  lamp: [{ kind: 'cylinder', radius: 0.07, height: 2.6, at: [0, 1.3, 0], color: '#2a2a2a' }, { kind: 'box', size: [0.34, 0.4, 0.34], at: [0, 2.75, 0], color: '#ffcf7a', bright: true }],
  stall: [{ kind: 'box', size: [3, 0.9, 1.1], at: [0, 0.45, 0], color: '#5a4630' }, { kind: 'box', size: [3.3, 0.12, 1.5], at: [0, 2.3, 0], color: '#7a3a30' }, { kind: 'box', size: [0.5, 0.3, 0.1], at: [0, 1.9, 0.5], color: '#ffd98a', bright: true }],
  rack: [{ kind: 'box', size: [2.6, 2.6, 0.7], at: [0, 1.3, 0], color: '#20282a' }, { kind: 'box', size: [2.2, 0.08, 0.72], at: [0, 1.8, 0], color: '#6fe0d0', bright: true }, { kind: 'box', size: [2.2, 0.08, 0.72], at: [0, 0.9, 0], color: '#3f9a90', bright: true }],
  portrait: [{ kind: 'box', size: [1.3, 1.7, 0.1], at: [0, 2.0, 0], color: '#6a5a3a' }, { kind: 'box', size: [1.0, 1.4, 0.12], at: [0, 2.0, 0], color: '#2a2630' }, { kind: 'sphere', radius: 0.26, scale: [1, 1.2, 0.2], at: [0, 2.2, 0.08], color: '#e8e2d2' }],
  plant: [{ kind: 'cylinder', radius: 0.14, height: 1.8, at: [0, 0.9, 0], color: '#4a3a28' }, { kind: 'sphere', radius: 0.9, scale: [1, 0.8, 1], at: [0, 2.1, 0], color: '#3d6a3a' }, { kind: 'sphere', radius: 0.5, at: [0.5, 1.5, 0.2], color: '#5f9a4a' }],
  pod: [{ kind: 'box', size: [1.1, 2.3, 0.9], at: [0, 1.15, 0], color: '#a8d0e0', bevel: 0.1 }, { kind: 'box', size: [0.5, 1.5, 0.3], at: [0, 1.0, 0], color: '#4a5a64' }, { kind: 'sphere', radius: 0.17, at: [0, 1.9, 0.05], color: '#b8c8cc' }],
  idol: [{ kind: 'box', size: [0.9, 0.5, 0.9], at: [0, 0.25, 0], color: '#7a7468' }, { kind: 'box', size: [0.6, 1.5, 0.45], at: [0, 1.25, 0], color: '#b0a894', bevel: 0.08 }, { kind: 'sphere', radius: 0.24, at: [0, 2.25, 0], color: '#c8c0a8' }, { kind: 'ring', radius: 0.36, thick: 0.04, at: [0, 2.3, -0.1], turn: [90, 0, 0], color: '#ffe9a8', bright: true }],
  column: [{ kind: 'cylinder', radius: 0.6, height: 8, at: [0, 4, 0], color: '#d8d4c8' }, { kind: 'box', size: [1.6, 0.4, 1.6], at: [0, 0.2, 0], color: '#b8b4a8' }],
  grave: [{ kind: 'sphere', radius: 1, scale: [0.9, 0.22, 1.5], at: [0, 0.05, 0], color: '#5b4d3d' }, { kind: 'box', size: [0.9, 1.0, 0.2], at: [0, 0.5, -1.4], color: '#9a9e98', bevel: 0.08 }, { kind: 'box', size: [0.18, 0.18, 0.18], at: [0.55, 0.3, -1.2], color: '#ffe0a8', bright: true }],
  lift: [{ kind: 'cylinder', radius: 1.3, height: 0.16, at: [0, 0.08, 0], color: '#6a6458' }, { kind: 'box', size: [0.12, 3, 0.12], at: [-1.1, 1.5, 0], color: '#3a362e' }, { kind: 'box', size: [0.12, 3, 0.12], at: [1.1, 1.5, 0], color: '#3a362e' }, { kind: 'box', size: [2.4, 0.12, 0.12], at: [0, 3, 0], color: '#3a362e' }],
  ladder: [{ kind: 'box', size: [0.1, 3.2, 0.1], at: [-0.3, 1.6, 0], color: '#6b5a44' }, { kind: 'box', size: [0.1, 3.2, 0.1], at: [0.3, 1.6, 0], color: '#6b5a44' }, ...[0.5, 1.1, 1.7, 2.3, 2.9].map((y): Part => ({ kind: 'box', size: [0.6, 0.07, 0.07], at: [0, y, 0], color: '#8a7658' }))],
  gate: [{ kind: 'box', size: [0.5, 4.4, 0.5], at: [-1.6, 2.2, 0], color: '#8a8474' }, { kind: 'box', size: [0.5, 4.4, 0.5], at: [1.6, 2.2, 0], color: '#8a8474' }, { kind: 'box', size: [3.7, 0.5, 0.5], at: [0, 4.4, 0], color: '#8a8474' }],
};

/** Turn a standing thing's parts to where it stands in the world. */
function stand(parts: Part[], x: number, y: number, z: number, ry: number): Part[] {
  const a = ry * Math.PI / 180, sin = Math.sin(a), cos = Math.cos(a);
  return parts.map((p): Part => {
    const [px, py, pz] = p.at ?? [0, 0, 0], t = p.turn ?? [0, 0, 0];
    return { ...p, at: [x + px * cos + pz * sin, y + py, z - px * sin + pz * cos], turn: [t[0], t[1] + ry, t[2]] } as Part;
  });
}

/** How thick a slab is drawn: raised ground of the ground regions stands on its own mass, the rest hangs. */
function deep(y: number, region: string, ramp: boolean, look = ''): number {
  if (ramp) return 0.4;
  // Storeys lie over one another, so slabs are thin; only the mountain path stands on rock.
  return look === 'rock' ? 3 : region === 'bridge' ? 0.9 : 0.5;
}

export function buildWorld(stage: Stage3D): void {
  const parts: Part[][] = REGIONS.map(() => []);
  for (const f of FLOORS) {
    const color = FLOOR[f.look] ?? '#555555', w = f.x1 - f.x0, l = f.z1 - f.z0, cx = (f.x0 + f.x1) / 2, cz = (f.z0 + f.z1) / 2;
    const region = REGIONS[f.region].key, into = parts[f.region];
    if (f.to === undefined) { const d = deep(f.y, region, false, f.look); into.push({ kind: 'box', size: [w, d, l], at: [cx, f.y - d / 2, cz], color }); continue; }
    const rise = f.to - f.y, run = f.along === 'x' ? w : l, long = Math.hypot(run, rise), angle = Math.atan2(rise, run) * 180 / Math.PI, cy = (f.y + f.to) / 2 - 0.2;
    // rz lifts the end towards +x, a negative rx the end towards +z.
    const turn: [number, number, number] = f.along === 'x' ? [0, 0, angle] : [-angle, 0, 0];
    into.push({ kind: 'box', size: f.along === 'x' ? [long, 0.4, l] : [w, 0.4, long], at: [cx, cy, cz], turn, color });
    for (const side of [-1, 1]) into.push({ kind: 'box', size: f.along === 'x' ? [long, 0.7, 0.25] : [0.25, 0.7, long], at: f.along === 'x' ? [cx, cy + 0.4, cz + side * l / 2] : [cx + side * w / 2, cy + 0.4, cz], turn, color: '#2e3034' });
  }
  for (const w of WALLS) {
    if (w.unseen || w.door) continue;
    const h = w.look === 'low' ? 1.3 : w.y1 - w.y0;
    parts[w.region].push({ kind: 'box', size: [w.x1 - w.x0, h, w.z1 - w.z0], at: [(w.x0 + w.x1) / 2, w.y0 + h / 2, (w.z0 + w.z1) / 2], color: WALL[w.look] ?? '#3a3d42' });
  }
  for (const p of PROPS) parts[p.region].push(...stand(PROP[p.model], p.x, p.y, p.z, p.ry));
  for (const g of WORLD.graves) parts[regionAt(g.x, g.y, g.z)].push(...stand(PROP.grave, g.x, g.y, g.z, g.face));
  for (const l of LINKS) for (const s of [l.a, l.b]) parts[regionAt(s.x, s.y, s.z)].push(...stand(PROP[l.kind], s.x, s.y, s.z, 0));
  parts.forEach((list, i) => { if (list.length) { stage.model('region' + i, list, { cut: 12 }); stage.add('region' + i); } });

  stage.model('mist', [{ kind: 'box', size: [1, 3.6, 0.5], at: [0, 1.8, 0], color: '#cdd6e8a0' }], 'clear');
  stage.model('door', [{ kind: 'box', size: [1, 3.6, 0.5], at: [0, 1.8, 0], color: '#6b4a2a' }, { kind: 'box', size: [0.12, 0.3, 0.6], at: [0.3, 1.6, 0], color: '#c7a24a' }]);
  stage.model('veil', [{ kind: 'box', size: [2.7, 3.9, 0.2], at: [0, 2.2, 0], color: '#fff2c8b0', bright: true }], 'clear');
  stage.model('soil', [{ kind: 'sphere', radius: 0.28, at: [0, 0.55, 0], color: '#9be0b4', bright: true }], 'shine');
  stage.model('thing', [{ kind: 'box', size: [0.26, 0.26, 0.26], at: [0, 0.5, 0], turn: [35, 45, 0], color: '#e8ecff', bright: true }, { kind: 'sphere', radius: 0.5, scale: [1, 0.15, 1], at: [0, 0.03, 0], color: '#6a5a48' }], 'shine');
  stage.model('spark', [{ kind: 'sphere', radius: 0.3, color: '#ffe7b0' }], 'glow');
  stage.model('bolt', [{ kind: 'sphere', radius: 0.24, color: '#ffb060', bright: true }], 'shine');
  stage.model('mark', [{ kind: 'sphere', radius: 0.16, scale: [1, 1.5, 1], color: '#ff5a48', bright: true }], 'shine');
  stage.model('aim', [{ kind: 'sphere', radius: 0.09, color: '#ffffff', bright: true }], 'shine');
  stage.model('shield', [{ kind: 'box', size: [0.52, 0.74, 0.08], at: [0, 0, 0], color: '#8d9194', bevel: 0.05 }]);
  stage.model('own', [{ kind: 'box', size: [0.42, 0.55, 0.12], at: [0, 0.27, 0], color: '#a9ada6', bevel: 0.04 }]);
  const person = (name: string, coat: Color, hat: Color | null, tool: Part[]): void => stage.model(name, [
    { kind: 'box', size: [0.7, 1.3, 0.5], at: [0, 0.65, 0], color: coat, bevel: 0.08 }, { kind: 'sphere', radius: 0.2, at: [0, 1.5, 0], color: '#c9b9a2' },
    { kind: 'box', size: [0.2, 0.07, 0.08], at: [0, 1.53, 0.17], color: '#1c1c1c' },
    ...(hat ? [{ kind: 'cylinder', radius: 0.36, top: 0.1, height: 0.3, at: [0, 1.78, 0], color: hat } as Part] : []), ...tool,
  ]);
  person('npc-keeper', '#4a463f', '#2b2925', [{ kind: 'box', size: [0.07, 1.7, 0.07], at: [0.5, 0.85, 0.1], color: '#6b5a44' }, { kind: 'box', size: [0.3, 0.36, 0.05], at: [0.5, 1.72, 0.1], color: '#8f9396' }]);
  person('npc-mason', '#5a5a5e', null, [{ kind: 'box', size: [0.8, 0.9, 0.2], at: [0.9, 0.45, 0.3], color: '#9a9e98' }, { kind: 'box', size: [0.08, 0.5, 0.08], at: [0.45, 1.0, 0.3], color: '#3a3a3a' }]);
  person('npc', '#5a4a3a', null, []);
}

/** A door or a wall of mist across an opening: `along` is the direction the opening runs. */
export function across(stage: Stage3D, model: string, at: { x: number; y: number; z: number }, along: 'x' | 'z', wide: number): Thing {
  const t = stage.add(model, { x: at.x, y: at.y, z: at.z, ry: along === 'x' ? 0 : 90 });
  t.scale(wide, 1, 1);
  return t;
}

const made = new Set<string>();
/** Forget which bodies were built: a new stage has none. */
export const newStage = (): void => made.clear();

function body(stage: Stage3D, kind: string): void {
  if (made.has(kind)) return;
  made.add(kind);
  const c = LOOK[kind], k = c.size, glow = c.glow ?? c.blade;
  const parts: Part[] = [
    { kind: 'box', size: [0.2 * k, 0.8 * k, 0.24 * k], at: [-0.16 * k, 0.4 * k, 0], color: c.arm },
    { kind: 'box', size: [0.2 * k, 0.8 * k, 0.24 * k], at: [0.16 * k, 0.4 * k, 0], color: c.arm },
    { kind: 'box', size: [0.64 * k, 0.72 * k, 0.36 * k], at: [0, 1.16 * k, 0], color: c.body, bevel: 0.05 * k },
  ];
  // The head and the face: what is left of a person looks ahead.
  if (c.mark === 'screen') parts.push({ kind: 'box', size: [0.4 * k, 0.34 * k, 0.3 * k], at: [0, 1.72 * k, 0], color: '#161c1e' }, { kind: 'box', size: [0.3 * k, 0.22 * k, 0.04 * k], at: [0, 1.72 * k, 0.15 * k], color: glow, bright: true });
  else parts.push({ kind: 'sphere', radius: (c.mark === 'child' ? 0.34 : 0.2) * k, at: [0, (c.mark === 'child' ? 1.84 : 1.72) * k, 0], color: c.head });
  const face = c.mark === 'child' ? 0.3 : 0.17;
  if (c.mark === 'mask') parts.push({ kind: 'sphere', radius: 0.19 * k, scale: [1, 1.15, 0.35], at: [0, 1.72 * k, 0.13 * k], color: '#f0ece0', bright: true }, { kind: 'box', size: [0.2 * k, 0.03 * k, 0.04 * k], at: [0, 1.76 * k, 0.2 * k], color: '#1c1c1c' });
  else if (c.mark !== 'screen') parts.push({ kind: 'box', size: [0.2 * k, 0.07 * k, 0.08 * k], at: [0, (c.mark === 'child' ? 1.88 : 1.75) * k, face * k], color: '#1c1c1c' });
  const m = c.mark;
  if (m === 'pans') parts.push({ kind: 'box', size: [1.3 * k, 0.08 * k, 0.08 * k], at: [0, 1.52 * k, -0.24 * k], color: glow }, { kind: 'cylinder', radius: 0.22 * k, height: 0.05 * k, at: [-0.62 * k, 1.1 * k, -0.24 * k], color: glow }, { kind: 'cylinder', radius: 0.22 * k, height: 0.05 * k, at: [0.62 * k, 1.1 * k, -0.24 * k], color: glow });
  if (m === 'hump') parts.push({ kind: 'sphere', radius: 0.36 * k, scale: [1.1, 0.9, 0.9], at: [0, 1.4 * k, -0.24 * k], color: c.body });
  if (m === 'child') parts.push({ kind: 'sphere', radius: 0.46 * k, scale: [1, 0.9, 0.9], at: [0, 1.0 * k, 0], color: c.body }, { kind: 'ring', radius: 0.3 * k, thick: 0.04 * k, at: [0, 2.2 * k, 0], color: glow, bright: true });
  if (m === 'leaves') parts.push({ kind: 'sphere', radius: 0.2 * k, at: [-0.36 * k, 1.56 * k, 0], color: glow }, { kind: 'sphere', radius: 0.24 * k, at: [0.3 * k, 1.62 * k, -0.1 * k], color: glow }, { kind: 'sphere', radius: 0.16 * k, at: [0.05 * k, 1.98 * k, -0.05 * k], color: glow });
  if (m === 'roots') for (let i = 0; i < 5; i++) parts.push({ kind: 'cylinder', radius: 0.09 * k, top: 0.03 * k, height: 0.9 * k, at: [Math.sin(i * 1.26) * 0.5 * k, 0.2 * k, Math.cos(i * 1.26) * 0.5 * k], turn: [Math.cos(i * 1.26) * 60, 0, -Math.sin(i * 1.26) * 60], color: '#4a3a28' });
  if (m === 'arms') parts.push({ kind: 'box', size: [0.14 * k, 0.14 * k, 0.6 * k], at: [-0.44 * k, 1.36 * k, 0.3 * k], color: c.arm }, { kind: 'box', size: [0.12 * k, 0.12 * k, 0.5 * k], at: [-0.4 * k, 1.0 * k, 0.25 * k], color: c.arm }, { kind: 'box', size: [0.12 * k, 0.12 * k, 0.5 * k], at: [0.4 * k, 1.0 * k, 0.25 * k], color: c.arm });
  if (m === 'ice') parts.push({ kind: 'box', size: [0.3 * k, 0.4 * k, 0.3 * k], at: [-0.34 * k, 1.5 * k, 0], turn: [20, 30, 15], color: glow }, { kind: 'box', size: [0.24 * k, 0.5 * k, 0.24 * k], at: [0.3 * k, 1.56 * k, -0.1 * k], turn: [-15, 10, -25], color: glow }, { kind: 'box', size: [0.26 * k, 0.3 * k, 0.26 * k], at: [0.1 * k, 0.5 * k, 0.1 * k], turn: [10, 40, 10], color: glow });
  if (m === 'halo') parts.push({ kind: 'ring', radius: 0.3 * k, thick: 0.035 * k, at: [0, 1.76 * k, -0.12 * k], turn: [90, 0, 0], color: glow, bright: true });
  if (m === 'crown') parts.push({ kind: 'ring', radius: 0.2 * k, thick: 0.05 * k, at: [0, 1.93 * k, 0], color: glow, bright: true }, ...[0, 1, 2, 3, 4].map((i): Part => ({ kind: 'box', size: [0.05 * k, 0.16 * k, 0.05 * k], at: [Math.sin(i * 1.26) * 0.2 * k, 2.02 * k, Math.cos(i * 1.26) * 0.2 * k], color: glow, bright: true })));
  if (m === 'beak') parts.push({ kind: 'cylinder', radius: 0.1 * k, top: 0.01, height: 0.4 * k, at: [0, 1.68 * k, 0.32 * k], turn: [90, 0, 0], color: '#c7a24a' }, { kind: 'box', size: [1.5 * k, 0.5 * k, 0.06 * k], at: [0, 1.3 * k, -0.22 * k], color: c.body });
  if (m === 'fins') for (let i = 0; i < 3; i++) parts.push({ kind: 'box', size: [0.06 * k, (0.5 - i * 0.1) * k, 0.3 * k], at: [0, (1.7 - i * 0.3) * k, (-0.3 - i * 0.05) * k], turn: [-30, 0, 0], color: c.blade });
  stage.model('body-' + kind, parts);
  const arm = (name: string, blade: Color, bright: boolean): void => stage.model(name, [
    { kind: 'box', size: [0.15 * k, 0.15 * k, 0.6 * k], at: [0, 0, 0.3 * k], color: c.arm },
    { kind: 'box', size: [0.09 * k, 0.09 * k, c.length * k], at: [0, 0, (0.6 + c.length / 2) * k], color: blade, bright },
  ], bright ? 'shine' : 'solid');
  arm('arm-' + kind, c.blade, false); arm('arm-' + kind + '-warn', WARN, true); arm('arm-' + kind + '-grab', GRAB, true);
}

/** One body on the stage, posed from what its fighter does. */
export class Figure {
  root: Thing; arm: Thing; shield: Thing | null = null; mark: Thing;
  f: Fighter;
  private shown = '';
  constructor(stage: Stage3D, f: Fighter) {
    this.f = f;
    body(stage, f.kind);
    const k = LOOK[f.kind].size;
    this.root = stage.add('body-' + f.kind, { x: f.x, y: f.y, z: f.z, ry: f.face });
    this.arm = stage.add('arm-' + f.kind, { parent: this.root, x: 0.42 * k, y: 1.36 * k, z: 0.05 * k });
    if (f.kind === 'hero') this.shield = stage.add('shield', { parent: this.root, x: -0.46, y: 1.15, z: 0.12 });
    this.mark = stage.add('mark', { parent: this.root, y: 2.25 * k, visible: false });
  }

  pose(guard: number, y: number): void {
    const f = this.f, k = LOOK[f.kind].size, m = f.move, root = this.root;
    root.x = f.x; root.y = y; root.z = f.z; root.ry = f.face;
    // Standing, crouched in a roll, kneeling, lying.
    const tall = f.stance === 'dead' ? Math.max(0.14, 1 - f.t * 4) : f.stance === 'down' ? 0.2 : f.stance === 'broken' ? 0.62 : f.stance === 'roll' ? 0.5 : f.stance === 'heal' ? 0.85 : 1;
    root.scale(1, tall, 1);
    this.mark.visible = f.stance === 'broken' && f.kind !== 'hero';
    let swing = 28, lift = -38, reach = 0.05 * k, look = 'arm-' + f.kind;
    if (m && f.stance === 'windup') {
      const p = Math.min(1, f.t / m.windup), e = p * p * (3 - 2 * p);
      if (m.arc < 45 || m.grab || m.shot) { reach -= 0.55 * k * e; lift = -38 + 30 * e; } else { swing = 28 + 95 * e; lift = -38 - 30 * e; }
      if (f.kind !== 'hero') look += m.grab ? '-grab' : '-warn';
    } else if (m && (f.stance === 'strike' || f.stance === 'recover')) {
      const t = f.stance === 'strike' ? 0 : f.t, cut = Math.min(1, t / 0.1), back = Math.min(1, Math.max(0, (t - 0.1) / Math.max(0.1, m.recover - 0.1)));
      if (m.arc < 45 || m.grab || m.shot) { reach += (-0.55 + 1.25 * cut - 0.7 * back) * k; lift = -8 - 30 * back; } else { swing = 123 - 205 * cut + 110 * back; lift = -68 + 63 * cut - 33 * back; }
    }
    if (f.stance === 'broken' || f.stance === 'dead' || f.stance === 'down') { swing = 80; lift = 20; }
    this.arm.ry = swing; this.arm.rx = lift; this.arm.z = reach;
    if (look !== this.shown) { this.arm.model(look); this.shown = look; }
    if (this.shield) {
      const up = f.stance === 'parry' ? (f.t < PARRY_TO ? 2 : 1) : guard >= 0 ? 1 : 0;
      this.shield.x = up ? -0.12 : -0.46; this.shield.z = up === 2 ? 0.8 : up ? 0.5 : 0.12; this.shield.y = up === 2 ? 1.3 : 1.15;
      this.shield.scale(up === 2 ? 1.3 : 1);
    }
  }
  remove(): void { this.root.remove(); }
}

export { DOORS };

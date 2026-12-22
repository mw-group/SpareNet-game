// Cocos implementation of the 3D stage module.
//
// The fixed scene is a 2D one, so this module makes its own 3D camera in code. It draws before the
// 2D camera and only inside the design screen; the 2D camera then stops clearing the picture and
// draws actors, texts and controls on top. Only the built-in unlit effect is used: it is part of
// every build, 2D projects included.
//
// Games use z forward; Cocos looks along -z. Mirroring z flips the sign of turns around x and y.

import {
  Camera as CcCamera, Color, FogInfo, Material, Mesh, MeshRenderer, Node, Quat, Rect, Vec3, director, gfx, utils, view,
} from 'cc';
import type { Color as HexColor, Vec2 } from '../api/core';
import type { Mood, Paint, Part, Stage3D, Stage3DOptions, Thing, ThingDef, Vec3 as V3, View3D } from '../api/stage3d';
import { parseColor, registerModule, type Runtime } from './runtime';

/** A render layer of its own, so the 2D camera does not draw the stage a second time. */
const LAYER = 1 << 10;
const TECHNIQUE: Record<Paint, number> = { solid: 0, shine: 0, clear: 1, glow: 2 };
const RAD = Math.PI / 180;

type P3 = [number, number, number];
type Rgba = [number, number, number, number];

function rgba(c: HexColor): Rgba { const k = parseColor(c); return [k.r / 255, k.g / 255, k.b / 255, k.a / 255]; }
function mix(a: Rgba, b: Rgba, t: number): Rgba { return [0, 1, 2, 3].map((i) => a[i] + (b[i] - a[i]) * t) as Rgba; }
function unit(v: P3): P3 { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
function cross(a: P3, b: P3): P3 { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function sub(a: P3, b: P3): P3 { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function dot(a: P3, b: P3): number { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

/** Turn a point around x, then z, then y (z forward, so x and y turn the left-handed way). */
function turner(turn?: P3): (p: P3) => P3 {
  if (!turn) return (p) => p;
  const [sx, sy, sz] = turn.map((a) => Math.sin(a * RAD)), [cx, cy, cz] = turn.map((a) => Math.cos(a * RAD));
  return ([x, y, z]) => {
    [y, z] = [y * cx - z * sx, y * sx + z * cx];
    [x, y] = [x * cz - y * sz, x * sz + y * cz];
    [x, z] = [x * cy + z * sy, z * cy - x * sy];
    return [x, y, z];
  };
}

/** Collects the faces of a model, lit, as one mesh. */
class MeshMaker {
  readonly positions: number[] = [];
  readonly colors: number[] = [];
  readonly indices: number[] = [];
  private place: (p: P3) => P3 = (p) => p;
  private bright = false;

  constructor(private sunDir: P3, private sun: number, private ambient: number) {}

  add(part: Part): void {
    const t = turner(part.turn), at = part.at ?? [0, 0, 0];
    this.place = (p) => { const q = t(p); return [q[0] + at[0], q[1] + at[1], q[2] + at[2]]; };
    this.turnOnly = t;
    this.bright = !!part.bright;
    const c = rgba(part.color);
    if (part.kind === 'box') this.box(part.size, part.bevel ?? 0, c, part.bottom ? rgba(part.bottom) : c);
    else if (part.kind === 'cylinder') this.cylinder(part.radius, part.top ?? part.radius, part.height, part.sides ?? 12, part.smooth ?? true, c);
    else if (part.kind === 'sphere') this.sphere(part.radius, part.scale ?? [1, 1, 1], part.detail ?? 8, part.smooth ?? true, c);
    else if (part.kind === 'ring') this.ring(part.radius, part.thick, part.sides ?? 24, part.arc ?? 360, c);
    else this.plate(part.points, part.depth, c);
  }
  private turnOnly: (p: P3) => P3 = (p) => p;

  /**
   * One flat polygon. `out` is a direction pointing away from the solid, `normals` gives each corner
   * its own for a smooth surface. The order of the corners does not matter.
   */
  private face(points: P3[], colors: Rgba | Rgba[], out: P3, normals?: P3[]): void {
    const pts = points.map(this.place);
    let n = unit(cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])));
    const o = this.turnOnly(out);
    const same = dot(n, o) >= 0;
    if (!same) n = [-n[0], -n[1], -n[2]];
    const base = this.positions.length / 3;
    pts.forEach((p, i) => {
      const c = (Array.isArray(colors[0]) ? (colors as Rgba[])[i] : colors) as Rgba;
      const m = normals ? this.turnOnly(normals[i]) : n;
      // Faces that look up get a little sky light, faces that look down lose some.
      const k = this.bright ? 1 : Math.min(1.25, this.ambient * (1 + 0.18 * m[1]) + this.sun * Math.max(0, -dot(m, this.sunDir)));
      this.positions.push(p[0], p[1], -p[2]);
      this.colors.push(Math.min(1, c[0] * k), Math.min(1, c[1] * k), Math.min(1, c[2] * k), c[3]);
    });
    // Mirroring z reverses the winding.
    for (let i = 1; i + 1 < pts.length; i++) this.indices.push(base, same ? base + i + 1 : base + i, same ? base + i : base + i + 1);
  }

  private box([w, h, d]: P3, bevel: number, top: Rgba, bottom: Rgba): void {
    const x = w / 2, y = h / 2, z = d / 2, b = Math.min(bevel, x, y, z);
    const paint = (pts: P3[]): Rgba[] => pts.map((p) => mix(bottom, top, h ? p[1] / h + 0.5 : 1));
    const put = (pts: P3[], out: P3): void => this.face(pts, paint(pts), out);
    const X = x - b, Y = y - b, Z = z - b;
    for (const s of [-1, 1]) {
      put([[s * x, -Y, -Z], [s * x, Y, -Z], [s * x, Y, Z], [s * x, -Y, Z]], [s, 0, 0]);
      put([[-X, s * y, -Z], [X, s * y, -Z], [X, s * y, Z], [-X, s * y, Z]], [0, s, 0]);
      put([[-X, -Y, s * z], [X, -Y, s * z], [X, Y, s * z], [-X, Y, s * z]], [0, 0, s]);
    }
    if (b <= 0) return;
    for (const s of [-1, 1]) for (const t of [-1, 1]) {
      put([[s * x, t * Y, -Z], [s * X, t * y, -Z], [s * X, t * y, Z], [s * x, t * Y, Z]], [s, t, 0]);
      put([[s * x, -Y, t * Z], [s * X, -Y, t * z], [s * X, Y, t * z], [s * x, Y, t * Z]], [s, 0, t]);
      put([[-X, s * y, t * Z], [-X, s * Y, t * z], [X, s * Y, t * z], [X, s * y, t * Z]], [0, s, t]);
      for (const u of [-1, 1]) put([[s * x, t * Y, u * Z], [s * X, t * y, u * Z], [s * X, t * Y, u * z]], [s, t, u]);
    }
  }

  private cylinder(r0: number, r1: number, h: number, sides: number, smooth: boolean, c: Rgba): void {
    const at = (i: number): [number, number] => { const a = (i / sides) * Math.PI * 2; return [Math.cos(a), Math.sin(a)]; };
    const slope = (r0 - r1) / (h || 1);
    const low: P3[] = [], high: P3[] = [];
    for (let i = 0; i < sides; i++) {
      const [ax, az] = at(i), [bx, bz] = at(i + 1);
      low.push([ax * r0, -h / 2, az * r0]); high.push([ax * r1, h / 2, az * r1]);
      const na = unit([ax, slope, az]), nb = unit([bx, slope, bz]), out: P3 = [ax + bx, slope * 2, az + bz];
      const quad: P3[] = [[ax * r0, -h / 2, az * r0], [bx * r0, -h / 2, bz * r0], [bx * r1, h / 2, bz * r1], [ax * r1, h / 2, az * r1]];
      const ns = [na, nb, nb, na];
      // A cone has no width at one end: leave that corner out, or the face would have no direction.
      if (r1 <= 0) { quad.pop(); ns.pop(); } else if (r0 <= 0) { quad.splice(1, 1); ns.splice(1, 1); }
      this.face(quad, c, out, smooth ? ns : undefined);
    }
    if (r0 > 0) this.face(low, c, [0, -1, 0]);
    if (r1 > 0) this.face(high, c, [0, 1, 0]);
  }

  private sphere(r: number, s: P3, rings: number, smooth: boolean, c: Rgba): void {
    const around = rings + (rings % 2) + 2;
    const at = (i: number, j: number): P3 => {
      const a = (i / rings - 0.5) * Math.PI, b = (j / around) * Math.PI * 2;
      return [Math.cos(a) * Math.cos(b), Math.sin(a), Math.cos(a) * Math.sin(b)];
    };
    const spot = (p: P3): P3 => [p[0] * r * s[0], p[1] * r * s[1], p[2] * r * s[2]];
    const norm = (p: P3): P3 => unit([p[0] / s[0], p[1] / s[1], p[2] / s[2]]);
    for (let i = 0; i < rings; i++) for (let j = 0; j < around; j++) {
      let q = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)];
      if (i === 0) q = [q[0], q[2], q[3]]; else if (i === rings - 1) q = [q[0], q[1], q[2]];
      const out = q.reduce<P3>((m, p) => [m[0] + p[0], m[1] + p[1], m[2] + p[2]], [0, 0, 0]);
      this.face(q.map(spot), c, out, smooth ? q.map(norm) : undefined);
    }
  }

  private ring(r: number, thick: number, sides: number, arc: number, c: Rgba): void {
    const n = 6;
    const at = (i: number, j: number): { p: P3; n: P3 } => {
      const a = (i / sides) * arc * RAD, b = (j / n) * Math.PI * 2;
      const m: P3 = [Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)];
      return { n: m, p: [Math.cos(a) * r + m[0] * thick, m[1] * thick, Math.sin(a) * r + m[2] * thick] };
    };
    for (let i = 0; i < sides; i++) for (let j = 0; j < n; j++) {
      const q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)];
      this.face(q.map((v) => v.p), c, [q[0].n[0] + q[2].n[0], q[0].n[1] + q[2].n[1], q[0].n[2] + q[2].n[2]], q.map((v) => v.n));
    }
  }

  private plate(points: [number, number][], depth: number, c: Rgba): void {
    const z = depth / 2;
    const area = points.reduce((a, p, i) => { const q = points[(i + 1) % points.length]; return a + p[0] * q[1] - q[0] * p[1]; }, 0);
    for (const tri of triangles(area < 0 ? [...points].reverse() : points)) for (const s of [-1, 1]) this.face(tri.map((p) => [p[0], p[1], s * z] as P3), c, [0, 0, s]);
    points.forEach((p, i) => {
      const q = points[(i + 1) % points.length], k = area < 0 ? -1 : 1;
      this.face([[p[0], p[1], -z], [q[0], q[1], -z], [q[0], q[1], z], [p[0], p[1], z]], c, [k * (q[1] - p[1]), -k * (q[0] - p[0]), 0]);
    });
  }

  build(): Mesh {
    return utils.MeshUtils.createMesh({ positions: this.positions, colors: this.colors, indices: this.indices, primitiveMode: gfx.PrimitiveMode.TRIANGLE_LIST });
  }
}

/** Cut an outline (counter-clockwise, no holes) into triangles by taking off one corner at a time. */
function triangles(outline: [number, number][]): [number, number][][] {
  const left = [...outline], out: [number, number][][] = [];
  const side = (a: number[], b: number[], c: number[]): number => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  while (left.length > 3) {
    const n = left.length;
    const i = left.findIndex((b, k) => {
      const a = left[(k + n - 1) % n], c = left[(k + 1) % n];
      if (side(a, b, c) <= 0) return false;
      return !left.some((p) => p !== a && p !== b && p !== c && side(a, b, p) >= 0 && side(b, c, p) >= 0 && side(c, a, p) >= 0);
    });
    if (i < 0) break;
    out.push([left[(i + n - 1) % n], left[i], left[(i + 1) % n]]);
    left.splice(i, 1);
  }
  out.push(left);
  return out;
}

export class ThingImpl implements Thing {
  private p = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 };
  constructor(private stage: StageImpl, readonly node: Node, private renderer: MeshRenderer | null, def: ThingDef) {
    Object.assign(this.p, { x: def.x ?? 0, y: def.y ?? 0, z: def.z ?? 0, rx: def.rx ?? 0, ry: def.ry ?? 0, rz: def.rz ?? 0 });
    this.move(); this.spin();
    if (def.scale !== undefined) this.scale(def.scale);
    if (def.visible === false) node.active = false;
  }
  private move(): void { this.node.setPosition(this.p.x, this.p.y, -this.p.z); }
  /** Take over where the node is now. For the physics layer, which moves the node itself. */
  readNode(): void {
    const at = this.node.position, e = this.node.eulerAngles;
    this.p.x = at.x; this.p.y = at.y; this.p.z = -at.z;
    this.p.rx = -e.x; this.p.ry = -e.y; this.p.rz = e.z;
  }
  private spin(): void { this.node.setRotationFromEuler(-this.p.rx, -this.p.ry, this.p.rz); }
  get x() { return this.p.x; } set x(v) { this.p.x = v; this.move(); }
  get y() { return this.p.y; } set y(v) { this.p.y = v; this.move(); }
  get z() { return this.p.z; } set z(v) { this.p.z = v; this.move(); }
  get rx() { return this.p.rx; } set rx(v) { this.p.rx = v; this.spin(); }
  get ry() { return this.p.ry; } set ry(v) { this.p.ry = v; this.spin(); }
  get rz() { return this.p.rz; } set rz(v) { this.p.rz = v; this.spin(); }
  scale(x: number, y = x, z = x): void { this.node.setScale(x, y, z); }
  get visible() { return this.node.active; } set visible(v) { if (this.node.active !== v) this.node.active = v; }
  model(name: string): void { if (this.renderer) this.stage.dress(this.renderer, name); }
  remove(): void { this.node.destroy(); }
}

class StageImpl implements Stage3D {
  private root = new Node('stage3d');
  private eye = new Node('eye');
  private sky: Node;
  private camera: CcCamera;
  private flat: CcCamera;
  private flatClear: number;
  private models: Record<string, { mesh: Mesh; paint: Paint }> = {};
  private paints: Partial<Record<Paint, Material>> = {};
  private skyMaterial: Material;
  private light: { dir: P3; sun: number; ambient: number };
  private at: V3 = { x: 0, y: 2, z: -5 };
  private to: V3 = { x: 0, y: 1, z: 0 };
  private rollBy = 0;
  private shakeBy = 0;
  private shakeLeft = 0;
  private gone = false;
  private now: Looks;
  private fade: { from: Looks; to: Looks; t: number; seconds: number } | null = null;
  readonly view: View3D;

  constructor(private rt: Runtime, opts: Stage3DOptions) {
    const scene = director.getScene()!;
    this.light = { dir: unit(opts.light?.dir ?? [0.4, -1, 0.6]), sun: opts.light?.sun ?? 0.55, ambient: opts.light?.ambient ?? 0.6 };
    this.root.layer = this.eye.layer = LAYER;
    scene.addChild(this.root);
    this.root.addChild(this.eye);

    this.flat = rt.root.getComponentInChildren(CcCamera)!;
    this.flatClear = this.flat.clearFlags;
    this.flat.clearFlags = CcCamera.ClearFlag.DEPTH_ONLY;

    const cam = (this.camera = this.eye.addComponent(CcCamera));
    cam.priority = this.flat.priority - 1;
    cam.visibility = LAYER;
    cam.clearFlags = CcCamera.ClearFlag.SOLID_COLOR;
    cam.clearColor = parseColor(opts.sky.horizon);
    cam.projection = CcCamera.ProjectionType.PERSPECTIVE;
    cam.fovAxis = CcCamera.FOVAxis.VERTICAL;
    cam.fov = 60;
    cam.near = 0.1;
    cam.far = Math.max(200, (opts.fog?.far ?? 200) * 1.5);

    const fog = scene.globals.fog;
    fog.enabled = !!opts.fog;
    fog.type = FogInfo.FogType.LINEAR;

    // The sky is a small ball around the viewer, painted first and without depth: too near for haze.
    this.skyMaterial = new Material();
    this.skyMaterial.initialize({
      effectName: 'builtin-unlit', technique: 0, defines: { USE_VERTEX_COLOR: true },
      states: { priority: 0, rasterizerState: { cullMode: gfx.CullMode.NONE }, depthStencilState: { depthTest: false, depthWrite: false } },
    });
    this.sky = new Node('sky');
    this.sky.layer = LAYER;
    this.root.addChild(this.sky);
    this.sky.addComponent(MeshRenderer).setSharedMaterial(this.skyMaterial, 0);
    this.now = looks(opts);
    this.wear(this.now);

    const self = this;
    this.view = {
      look(eye, target) { self.at = { ...eye }; self.to = { ...target }; self.aim(); },
      get fov() { return cam.fov; }, set fov(v) { cam.fov = v; },
      get roll() { return self.rollBy; }, set roll(v) { self.rollBy = v; self.aim(); },
      shake(strength, seconds) { self.shakeBy = strength; self.shakeLeft = seconds; },
    };
    this.frame();
    this.aim();
  }

  model(name: string, parts: Part[], paint: Paint = 'solid'): void {
    if (this.models[name]) return;
    const maker = new MeshMaker(this.light.dir, this.light.sun, this.light.ambient);
    for (const p of parts) maker.add(p);
    this.models[name] = { mesh: maker.build(), paint };
  }

  mood(next: Mood, seconds = 0): void {
    this.fade = seconds > 0 ? { from: this.now, to: looks(next), t: 0, seconds } : null;
    if (!this.fade) this.wear(looks(next));
  }

  private wear(l: Looks): void {
    this.now = l;
    const r = this.sky.getComponent(MeshRenderer)!, old = r.mesh;
    r.mesh = skyBall(l.top, l.horizon, l.bottom);
    old?.destroy();
    this.camera.clearColor = ccColor(l.horizon);
    const fog = director.getScene()!.globals.fog;
    if (fog.enabled) { fog.fogColor = ccColor(l.fog); fog.fogStart = l.near; fog.fogEnd = l.far; }
    for (const paint of ['solid', 'clear'] as Paint[]) this.paints[paint]?.setProperty('mainColor', ccColor(l.tint));
  }

  private material(paint: Paint): Material {
    let m = this.paints[paint];
    if (!m) {
      m = this.paints[paint] = new Material();
      m.initialize({ effectName: 'builtin-unlit', technique: TECHNIQUE[paint], defines: { USE_VERTEX_COLOR: true } });
      if (paint === 'solid' || paint === 'clear') m.setProperty('mainColor', ccColor(this.now.tint));
    }
    return m;
  }

  dress(renderer: MeshRenderer, name: string): void {
    const m = this.models[name];
    if (!m) throw new Error(`stage3d: there is no model "${name}"`);
    if (renderer.mesh === m.mesh) return;
    renderer.mesh = m.mesh;
    renderer.setSharedMaterial(this.material(m.paint), 0);
  }

  add(model: string | null, def: ThingDef = {}): Thing {
    const node = new Node(model ?? 'joint');
    node.layer = LAYER;
    let renderer: MeshRenderer | null = null;
    if (model !== null) { renderer = node.addComponent(MeshRenderer); this.dress(renderer, model); }
    (def.parent ? (def.parent as ThingImpl).node : this.root).addChild(node);
    return new ThingImpl(this, node, renderer, def);
  }

  private aim(): void {
    const { at, to } = this;
    this.eye.setPosition(at.x, at.y, -at.z);
    const dir = new Vec3(at.x - to.x, at.y - to.y, -(at.z - to.z)).normalize();
    const q = new Quat();
    Quat.fromViewUp(q, dir);
    if (this.rollBy) Quat.multiply(q, q, Quat.fromAxisAngle(new Quat(), Vec3.UNIT_Z, this.rollBy * RAD));
    this.eye.setRotation(q);
    this.sky.setPosition(this.eye.position);
  }

  /** The 3D picture fills exactly the design screen, whatever the shape of the window. */
  private frame(): void {
    const all = view.getVisibleSize(), { width, height } = this.rt.def.screen;
    const w = Math.min(1, width / all.width), h = Math.min(1, height / all.height), old = this.camera.rect;
    if (Math.abs(old.width - w) > 1e-4 || Math.abs(old.height - h) > 1e-4) this.camera.rect = new Rect((1 - w) / 2, (1 - h) / 2, w, h);
  }

  toScreen(x: number, y: number, z: number): Vec2 | null {
    const p = new Vec3(x, y, -z).subtract(this.eye.position);
    const q = Quat.invert(new Quat(), this.eye.rotation);
    Vec3.transformQuat(p, p, q);
    if (p.z > -this.camera.near) return null;
    const k = this.rt.def.screen.height / 2 / Math.tan((this.camera.fov * RAD) / 2) / -p.z;
    return { x: p.x * k, y: p.y * k };
  }

  update(dt: number): void {
    this.frame();
    const f = this.fade;
    if (f) {
      const before = Math.floor((f.t / f.seconds) * 30);
      f.t = Math.min(f.seconds, f.t + dt);
      // Thirty steps are smooth enough, and the sky is not rebuilt in every frame.
      if (Math.floor((f.t / f.seconds) * 30) > before) this.wear(blend(f.from, f.to, f.t / f.seconds));
      if (f.t >= f.seconds) this.fade = null;
    }
    if (this.shakeLeft <= 0) return;
    this.shakeLeft -= dt;
    this.aim();
    if (this.shakeLeft <= 0) return;
    const k = this.shakeBy, p = this.eye.position;
    this.eye.setPosition(p.x + (Math.random() * 2 - 1) * k, p.y + (Math.random() * 2 - 1) * k, p.z);
  }

  dispose(): void {
    if (this.gone) return;
    this.gone = true;
    if (this.flat.isValid) this.flat.clearFlags = this.flatClear;
    const scene = director.getScene();
    if (scene) scene.globals.fog.enabled = false;
    const skyMesh = this.sky.getComponent(MeshRenderer)?.mesh;
    this.root.destroy();
    skyMesh?.destroy();
    for (const m of Object.values(this.models)) m.mesh.destroy();
    for (const m of Object.values(this.paints)) m?.destroy();
    this.skyMaterial.destroy();
  }
}

/** A mood as plain numbers, so that two can be mixed. */
interface Looks { top: Rgba; horizon: Rgba; bottom: Rgba; fog: Rgba; tint: Rgba; near: number; far: number }
function looks(m: Mood): Looks {
  return {
    top: rgba(m.sky.top), horizon: rgba(m.sky.horizon), bottom: rgba(m.sky.bottom), fog: rgba(m.fog?.color ?? m.sky.horizon),
    tint: rgba(m.tint ?? '#ffffff'), near: m.fog?.near ?? 0, far: m.fog?.far ?? 1,
  };
}
function blend(a: Looks, b: Looks, t: number): Looks {
  return {
    top: mix(a.top, b.top, t), horizon: mix(a.horizon, b.horizon, t), bottom: mix(a.bottom, b.bottom, t), fog: mix(a.fog, b.fog, t),
    tint: mix(a.tint, b.tint, t), near: a.near + (b.near - a.near) * t, far: a.far + (b.far - a.far) * t,
  };
}
function ccColor(c: Rgba): Color { return new Color(c[0] * 255, c[1] * 255, c[2] * 255, c[3] * 255); }

function skyBall(top: Rgba, horizon: Rgba, bottom: Rgba): Mesh {
  const rows: [number, Rgba][] = [[-90, bottom], [-14, bottom], [0, horizon], [16, mix(horizon, top, 0.55)], [42, top], [90, top]];
  const n = 16, positions: number[] = [], colors: number[] = [], indices: number[] = [];
  rows.forEach(([deg, c], i) => {
    for (let j = 0; j <= n; j++) {
      const a = deg * RAD, b = (j / n) * Math.PI * 2;
      positions.push(Math.cos(a) * Math.cos(b), Math.sin(a), Math.cos(a) * Math.sin(b));
      colors.push(...c);
      if (i && j) { const k = i * (n + 1) + j; indices.push(k, k - 1, k - n - 1, k - 1, k - n - 2, k - n - 1); }
    }
  });
  return utils.MeshUtils.createMesh({ positions, colors, indices, primitiveMode: gfx.PrimitiveMode.TRIANGLE_LIST });
}

let current: StageImpl | null = null;

registerModule('stage3d', (rt, opts) => {
  // Cocos destroys nodes at the end of the frame, so the stage of the scene just left may still be there.
  // It has to give the 2D camera and the haze back before the new one takes them.
  current?.dispose();
  const stage = (current = new StageImpl(rt, opts as Stage3DOptions));
  // The core destroys a scene's actors when the scene ends; this invisible one takes the stage with it.
  rt.spawn({ x: 0, y: 0 }).node.once(Node.EventType.NODE_DESTROYED, () => stage.dispose());
  return { api: stage, update: (dt) => stage.update(dt) };
});

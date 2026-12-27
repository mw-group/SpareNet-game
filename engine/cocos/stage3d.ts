// Cocos implementation of the 3D stage module.
//
// The fixed scene is a 2D one, so this module makes its own 3D camera in code. It draws before the
// 2D camera and only inside the design screen; the 2D camera then stops clearing the picture and
// draws actors, texts and controls on top. Only the built-in unlit effect is used: it is part of
// every build, 2D projects included.
//
// Games use z forward; Cocos looks along -z. Mirroring z flips the sign of turns around x and y.

import {
  Camera as CcCamera, Color, FogInfo, ImageAsset, Mat4, Material, Mesh, MeshRenderer, Node, Quat, Rect, Skeleton, SkinnedMeshRenderer, SpriteFrame, Texture2D, Vec3,
  builtinResMgr, director, gfx, isValid, utils, view, Vec4, RenderTexture, Sprite, UITransform, game,
} from 'cc';
import type { Color as HexColor, Vec2 } from '../api/core';
import type { CardDef, FeetPlan, Lamp, ModelLook, Mood, Paint, Part, PlayOptions, Stage3D, Stage3DOptions, Thing, ThingDef, Torch, TorchDef, Vec3 as V3, View3D } from '../api/stage3d';
import { mixPose, restMatrices, restPose, sample, slotsOf, type GlbClip, type GlbModel, type Pose } from './glb';
import { parseColor, registerModule, type Runtime } from './runtime';
import { liveParts } from './live';

/** A render layer of its own, so the 2D camera does not draw the stage a second time. */
const LAYER = 1 << 10;
/** Things held by the viewer are drawn by a camera of their own, after the rest and with a fresh depth. */
const HELD = 1 << 11;
/** Each viewer has a sky ball of its own around it, which the other viewer must not see. */
const SKY = [1 << 12, 1 << 13];

/** One viewer: where it stands, how it looks, and the camera that draws its picture. */
interface Eye { node: Node; camera: CcCamera; sky: Node; at: V3; to: V3; roll: number; shakeBy: number; shakeLeft: number; /** The angle the game asked for, where the camera's own is wider (see StageImpl.grow). */ fov?: number }
const TECHNIQUE: Record<Paint, number> = { solid: 0, shine: 0, clear: 1, glow: 2, cut: 0 };
/** The technique of lit.effect for what a model file calls _veil and _veilnear. */
const VEIL = 3;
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

/** Where a sheet is white, for corners without a place of their own on it: two pixels in from its corner at 2048. */
const WHITE = 0.001;

/** Collects the faces of a model, lit, as one mesh. */
class MeshMaker {
  readonly positions: number[] = [];
  readonly colors: number[] = [];
  readonly indices: number[] = [];
  readonly uvs: number[] = [];
  /** Kept for painted ground only. */
  normals: number[] | null = null;
  private place: (p: P3) => P3 = (p) => p;
  private bright = false;
  private lamps: { at: P3; color: Rgba; radius: number; power: number }[];
  private tile: [number, number];

  constructor(private sunDir: P3, private sun: number, private ambient: number, lamps: Lamp[] = [], private cut = 0, tile: number | [number, number] = 1, private files: Record<string, GlbModel> = {}, private sheet = false) {
    this.lamps = lamps.map((l) => ({ at: l.at, color: rgba(l.color), radius: l.radius, power: l.power ?? 1 }));
    this.tile = typeof tile === 'number' ? [tile, tile] : tile;
  }

  /** One corner: its lit colour and its place on the picture. `p` is already placed, `m` is the way the surface looks there. */
  private corner(p: P3, m: P3, c: Rgba, flat: P3, u0 = WHITE, v0 = WHITE): void {
    // Faces that look up get a little sky light, faces that look down lose some.
    const k = this.bright ? 1 : Math.min(1.25, this.ambient * (1 + 0.18 * m[1]) + this.sun * Math.max(0, -dot(m, this.sunDir)));
    let r = c[0] * k, g = c[1] * k, b = c[2] * k;
    if (!this.bright) for (const l of this.lamps) {
      const to = sub(l.at, p), d = Math.hypot(to[0], to[1], to[2]);
      if (d >= l.radius) continue;
      const fall = (1 - d / l.radius) ** 2;
      // A surface turned away still gets a little, as light bounces in a room.
      const a = l.power * fall * (0.25 + 0.75 * Math.max(0, d > 1e-6 ? dot(m, to) / d : 1));
      r += c[0] * l.color[0] * a; g += c[1] * l.color[1] * a; b += c[2] * l.color[2] * a;
    }
    this.positions.push(p[0], p[1], -p[2]);
    this.normals?.push(m[0], m[1], -m[2]);
    this.colors.push(Math.min(1, r), Math.min(1, g), Math.min(1, b), c[3]);
    if (this.sheet) { this.uvs.push(u0, v0); return; }
    // The picture lies flat on the face: floors and ceilings from above, walls from the side they face.
    const ax = Math.abs(flat[0]), ay = Math.abs(flat[1]), az = Math.abs(flat[2]);
    const [u, v] = ay >= ax && ay >= az ? [p[0], p[2]] : ax >= az ? [p[2], p[1]] : [p[0], p[1]];
    this.uvs.push(u / this.tile[0], -v / this.tile[1]);
  }

  add(part: Part): void {
    const t = turner(part.turn), at = part.at ?? [0, 0, 0];
    this.place = (p) => { const q = t(p); return [q[0] + at[0], q[1] + at[1], q[2] + at[2]]; };
    this.turnOnly = t;
    this.bright = !!part.bright;
    if (part.kind === 'glb') { this.glb(part.name, part.scale ?? 1, rgba(part.color ?? '#ffffff'), !!part.bright); return; }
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
    const colorOf = (i: number): Rgba => (Array.isArray(colors[0]) ? (colors as Rgba[])[i] : colors) as Rgba;
    const normalOf = (i: number): P3 => (normals ? this.turnOnly(normals[i]) : n);
    if (this.cut > 0) {
      // Large faces are cut into small triangles, so that light worked out at corners can change along them.
      type V = { p: P3; m: P3; c: Rgba };
      const mid = (a: V, b: V): V => ({ p: [(a.p[0] + b.p[0]) / 2, (a.p[1] + b.p[1]) / 2, (a.p[2] + b.p[2]) / 2], m: normals ? unit([a.m[0] + b.m[0], a.m[1] + b.m[1], a.m[2] + b.m[2]]) : a.m, c: mix(a.c, b.c, 0.5) });
      const far = (a: V, b: V): number => Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]);
      const emit = (a: V, b: V, c: V, depth: number): void => {
        const ab = far(a, b), bc = far(b, c), ca = far(c, a), longest = Math.max(ab, bc, ca);
        if (longest <= this.cut || depth >= 7) {
          const base = this.positions.length / 3;
          for (const v of [a, b, c]) this.corner(v.p, v.m, v.c, n);
          this.indices.push(base, same ? base + 2 : base + 1, same ? base + 1 : base + 2);
          return;
        }
        // Halve the longest side; the order of the corners stays the same.
        if (longest === ab) { const m = mid(a, b); emit(a, m, c, depth + 1); emit(m, b, c, depth + 1); }
        else if (longest === bc) { const m = mid(b, c); emit(a, b, m, depth + 1); emit(a, m, c, depth + 1); }
        else { const m = mid(c, a); emit(a, b, m, depth + 1); emit(m, b, c, depth + 1); }
      };
      const vs = pts.map((p, i): V => ({ p, m: normalOf(i), c: colorOf(i) }));
      for (let i = 1; i + 1 < vs.length; i++) emit(vs[0], vs[i], vs[i + 1], 0);
      return;
    }
    const base = this.positions.length / 3;
    pts.forEach((p, i) => this.corner(p, normalOf(i), colorOf(i), n));
    // Mirroring z reverses the winding.
    for (let i = 1; i + 1 < pts.length; i++) this.indices.push(base, same ? base + i + 1 : base + i, same ? base + i : base + i + 1);
  }

  /**
   * A model from a .glb file, as it stands in its rest pose. Its corners are shared as in the file (one corner,
   * one light value), so a piece of furniture costs as many corners here as it has in Blender.
   */
  private glb(name: string, scale: number | P3, tint: Rgba, bright: boolean): void {
    const file = this.files[name];
    if (!file) throw new Error(`stage3d: there is no model "${name}" in assets.models`);
    const s: P3 = typeof scale === 'number' ? [scale, scale, scale] : scale;
    const rest = restOf(file);
    file.nodes.forEach((node, index) => {
      if (node.mesh < 0) return;
      const m = rest.subarray(index * 16, index * 16 + 16);
      for (const prim of file.meshes[node.mesh].prims) {
        const material = file.materials[prim.material], k = material?.color ?? [1, 1, 1, 1];
        this.bright = bright || material?.paint === 'shine';
        const base = this.positions.length / 3, count = prim.positions.length / 3;
        const ps = prim.positions, ns = prim.normals, cs = prim.colors, us = prim.uvs;
        for (let v = 0; v < count; v++) {
          const x = ps[v * 3], y = ps[v * 3 + 1], z = ps[v * 3 + 2];
          // The file is right-handed with z towards the viewer; the stage has z away. Turning the model half round
          // (as a placed model is) and mirroring z comes to the same as changing the sign of x.
          const p: P3 = [-(m[0] * x + m[4] * y + m[8] * z + m[12]) * s[0], (m[1] * x + m[5] * y + m[9] * z + m[13]) * s[1], (m[2] * x + m[6] * y + m[10] * z + m[14]) * s[2]];
          let n: P3 = [0, 1, 0];
          if (ns) { const a = ns[v * 3], b = ns[v * 3 + 1], c = ns[v * 3 + 2]; n = unit([-(m[0] * a + m[4] * b + m[8] * c), m[1] * a + m[5] * b + m[9] * c, m[2] * a + m[6] * b + m[10] * c]); }
          const c: Rgba = cs ? [cs[v * 4] * k[0] * tint[0], cs[v * 4 + 1] * k[1] * tint[1], cs[v * 4 + 2] * k[2] * tint[2], cs[v * 4 + 3] * k[3] * tint[3]] : [k[0] * tint[0], k[1] * tint[1], k[2] * tint[2], k[3] * tint[3]];
          const turned = this.turnOnly(n);
          if (us) this.corner(this.place(p), turned, c, turned, us[v * 2], us[v * 2 + 1]); else this.corner(this.place(p), turned, c, turned);
        }
        // Changing the sign of x turned every triangle over, and so does the mirrored z of this mesh: the order stays.
        const ix = prim.indices;
        for (let i = 0; i + 2 < ix.length; i += 3) this.indices.push(base + ix[i], base + ix[i + 1], base + ix[i + 2]);
      }
    });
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
    return utils.MeshUtils.createMesh({ positions: this.positions, colors: this.colors, uvs: this.uvs, normals: this.normals ?? undefined, indices: this.indices, primitiveMode: gfx.PrimitiveMode.TRIANGLE_LIST }, undefined, BOUNDS);
  }
}

/** Where the nodes of a file stand in its rest pose; worked out once per file. */
const rests = new WeakMap<GlbModel, Float32Array>();
function restOf(file: GlbModel): Float32Array {
  let r = rests.get(file);
  if (!r) rests.set(file, (r = restMatrices(file)));
  return r;
}

/** A picture that can repeat: the build draws with WebGL 1, where only sizes that are powers of two may. */
function repeating(image: ImageAsset, most = 1024): Texture2D {
  const pow = (v: number): number => Math.min(most, 2 ** Math.round(Math.log2(Math.max(2, v)))), w = pow(image.width), h = pow(image.height);
  let data = image.data as unknown as HTMLCanvasElement | ImageBitmap;
  // An unpacked picture of the right size goes as it is.
  if (!(typeof ImageBitmap !== 'undefined' && data instanceof ImageBitmap && data.width === w && data.height === h)) {
    const canvas = document.createElement('canvas');
    canvas.width = w; canvas.height = h;
    canvas.getContext('2d')!.drawImage(data as CanvasImageSource, 0, 0, w, h);
    data = canvas;
  }
  const t = new Texture2D();
  // Smaller copies for the distance are made by the graphics card; set before the picture goes in.
  t.setMipFilter(Texture2D.Filter.LINEAR);
  t.image = new ImageAsset(data);
  t.setWrapMode(Texture2D.WrapMode.REPEAT, Texture2D.WrapMode.REPEAT);
  t.setFilters(Texture2D.Filter.LINEAR, Texture2D.Filter.LINEAR);
  return t;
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

// A mesh that knows the box around its corners is left out by the base engine while no viewer can see that
// box (behind the viewer, off to the side); without the box it was drawn in every frame wherever it stood.
const BOUNDS = { calculateBounds: true };

export class ThingImpl implements Thing {
  private p = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 };
  /** Set for things that keep turning to the viewer. */
  readonly face: ThingDef['face'];
  /** For watchers (live.ts): the number this thing goes by, how it came here, and the model it wears or waits to wear. */
  id = 0;
  named: string | null;
  constructor(private stage: StageImpl, readonly node: Node, private renderer: MeshRenderer | null, def: ThingDef, readonly born: Born = {}) {
    this.face = def.face;
    this.named = born.g ? null : (born.m ?? null);
    stage.enrol(this);
    Object.assign(this.p, { x: def.x ?? 0, y: def.y ?? 0, z: def.z ?? 0, rx: def.rx ?? 0, ry: def.ry ?? 0, rz: def.rz ?? 0 });
    this.move(); this.spin();
    if (def.scale !== undefined) this.scale(def.scale);
    if (def.visible === false) node.active = false;
  }
  /** Where the node stands, for watchers: place, turn, size and whether it is on. */
  state(into: number[]): void {
    const p = this.node.position, q = this.node.rotation, s = this.node.scale;
    into[0] = r3(p.x); into[1] = r3(p.y); into[2] = r3(p.z);
    // What keeps turning to the viewer does so on the watcher's side too.
    if (this.face) { into[3] = into[4] = into[5] = 0; into[6] = 1; } else { into[3] = r4(q.x); into[4] = r4(q.y); into[5] = r4(q.z); into[6] = r4(q.w); }
    into[7] = r3(s.x); into[8] = r3(s.y); into[9] = r3(s.z);
    into[10] = this.node.active ? 1 : 0;
    into.length = 11;
  }
  /** What paints this thing, if it is a built model. */
  get shown(): MeshRenderer | null { return this.renderer; }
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
  /** A model asked for while the thing could not be seen; the base engine would lose it, so it is put on when the thing shows. */
  private wanted: string | null = null;
  get visible() { return this.node.active; } set visible(v) { if (this.node.active !== v) this.node.active = v; if (v) this.wear(); }
  model(name: string): void {
    if (!this.renderer) return;
    this.stage.modelNamed(name);
    this.wanted = name;
    this.named = name;
    if (!this.wear()) this.stage.waiting.add(this);
  }
  /** Puts the wanted model on once the thing is shown (it may be hidden through a parent). True when nothing is left to do. */
  wear(): boolean {
    if (this.wanted === null || !this.renderer) return true;
    if (!this.node.activeInHierarchy) return false;
    this.stage.dress(this.renderer, this.wanted);
    this.wanted = null;
    return true;
  }
  remove(): void { this.stage.forget(this); this.node.destroy(); }

  // Only models from .glb files have clips, bones and named parts: see FigureImpl.
  get clips(): string[] { return []; }
  get clip(): string { return ''; }
  get playing(): boolean { return false; }
  get time(): number { return 0; } set time(_v: number) { /* nothing to set */ }
  get speed(): number { return 1; } set speed(_v: number) { /* nothing to set */ }
  play(clip: string, _opts?: PlayOptions): void { throw new Error(`stage3d: "${this.node.name}" has no clip "${clip}": only models from assets.models have clips`); }
  learn(model: string): void { throw new Error(`stage3d: "${this.node.name}" cannot learn the clips of "${model}": only models from assets.models have clips`); }
  joint(bone: string, _axes?: 'bone' | 'figure'): Thing { throw new Error(`stage3d: "${this.node.name}" has no bone "${bone}": only models from assets.models have bones`); }
  show(part: string, _on: boolean): void { throw new Error(`stage3d: "${this.node.name}" has no part "${part}": only models from assets.models have named parts`); }
  feet(_plan: FeetPlan | null): void { throw new Error(`stage3d: "${this.node.name}" has no feet: only models from assets.models have bones`); }
}

/** Shared by all feet: worked with and forgotten within one call. */
const V = Array.from({ length: 9 }, () => new Vec3()), Q = [new Quat(), new Quat(), new Quat()];
/** Turns a bone so that what lay in the direction `from` lies in the direction `to`, both in the world. */
function swing(bone: Node, from: Vec3, to: Vec3): void {
  Vec3.normalize(from, from); Vec3.normalize(to, to);
  Quat.rotationTo(Q[0], from, to);
  bone.setWorldRotation(Quat.multiply(Q[1], Q[0], bone.worldRotation));
}

/** Thing.feet: bends the legs of a figure after its pose, so that its feet are on the ground that is there. */
class Feet {
  private legs: { thigh: Node; shin: Node; foot: Node; off: number; at: number | null }[];
  private hips: Node;
  private drop = 0;
  constructor(private plan: FeetPlan, private figure: Node, bone: (name: string) => Node) {
    this.legs = plan.legs.map(([a, b, c]) => ({ thigh: bone(a), shin: bone(b), foot: bone(c), off: 0, at: null }));
    this.hips = bone(plan.hips);
  }
  /** The nodes hold the clean pose of the clip. */
  step(dt: number): void {
    const { plan, legs, hips } = this, sole = plan.sole ?? 0.08, reach = plan.reach ?? 0.45, base = this.figure.worldPosition.y;
    // A step comes at once under a moving foot; the legs follow it within a few pictures, the whole body slower.
    const quick = 1 - Math.exp(-90 * dt), back = 1 - Math.exp(-35 * dt), slow = 1 - Math.exp(-4 * dt);
    let low = 0, moved = Math.abs(this.drop) > 1e-4;
    for (const l of legs) {
      const at = l.foot.worldPosition, y = plan.floor(at.x, -at.z);
      if (y === null) { l.off -= l.off * back; l.at = null; }
      else {
        // The height under it is followed in the world, not from the figure: who runs up a steep slope rises himself, and the foot that stands must not rise with him.
        const was = l.at === null ? base + l.off : Math.abs(y - l.at) > reach ? y : l.at;
        l.off = Math.max(-reach, Math.min(reach, was + (y - was) * quick - base)); l.at = base + l.off;
      }
      // Only a foot that stands pulls the body down, not one in the air over the next step.
      if (at.y - base - sole < 0.12) low = Math.min(low, l.off);
      if (Math.abs(l.off) > 1e-4) moved = true;
    }
    this.drop += (Math.max(-(plan.sink ?? 0.08), low) - this.drop) * slow;
    if (!moved) return;
    const [hip, knee, foot, goal, way, bend, a, b, c] = V;
    // Where the feet were before the hips went down.
    const was = legs.map((l) => l.foot.worldPosition.y);
    hip.set(hips.worldPosition); hip.y += this.drop; hips.setWorldPosition(hip);
    legs.forEach((l, i) => {
      hip.set(l.thigh.worldPosition); knee.set(l.shin.worldPosition); foot.set(l.foot.worldPosition); Q[2].set(l.foot.worldRotation);
      goal.set(foot.x, was[i] + l.off, foot.z);
      const upper = Vec3.distance(hip, knee), lower = Vec3.distance(knee, foot), most = (upper + lower) * 0.999;
      Vec3.subtract(way, goal, hip);
      const far = Math.max(1e-4, way.length()), d = Math.min(far, most);
      way.multiplyScalar(1 / far); Vec3.scaleAndAdd(goal, hip, way, d);
      // The knee stays in the plane it is in, and goes on bending to the same side.
      Vec3.subtract(a, knee, hip); Vec3.scaleAndAdd(bend, a, way, -Vec3.dot(a, way));
      if (bend.length() < 1e-4) { Vec3.transformQuat(bend, Vec3.FORWARD, this.figure.worldRotation); Vec3.scaleAndAdd(bend, bend, way, -Vec3.dot(bend, way)); }
      bend.normalize();
      const along = (upper * upper - lower * lower + d * d) / (2 * d), out = Math.sqrt(Math.max(0, upper * upper - along * along));
      Vec3.multiplyScalar(b, way, along); Vec3.scaleAndAdd(b, b, bend, out);
      swing(l.thigh, a, b);
      c.set(l.shin.worldPosition);
      Vec3.subtract(a, l.foot.worldPosition, c); Vec3.subtract(b, goal, c);
      swing(l.shin, a, b);
      l.foot.setWorldRotation(Q[2]);
    });
  }
}

/** What all placed copies of one .glb file share. */
interface Kit {
  file: GlbModel;
  /** One mesh per material of each mesh of the file, made when first placed. */
  meshes: Mesh[][];
  skeletons: Skeleton[];
  slots: Int32Array;
  rest: Pose;
  pictures: (Texture2D | null)[];
}

/** A placed model from a .glb file: its own nodes for the file's objects and bones, and the clip it plays. */
class FigureImpl extends ThingImpl {
  private now: GlbClip | null = null;
  private at = 0;
  private rate = 1;
  private loop = true;
  private running = false;
  private then: (() => void) | null = null;
  /** The pose shown now, and the one a fade started from. */
  private pose: Pose;
  private from: Pose;
  private fadeAll = 0;
  private fadeLeft = 0;
  /** With PlayOptions.flow: the clip that was playing, which runs on while the fade lasts. */
  private old: { clip: GlbClip; at: number; rate: number; loop: boolean } | null = null;
  /** A pose has to be written to the nodes once more. */
  private dirty = false;
  private joints: Record<string, ThingImpl> = {};
  private plant: Feet | null = null;

  uses(kit: Kit): boolean { return this.kit === kit; }

  /** For watchers (live.ts): counted up whenever the clip, its time or its speed is set, and whenever a part is shown or hidden. */
  beat = 0;
  partsBeat = 0;
  readonly partsOn: Record<string, boolean> = {};
  clipNow(): [string, number, number, number, number] { return [this.now?.name ?? '', r3(this.at), this.rate, this.running ? 1 : 0, this.loop ? 1 : 0]; }

  /** `stand` is the node the file's objects hang on. `made` is empty for clothes (ThingDef.on), which go by the bones of another figure. */
  constructor(private owner: StageImpl, node: Node, def: ThingDef, private kit: Kit, private made: Node[], private parts: Record<string, Node[]>, readonly stand: Node, born: Born = {}) {
    super(owner, node, null, def, born);
    this.pose = new Float32Array(kit.rest);
    this.from = new Float32Array(kit.rest);
  }

  /** Clothes go with the clips of whoever wears them. */
  get clips(): string[] { return this.made.length ? Object.keys(this.kit.file.clips) : []; }
  get clip(): string { return this.now?.name ?? ''; }
  get playing(): boolean { return this.running; }
  get time(): number { return this.at; }
  set time(v: number) { this.at = Math.max(0, Math.min(this.now?.length ?? 0, v)); this.dirty = true; this.beat++; }
  get speed(): number { return this.rate; } set speed(v: number) { if (v !== this.rate) this.beat++; this.rate = v; }
  model(): void { throw new Error(`stage3d: "${this.node.name}" comes from a file; place another model instead of changing this one`); }

  play(clip: string, opts: PlayOptions = {}): void {
    const next = this.made.length ? this.kit.file.clips[clip] : undefined;
    if (!next) throw new Error(`stage3d: "${this.node.name}" has no clip "${clip}". It has: ${this.clips.join(', ') || 'none'}`);
    this.beat++;
    if (opts.speed !== undefined) this.rate = opts.speed;
    if (next === this.now && this.running && !opts.restart) { this.loop = opts.loop ?? true; if (opts.then) this.then = opts.then; return; }
    const fade = opts.fade ?? 0.15;
    // The fade starts from the pose on screen, wherever the last clip or the last fade had got to.
    if (fade > 0) this.from.set(this.pose);
    // A figure in full motion would stop dead for the length of the fade: with `flow` its old clip runs on meanwhile.
    // Not out of a fade that is still under way, where the pose on screen is no clip's own.
    this.old = opts.flow && fade > 0 && this.now && this.running && this.fadeLeft <= 0 ? { clip: this.now, at: this.at, rate: this.rate, loop: this.loop } : null;
    this.fadeAll = this.fadeLeft = fade;
    this.now = next;
    this.at = 0;
    this.loop = opts.loop ?? true;
    this.then = opts.then ?? null;
    this.running = true;
    this.dirty = true;
  }

  learn(model: string): void { this.owner.teach(this.kit, this.node.name, model); }
  /** The model's list of moved nodes has grown: both poses keep what they hold, and the new nodes start at rest. */
  wider(from: Int32Array): void {
    const kit = this.kit, over = (was: Pose): Pose => {
      const now = new Float32Array(kit.rest);
      from.forEach((slot, node) => { if (slot >= 0) now.set(was.subarray(slot * 10, slot * 10 + 10), kit.slots[node] * 10); });
      return now;
    };
    this.pose = over(this.pose); this.from = over(this.from);
    this.dirty = true;
  }

  /** Move the clip on and put the pose on the nodes. */
  step(dt: number): void {
    const clip = this.now;
    if (!clip) return;
    let ended = false;
    if (this.running && dt > 0) {
      this.at += dt * this.rate;
      if (this.at >= clip.length) {
        if (this.loop && clip.length > 0) this.at %= clip.length;
        else { this.at = clip.length; this.running = false; ended = true; }
      } else if (this.at < 0) this.at = this.loop && clip.length > 0 ? clip.length + (this.at % clip.length) : 0;
      this.dirty = true;
    }
    if (this.fadeLeft > 0) {
      this.fadeLeft = Math.max(0, this.fadeLeft - dt);
      this.dirty = true;
      const o = this.old;
      if (o && dt > 0) {
        o.at += dt * o.rate;
        const len = o.clip.length;
        if (o.loop && len > 0) o.at = ((o.at % len) + len) % len; else o.at = Math.max(0, Math.min(len, o.at));
      }
    } else this.old = null;
    // A figure that is hidden keeps its time running but costs nothing more.
    if ((this.dirty || this.plant) && this.node.activeInHierarchy) {
      this.dirty = false;
      const pose = this.pose, moved = this.kit.file.moved;
      pose.set(this.kit.rest);
      sample(clip, this.at, this.kit.slots, pose);
      if (this.fadeLeft > 0) {
        let t = 1 - this.fadeLeft / this.fadeAll;
        if (this.old) {
          this.from.set(this.kit.rest);
          sample(this.old.clip, this.old.at, this.kit.slots, this.from);
          // Eased at both ends, so that neither clip is left nor met with a jerk.
          t = t * t * (3 - 2 * t);
        }
        mixPose(this.from, pose, t, pose);
      }
      for (let i = 0; i < moved.length; i++) {
        const n = this.made[moved[i]], o = i * 10;
        n.setPosition(pose[o], pose[o + 1], pose[o + 2]);
        n.setRotation(pose[o + 3], pose[o + 4], pose[o + 5], pose[o + 6]);
        n.setScale(pose[o + 7], pose[o + 8], pose[o + 9]);
      }
      this.plant?.step(dt);
    }
    if (ended) { const f = this.then; this.then = null; f?.(); }
  }

  joint(bone: string, axes: 'bone' | 'figure' = 'bone'): Thing {
    const key = axes + ':' + bone;
    const known = this.joints[key];
    if (known) return known;
    const index = this.kit.file.nodes.findIndex((n) => n.name === bone);
    if (index >= 0 && !this.made[index]) throw new Error(`stage3d: "${this.node.name}" is worn by a figure and has no bones of its own; ask the figure for "${bone}"`);
    if (index < 0) throw new Error(`stage3d: "${this.node.name}" has no bone "${bone}". It has: ${this.kit.file.nodes.map((n) => n.name).join(', ')}`);
    // The file's objects stand half a turn round inside the thing; this turns what hangs here back.
    const back = new Node('back');
    back.setRotationFromEuler(0, 180, 0);
    if (axes === 'figure') {
      // The way the bone lies in the file's resting pose, all its parents counted in, is taken out first:
      // what is left is only what the bone has turned since.
      const rest = new Quat();
      for (let i = index; i >= 0; i = this.kit.file.nodes[i].parent) { const r = this.kit.file.nodes[i].r; Quat.multiply(rest, new Quat(r[0], r[1], r[2], r[3]), rest); }
      back.setRotation(Quat.multiply(new Quat(), Quat.invert(rest, rest), back.rotation));
    }
    const node = new Node('joint:' + bone);
    back.layer = node.layer = this.node.layer;
    this.made[index].addChild(back);
    back.addChild(node);
    return (this.joints[key] = new ThingImpl(this.owner, node, null, {}, { j: [this.id, bone, axes] }));
  }

  feet(plan: FeetPlan | null): void {
    this.dirty = true;
    this.plant = plan && new Feet(plan, this.node, (name) => {
      const i = this.kit.file.nodes.findIndex((n) => n.name === name);
      if (i < 0) throw new Error(`stage3d: "${this.node.name}" has no bone "${name}". It has: ${this.kit.file.nodes.map((n) => n.name).join(', ')}`);
      return this.made[i];
    });
  }

  show(part: string, on: boolean): void {
    const nodes = this.parts[part];
    if (!nodes) throw new Error(`stage3d: "${this.node.name}" has no part "${part}". It has: ${Object.keys(this.parts).join(', ')}`);
    for (const n of nodes) if (n.active !== on) n.active = on;
    this.partsOn[part] = on; this.partsBeat++;
  }
}

class StageImpl implements Stage3D {
  private root = new Node('stage3d');
  private eye = new Node('eye');
  private sky: Node;
  private camera: CcCamera;
  private flat: CcCamera;
  private flatClear: number;
  private models: Record<string, { mesh: Mesh; paint: Paint; picture?: string; texture?: Texture2D; twoSided?: boolean; facing?: boolean }> = {};
  private paints: Record<string, Material> = {};
  private textures: Record<string, Texture2D> = {};
  /** What a model is painted with (its `picture`), and the images that lie in it. */
  private wears = new Map<string, string[]>();
  private facing: ThingImpl[] = [];
  private kits: Record<string, Kit> = {};
  private figures: FigureImpl[] = [];
  /** What drop() took out of use: destroyed a frame or two later, when nothing is drawn with it any more. */
  private trash: { destroy(): unknown }[][] = [[], []];
  private onRelease = (name: string): void => this.drop(name);
  /** Base colours of materials that came with a file, by the key of the material. */
  private factors: Record<string, Rgba> = {};
  private hand: Node | null = null;
  private handCamera: CcCamera | null = null;
  private skyMaterial: Material;
  private light: { dir: P3; sun: number; ambient: number };
  private eyes: Eye[] = [];
  private how: 'none' | 'rows' | 'columns' = 'none';
  readonly views: View3D[] = [];
  private gone = false;
  /** Whether this stage paints with lit.effect, the four places for torches, and whether the materials must hear of a change. */
  private torching = false;
  private torches: ({ at: V3; radius: number; color: Rgba; power: number } | null)[] = [null, null, null, null];
  private torchesChanged = false;
  /** Only models a torch reaches are painted the torches' way (opts.torches 'near'). */
  private torchNear = false;
  /** Renderers that are painted without torches just now. */
  private dark = new WeakSet<MeshRenderer>();
  /** Middle and reach of each model's mesh, in its own measures. */
  private rounds = new Map<Mesh, { at: Vec3; far: number }>();
  private now: Looks;
  private fade: { from: Looks; to: Looks; t: number; seconds: number } | null = null;
  readonly view: View3D;
  /** For watchers (live.ts): this stage's number, what was defined on it, every thing by its number, and what the watchers know. */
  readonly serial = ++stages;
  private defs = new Map<string, { n: number; call: unknown[]; json?: string }>();
  private defCount = 0;
  private things = new Map<number, ThingImpl>();
  private thingCount = 0;
  private sweepAt = 256;
  private looksRev = 0;
  private told = newSeen();

  constructor(private rt: Runtime, private opts: Stage3DOptions) {
    const scene = director.getScene()!;
    this.light = { dir: unit(opts.light?.dir ?? [0.4, -1, 0.6]), sun: opts.light?.sun ?? 0.55, ambient: opts.light?.ambient ?? 0.6 };
    if (opts.torches && !rt.effects.lit) throw new Error("stage3d: torches need effects: ['lit'] in the game's assets");
    this.torching = !!opts.torches;
    this.torchNear = opts.torches === 'near';
    this.dots = Math.max(0.3, Math.min(1, opts.dots ?? 1));
    this.root.layer = this.eye.layer = LAYER;
    scene.addChild(this.root);
    rt.releasing.add(this.onRelease);
    this.root.addChild(this.eye);

    this.flat = rt.root.getComponentInChildren(CcCamera)!;
    this.flatClear = this.flat.clearFlags;
    this.flat.clearFlags = CcCamera.ClearFlag.DEPTH_ONLY;

    const cam = (this.camera = this.eye.addComponent(CcCamera));
    cam.priority = this.flat.priority - 2;
    cam.visibility = LAYER | SKY[0];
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
    this.sky.layer = SKY[0];
    this.root.addChild(this.sky);
    this.sky.addComponent(MeshRenderer).setSharedMaterial(this.skyMaterial, 0);
    this.now = looks(opts);
    this.wear(this.now);

    this.eyes.push({ node: this.eye, camera: cam, sky: this.sky, at: { x: 0, y: 2, z: -5 }, to: { x: 0, y: 1, z: 0 }, roll: 0, shakeBy: 0, shakeLeft: 0 });
    this.view = this.viewOf(this.eyes[0]);
    this.views.push(this.view);
    this.frame();
    this.aim(this.eyes[0]);
  }

  private viewOf(e: Eye): View3D {
    const self = this;
    return {
      look(eye, target) { e.at = { ...eye }; e.to = { ...target }; self.aim(e); },
      get fov() { return e.fov ?? e.camera.fov; }, set fov(v) { e.fov = v; self.lens(e); },
      get roll() { return e.roll; }, set roll(v) { e.roll = v; self.aim(e); },
      shake(strength, seconds) { e.shakeBy = strength; e.shakeLeft = seconds; },
    };
  }

  split(how: 'none' | 'rows' | 'columns'): void {
    if (how === this.how) return;
    this.how = how;
    let second = this.eyes[1];
    if (how !== 'none' && !second) {
      // The second viewer is made when first asked for: a camera like the first, and its own sky ball.
      const first = this.eyes[0], node = new Node('eye-2'), sky = new Node('sky-2');
      node.layer = LAYER; sky.layer = SKY[1];
      this.root.addChild(node); this.root.addChild(sky);
      const cam = node.addComponent(CcCamera);
      cam.priority = first.camera.priority;
      cam.visibility = LAYER | SKY[1];
      cam.clearFlags = CcCamera.ClearFlag.SOLID_COLOR;
      cam.clearColor = first.camera.clearColor;
      cam.projection = CcCamera.ProjectionType.PERSPECTIVE;
      cam.fovAxis = CcCamera.FOVAxis.VERTICAL;
      cam.fov = first.camera.fov; cam.near = first.camera.near; cam.far = first.camera.far;
      const r = sky.addComponent(MeshRenderer);
      r.setSharedMaterial(this.skyMaterial, 0);
      r.mesh = first.sky.getComponent(MeshRenderer)!.mesh;
      second = { node, camera: cam, sky, at: { ...first.at }, to: { ...first.to }, roll: 0, shakeBy: 0, shakeLeft: 0 };
      this.eyes.push(second);
      this.aim(second);
    }
    if (second) { second.node.active = second.sky.active = how !== 'none'; }
    this.views.length = 0;
    this.views.push(this.view);
    if (how !== 'none') this.views.push(this.viewOf(second));
    this.frame(true);
  }

  /** The stage's own copy of a picture, made the first time that a model wears it. */
  private laid(name: string, most?: number): Texture2D {
    const image = this.rt.laid[name] ?? (this.rt.images[name]?.texture as Texture2D | undefined)?.image;
    if (!image) throw new Error(`stage3d: there is no image "${name}"`);
    return this.textures[name] ??= repeating(image, most);
  }

  model(name: string, parts: Part[], look: Paint | ModelLook = 'solid'): void {
    if (this.models[name]) return;
    this.defs.set(name, { n: ++this.defCount, call: ['m', parts, look] });
    const l: ModelLook = typeof look === 'string' ? { paint: look } : look;
    const maker = new MeshMaker(this.light.dir, this.light.sun, this.light.ambient, l.lamps, l.cut ?? 0, l.tile ?? 1, this.rt.models, (l.fit === 'file' && !!l.image) || !!l.ground);
    // Torches ask which way a face looks.
    if (l.ground || l.relief || this.torching) maker.normals = [];
    for (const p of parts) maker.add(p);
    if (l.ground) { const picture = this.groundPaint(l.ground, !!l.twoSided); this.wears.set(picture, l.ground.images); this.models[name] = { mesh: maker.build(), paint: 'solid', picture }; return; }
    let texture: Texture2D | undefined;
    if (l.image) {
      texture = this.laid(l.image, l.fit === 'file' ? 2048 : 1024);
    }
    if (l.relief) {
      if (!l.image || l.fit === 'file') throw new Error("stage3d: relief needs an image that is laid flat (fit 'lay')");
      const picture = this.reliefPaint(l.image, texture!, l.relief, typeof l.tile === 'number' ? l.tile : (l.tile?.[0] ?? 1), !!l.twoSided);
      this.wears.set(picture, [l.image, l.relief.height]);
      this.models[name] = { mesh: maker.build(), paint: 'solid', picture };
      return;
    }
    if (l.image) this.wears.set('tile:' + l.image, [l.image]);
    this.models[name] = { mesh: maker.build(), paint: l.paint ?? 'solid', picture: l.image && 'tile:' + l.image, texture, twoSided: l.twoSided || undefined, facing: this.torching || undefined };
  }

  drop(name: string): void {
    const built = this.models[name], kit = this.kits[name];
    if (!built && !kit) return;
    const still = (): never => { throw new Error(`stage3d: drop("${name}"): something on the stage still shows this model; remove it first`); };
    if (built) {
      // Removed things are destroyed at the end of the frame; until then they do not count.
      const shown = director.getScene()!.getComponentsInChildren(MeshRenderer);
      if (shown.some((r) => isValid(r.node, true) && r.mesh === built.mesh)) still();
      delete this.models[name];
      this.defs.delete(name);
      this.trash[0].push(built.mesh);
      if (built.picture) this.bare(built.picture);
    }
    if (kit) {
      if (this.figures.some((f) => f.uses(kit))) still();
      delete this.kits[name];
      for (const list of kit.meshes) this.trash[0].push(...list);
      this.trash[0].push(...kit.skeletons);
      // The materials that hold the file's pictures go too, since the pictures may be let go next.
      for (const key of Object.keys(this.paints)) {
        if (key.indexOf(`|file:${name}:`) < 0) continue;
        this.trash[0].push(this.paints[key]);
        delete this.paints[key];
        delete this.factors[key];
      }
    }
  }
  /** A model is gone that was painted with this. When it was the last one, the paint goes too, and with it the stage's copies of pictures of assets.laid that lie in no other. */
  private bare(picture: string): void {
    const names = this.wears.get(picture);
    if (!names?.some((n) => this.rt.isLaid(n)) || Object.values(this.models).some((m) => m.picture === picture)) return;
    this.wears.delete(picture);
    for (const key of Object.keys(this.paints)) if (key.split('|')[1] === picture) { this.trash[0].push(this.paints[key]); delete this.paints[key]; delete this.factors[key]; }
    const left = new Set([...this.wears.values()].flat());
    for (const n of names) if (this.textures[n] && !left.has(n) && this.rt.isLaid(n)) { this.trash[0].push(this.textures[n]); delete this.textures[n]; }
  }

  private emptyTrash(all = false): void {
    for (const item of this.trash[1]) item.destroy();
    this.trash = [[], this.trash[0]];
    if (all) this.emptyTrash();
  }

  card(name: string, def: CardDef): void {
    if (this.models[name]) return;
    this.defs.set(name, { n: ++this.defCount, call: ['c', def] });
    const frame = def.frame === undefined ? this.rt.images[def.image] : this.rt.sheets[def.image]?.[def.frame];
    if (!frame) throw new Error(`stage3d: there is no image "${def.image}"${def.frame === undefined ? '' : ' with frame ' + def.frame}`);
    const tex = frame.texture as Texture2D, r = frame.rect;
    const h = def.height, w = def.width ?? (h * r.width) / r.height;
    const y0 = def.origin === 'middle' ? -h / 2 : 0, c = rgba(def.color ?? '#ffffff');
    // The picture's top left corner is 0, 0.
    const u0 = r.x / tex.width, u1 = (r.x + r.width) / tex.width, v0 = r.y / tex.height, v1 = (r.y + r.height) / tex.height;
    const mesh = utils.MeshUtils.createMesh({
      positions: [-w / 2, y0, 0, w / 2, y0, 0, w / 2, y0 + h, 0, -w / 2, y0 + h, 0],
      uvs: [u0, v1, u1, v1, u1, v0, u0, v0],
      colors: [...c, ...c, ...c, ...c],
      indices: [0, 1, 2, 0, 2, 3],
      primitiveMode: gfx.PrimitiveMode.TRIANGLE_LIST,
    }, undefined, BOUNDS);
    this.models[name] = { mesh, paint: def.paint ?? 'cut', picture: 'card:' + def.image, texture: tex, twoSided: true };
  }

  forget(t: ThingImpl): void {
    this.things.delete(t.id);
    const i = this.facing.indexOf(t);
    if (i >= 0) this.facing.splice(i, 1);
    const k = this.figures.indexOf(t as FigureImpl);
    if (k >= 0) this.figures.splice(k, 1);
  }

  mood(next: Mood, seconds = 0): void {
    this.fade = seconds > 0 ? { from: this.now, to: looks(next), t: 0, seconds } : null;
    if (!this.fade) this.wear(looks(next));
  }

  private wear(l: Looks): void {
    this.now = l;
    this.looksRev++;
    const old = this.sky.getComponent(MeshRenderer)!.mesh, ball = skyBall(l.top, l.horizon, l.bottom);
    for (const e of this.eyes.length ? this.eyes : [{ sky: this.sky, camera: this.camera }]) { e.sky.getComponent(MeshRenderer)!.mesh = ball; e.camera.clearColor = ccColor(l.horizon); }
    old?.destroy();
    const fog = director.getScene()!.globals.fog;
    if (fog.enabled) { fog.fogColor = ccColor(l.fog); fog.fogStart = l.near; fog.fogEnd = l.far; }
    for (const key of Object.keys(this.paints)) if (!/^(shine|glow)/.test(key)) this.paints[key].setProperty('mainColor', ccColor(times(l.tint, this.factors[key])));
  }

  /** The material of painted ground, made once for its four pictures; returns the name it is found by. */
  private groundPaint(g: NonNullable<ModelLook['ground']>, twoSided = false): string {
    // Ground that shows its back is another material, so the picture's name says which one it is.
    const tile = typeof g.tile === 'number' || !g.tile ? [0, 1, 2, 3].map(() => (g.tile as number) ?? 5) : g.tile, picture = `ground:${g.images.join(',')}:${tile.join(',')}${twoSided ? ':2' : ''}`;
    if (this.paints['solid|' + picture]) return picture;
    if (!this.rt.effects.ground) throw new Error("stage3d: painted ground needs effects: ['ground'] in the game's assets");
    const m = (this.paints['solid|' + picture] = new Material());
    m.initialize({ effectAsset: this.rt.effects.ground, states: twoSided ? { rasterizerState: { cullMode: gfx.CullMode.NONE } } : undefined });
    (['grass', 'earth', 'rock', 'sand'] as const).forEach((slot, i) => {
      const t = this.laid(g.images[i]);
      // Ground is seen at a flat angle: without this it turns into one soft tone a few steps away.
      t.setAnisotropy(4);
      m.setProperty(slot, t);
    });
    m.setProperty('scale', new Vec4(1 / tile[0], 1 / tile[1], 1 / tile[2], 1 / tile[3]));
    m.setProperty('mainColor', ccColor(this.now.tint));
    return picture;
  }

  /** The material of a carved face; models with the same pictures and numbers share it. Its name stands in for the picture. */
  private reliefPaint(image: string, texture: Texture2D, r: NonNullable<ModelLook['relief']>, tile: number, twoSided: boolean): string {
    const depth = r.depth ?? 0.05, reach = r.reach ?? 12, steps = Math.max(0, Math.min(32, Math.round(r.steps ?? 16))), shade = Math.max(0, Math.min(1, r.shade ?? 0));
    const b = r.bump, bumpKey = b ? `:b${b.strength ?? 1},${b.bands ?? 0},${b.soften ?? 0}${b.lamps ? ',l' : ''}` : '';
    const picture = `relief:${image}:${r.height}:${tile}:${depth}:${reach}:${steps}:${shade}${bumpKey}${twoSided ? ':2' : ''}`;
    if (this.paints['solid|' + picture]) return picture;
    if (!this.rt.effects.relief) throw new Error("stage3d: relief needs effects: ['relief'] in the game's assets");
    const height = this.laid(r.height);
    // With torches only where they reach, every carved paint has a twin that no torch is ever told to; light reckoned
    // only under lamps has nothing to do there and is left out of it.
    for (const twin of this.torchNear ? [false, true] : [false]) {
    const bumped = !!b && !(twin && b.lamps);
    const m = (this.paints['solid|' + picture + (twin ? '|dark' : '')] = new Material());
    m.initialize({ effectAsset: this.rt.effects.relief, defines: bumped ? { USE_BUMP: true } : undefined, states: twoSided ? { rasterizerState: { cullMode: gfx.CullMode.NONE } } : undefined });
    m.setProperty('mainTexture', texture);
    m.setProperty('heightMap', height);
    if (b && bumped) {
      // The stage's z runs the other way than the engine's; the light comes from where `dir` points away from.
      const d = this.light.dir;
      m.setProperty('bump', new Vec4(b.strength ?? 1, Math.max(0, Math.round(b.bands ?? 0)), Math.max(0, Math.min(1, b.soften ?? 0)), this.light.ambient));
      m.setProperty('bumpSun', new Vec4(-d[0], -d[1], d[2], this.light.sun));
      m.setProperty('bumpDot', new Vec4(1 / height.width, 1 / height.height, b.lamps ? 1 : 0, 0));
    }
    // The depth is told in repeats of the picture, which is how far the walk moves across it.
    m.setProperty('relief', new Vec4(depth / tile, reach, steps, shade));
    m.setProperty('mainColor', ccColor(this.now.tint));
    }
    this.torchesChanged = true;
    return picture;
  }

  torch(def: TorchDef): Torch {
    if (!this.torching) throw new Error('stage3d: torch() needs a stage made with torches: true');
    const i = this.torches.indexOf(null);
    if (i < 0) throw new Error('stage3d: there are four torches already; remove one first');
    const t = (this.torches[i] = { at: { ...def.at }, radius: def.radius, color: rgba(def.color ?? '#ffffff'), power: def.power ?? 1 });
    this.torchesChanged = true;
    return {
      move: (at) => { if (at.x !== t.at.x || at.y !== t.at.y || at.z !== t.at.z) { t.at = { ...at }; this.torchesChanged = true; } },
      set: (next) => { if (next.radius !== undefined) t.radius = next.radius; if (next.color !== undefined) t.color = rgba(next.color); if (next.power !== undefined) t.power = next.power; this.torchesChanged = true; },
      remove: () => { if (this.torches[i] === t) { this.torches[i] = null; this.torchesChanged = true; } },
    };
  }

  /** Tells every material that takes torches where they are now: only in frames in which one moved or a material is new. */
  private tellTorches(): void {
    this.torchesChanged = false;
    const at: Vec4[] = [], color: Vec4[] = [];
    for (const t of this.torches) {
      // The stage's z runs the other way than the engine's. Colours are told as the eye sees them and reckoned linear.
      at.push(t ? new Vec4(t.at.x, t.at.y, -t.at.z, Math.max(0, t.radius)) : new Vec4(0, 0, 0, 0));
      color.push(t ? new Vec4(t.color[0] ** 2.2 * t.power, t.color[1] ** 2.2 * t.power, t.color[2] ** 2.2 * t.power, 0) : new Vec4(0, 0, 0, 0));
    }
    for (const key of Object.keys(this.paints)) {
      if (/^(shine|glow)/.test(key) || /^solid\|ground:/.test(key) || key.endsWith('|dark')) continue;
      const m = this.paints[key];
      for (let i = 0; i < 4; i++) { m.setProperty('torchAt' + i, at[i]); m.setProperty('torchColor' + i, color[i]); }
    }
  }

  /** One material per way of painting and picture; every model that shares both shares it. */
  private material(asked: Paint | 'veil' | 'veilnear', picture?: string, texture?: Texture2D, twoSided?: boolean, factor?: Rgba, facing?: boolean, dark?: boolean): Material {
    // Faint with only the outermost layer showing needs two passes, which only our own effect has; a game without it gets plain see-through.
    const veil = (asked === 'veil' || asked === 'veilnear') && !!this.rt.effects.lit;
    const paint: Paint = asked === 'veil' || asked === 'veilnear' ? 'clear' : asked;
    // A carved face out of every torch's reach: its twin that is never told of torches.
    if (dark && picture?.startsWith('relief:')) return this.paints['solid|' + picture + '|dark'] ?? this.paints['solid|' + picture];
    if (veil) {
      const key = asked + '|' + (picture ?? '') + (factor ? '|' + factor.join(',') : '') + (twoSided ? '|2' : '') + (this.torching && facing ? '|n' : '');
      let m = this.paints[key];
      if (!m) {
        if (factor) this.factors[key] = factor;
        m = this.paints[key] = new Material();
        // The first pass always leaves the back faces out; two-sided is for the colour only.
        const states = twoSided ? [{}, { rasterizerState: { cullMode: gfx.CullMode.NONE } }] : undefined;
        m.initialize({ effectAsset: this.rt.effects.lit, technique: VEIL, defines: { USE_VERTEX_COLOR: true, USE_TEXTURE: !!texture, USE_FACING: this.torching && !!facing, USE_NEAR: asked === 'veilnear' }, states });
        if (texture) m.setProperty('mainTexture', texture);
        m.setProperty('mainColor', ccColor(times(this.now.tint, factor)));
        this.torchesChanged = true;
      }
      return m;
    }
    // What gives light itself is not lit by torches.
    const lit = this.torching && !dark && paint !== 'shine' && paint !== 'glow';
    const key = paint + '|' + (picture ?? '') + (factor ? '|' + factor.join(',') : '') + (twoSided ? '|2' : '') + (lit && facing ? '|n' : '') + (dark ? '|dark' : '');
    let m = this.paints[key];
    if (!m) {
      if (factor) this.factors[key] = factor;
      m = this.paints[key] = new Material();
      const states = twoSided ? { rasterizerState: { cullMode: gfx.CullMode.NONE } } : undefined;
      const defines = { USE_VERTEX_COLOR: true, USE_TEXTURE: !!texture, USE_ALPHA_TEST: paint === 'cut' };
      if (lit) { m.initialize({ effectAsset: this.rt.effects.lit, technique: TECHNIQUE[paint], defines: { ...defines, USE_FACING: !!facing }, states }); this.torchesChanged = true; }
      else m.initialize({ effectName: 'builtin-unlit', technique: TECHNIQUE[paint], defines, states });
      if (texture) m.setProperty('mainTexture', texture);
      if (paint === 'cut') m.setProperty('alphaThreshold', 0.5);
      if (paint !== 'shine' && paint !== 'glow') m.setProperty('mainColor', ccColor(times(this.now.tint, factor)));
      else if (factor) m.setProperty('mainColor', ccColor(factor));
    }
    return m;
  }

  /** What the copies of one file share: made when the file is first placed. */
  private kit(name: string): Kit {
    const known = this.kits[name];
    if (known) return known;
    const file = this.rt.models[name];
    const list = (values: Float32Array | Uint32Array): number[] => Array.prototype.slice.call(values);
    const meshes = file.meshes.map((mesh) => mesh.prims.map((p) => {
      const count = p.positions.length / 3;
      const skinned = p.joints && p.weights;
      return utils.MeshUtils.createMesh({
        positions: list(p.positions),
        // Every material here paints with corner colours; a mesh without them is white.
        colors: p.colors ? list(p.colors) : new Array<number>(count * 4).fill(1),
        uvs: p.uvs ? list(p.uvs) : undefined,
        indices: list(p.indices),
        primitiveMode: gfx.PrimitiveMode.TRIANGLE_LIST,
        customAttributes: skinned ? [
          { attr: new gfx.Attribute(gfx.AttributeName.ATTR_JOINTS, gfx.Format.RGBA32F), values: list(p.joints!) },
          { attr: new gfx.Attribute(gfx.AttributeName.ATTR_WEIGHTS, gfx.Format.RGBA32F), values: list(p.weights!) },
        ] : undefined,
        // A figure moved by bones can reach far outside the box of its resting pose, so it keeps no box
        // and is always drawn.
      }, undefined, skinned ? undefined : BOUNDS);
    }));
    // A bone is found by its path of names below the node the file's objects hang on.
    const path = (i: number): string => { const n = file.nodes[i]; return n.parent < 0 ? n.name : path(n.parent) + '/' + n.name; };
    const skeletons = file.skins.map((skin) => {
      const s = new Skeleton();
      s.joints = skin.joints.map(path);
      s.bindposes = skin.joints.map((_, j) => Mat4.fromArray(new Mat4(), skin.inverse, j * 16));
      return s;
    });
    return (this.kits[name] = { file, meshes, skeletons, slots: slotsOf(file), rest: restPose(file), pictures: this.rt.modelPictures[name] ?? [] });
  }

  /** ThingDef.on: the figure that is to wear the clothes `name`, if it can. */
  private wearer(name: string, kit: Kit, on: Thing): FigureImpl {
    if (!(on instanceof FigureImpl) || !on.node.isValid || !on.clips.length) throw new Error(`stage3d: "${name}" can only be put on a figure that comes from a file with clips and is on the stage`);
    if (kit.file.nodes.some((g) => g.mesh >= 0 && g.skin < 0)) throw new Error(`stage3d: "${name}" cannot be worn: a part of it hangs on no bones`);
    for (const s of kit.skeletons) for (const path of s.joints) if (!on.stand.getChildByPath(path)) throw new Error(`stage3d: "${name}" cannot be worn by "${on.node.name}", which has no bone "${path}"`);
    return on;
  }

  /** Thing.learn: the clips of the file `model` for every figure of this kit. */
  teach(kit: Kit, name: string, model: string): void {
    const file = kit.file, more = this.rt.models[model];
    if (!more) throw new Error(`stage3d: "${name}" cannot learn from "${model}": no such model is loaded`);
    const count = Math.max(file.nodes.length, more.nodes.length);
    for (let i = 0; i < count; i++) {
      const a = file.nodes[i], b = more.nodes[i];
      if (!a || !b || a.name !== b.name || a.parent !== b.parent) throw new Error(`stage3d: "${name}" cannot learn from "${model}": its object ${i} is "${b?.name ?? 'missing'}", not "${a?.name ?? 'missing'}"`);
    }
    // The file itself stays as it was loaded: the game may place it again after a drop.
    const clips = { ...file.clips, ...more.clips }, moved = [...new Set([...file.moved, ...more.moved])].sort((a, b) => a - b);
    const slots = kit.slots, grown = moved.length > file.moved.length;
    kit.file = { ...file, clips, moved };
    if (!grown) return;
    kit.slots = slotsOf(kit.file); kit.rest = restPose(kit.file);
    for (const f of this.figures) if (f.uses(kit)) f.wider(slots);
  }

  private addFigure(name: string, def: ThingDef): Thing {
    const kit = this.kit(name), file = kit.file;
    const node = new Node(name), on = def.on ? this.wearer(name, kit, def.on) : null;
    const parent = on ? on.stand : def.held ? this.inHand() : def.parent ? (def.parent as ThingImpl).node : this.root;
    // The file has z towards the viewer and the stage away from it: its objects hang on a node turned half round,
    // so a figure that looks along -Y in Blender looks along the stage's z.
    const turned = new Node('file');
    turned.setRotationFromEuler(0, 180, 0);
    node.addChild(turned);
    const made: Node[] = [];
    const grow = (i: number, under: Node): void => {
      const g = file.nodes[i], n = new Node(g.name);
      n.setPosition(g.t[0], g.t[1], g.t[2]);
      n.setRotation(g.r[0], g.r[1], g.r[2], g.r[3]);
      n.setScale(g.s[0], g.s[1], g.s[2]);
      under.addChild(n);
      made[i] = n;
      for (const c of g.children) grow(c, n);
    };
    // Clothes need no bones of their own: their parts hang on the thing itself, moved by the bones of the figure. A part with bones has to stand
    // below them when it is told of them, or Cocos takes it for one with a baked motion; switched off, it is not made ready before it has everything.
    if (on) { node.active = false; parent.addChild(node); } else for (const r of file.roots) grow(r, turned);
    const parts: Record<string, Node[]> = {};
    file.nodes.forEach((g, i) => {
      const under = on ? node : made[i];
      if (g.mesh < 0 || !under) return;
      file.meshes[g.mesh].prims.forEach((p, k) => {
        const holder = new Node(g.name + '#' + k);
        under.addChild(holder);
        const m = file.materials[p.material];
        const picture = m && m.image >= 0 ? kit.pictures[m.image] ?? undefined : undefined;
        const material = this.material(m?.paint ?? 'solid', picture ? `file:${name}:${m!.image}` : undefined, picture, m?.twoSided, m?.color ?? [1, 1, 1, 1]);
        if (g.skin >= 0 && p.joints && p.weights) {
          const r = holder.addComponent(SkinnedMeshRenderer);
          r.mesh = kit.meshes[g.mesh][k];
          r.skeleton = kit.skeletons[g.skin];
          r.skinningRoot = on ? on.stand : turned;
          r.setSharedMaterial(material, 0);
        } else {
          const r = holder.addComponent(MeshRenderer);
          r.mesh = kit.meshes[g.mesh][k];
          r.setSharedMaterial(material, 0);
        }
        (parts[g.name] ??= []).push(holder);
      });
    });
    // What hangs on something held is held too.
    node.walk((n) => { n.layer = parent.layer; });
    if (on) node.active = true; else parent.addChild(node);
    const figure = new FigureImpl(this, node, def, kit, made, parts, turned, on ? { m: name, g: 1, p: on.id, o: 1 } : { m: name, g: 1, p: def.held || !def.parent ? 0 : (def.parent as ThingImpl).id, h: def.held ? 1 : undefined, f: def.face });
    this.figures.push(figure);
    return figure;
  }

  /** Things that wait to be seen before they can change their model. */
  readonly waiting = new Set<ThingImpl>();

  /** A wrong name is told at once, also when the change itself has to wait. */
  modelNamed(name: string): void {
    if (!this.models[name]) throw new Error(`stage3d: there is no model "${name}"`);
  }

  dress(renderer: MeshRenderer, name: string): void {
    const m = this.models[name];
    if (!m) throw new Error(`stage3d: there is no model "${name}"`);
    if (renderer.mesh === m.mesh) return;
    renderer.mesh = m.mesh;
    renderer.setSharedMaterial(this.material(m.paint, m.picture, m.texture, m.twoSided, undefined, m.facing), 0);
    this.dark.delete(renderer);
  }

  /** With torches 'near': every built model is painted the torches' way only while one of them reaches it. */
  private relight(): void {
    const at = new Vec3();
    for (const t of this.things.values()) {
      const r = t.shown, mesh = r?.mesh, m = t.named ? this.models[t.named] : undefined;
      if (!r || !mesh || !m || m.mesh !== mesh || !t.node.isValid || !t.node.activeInHierarchy) continue;
      let round = this.rounds.get(mesh);
      if (!round) {
        const lo = mesh.struct.minPosition ?? Vec3.ZERO, hi = mesh.struct.maxPosition ?? Vec3.ZERO;
        this.rounds.set(mesh, round = { at: new Vec3((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2), far: Vec3.distance(lo, hi) / 2 });
      }
      Vec3.transformMat4(at, round.at, t.node.worldMatrix);
      const s = t.node.worldScale, far = round.far * Math.max(Math.abs(s.x), Math.abs(s.y), Math.abs(s.z));
      let reached = false;
      // The stage's z runs the other way than the engine's.
      for (const torch of this.torches) if (torch && torch.radius > 0 && Math.hypot(at.x - torch.at.x, at.y - torch.at.y, at.z + torch.at.z) < far + torch.radius) { reached = true; break; }
      if (reached !== this.dark.has(r)) continue;
      r.setSharedMaterial(this.material(m.paint, m.picture, m.texture, m.twoSided, undefined, m.facing, !reached), 0);
      if (reached) this.dark.delete(r); else this.dark.add(r);
    }
  }

  add(model: string | null, def: ThingDef = {}): Thing {
    // A name built with model() or card() comes first; then the files of assets.models.
    if (model !== null && !this.models[model] && this.rt.models[model]) return this.addFigure(model, def);
    if (def.on) throw new Error(`stage3d: "${model}" cannot be worn: only models from assets.models can`);
    const node = new Node(model ?? 'joint');
    const parent = def.held ? this.inHand() : def.parent ? (def.parent as ThingImpl).node : this.root;
    // What hangs on something held is held too.
    node.layer = parent.layer;
    let renderer: MeshRenderer | null = null;
    if (model !== null) { renderer = node.addComponent(MeshRenderer); this.dress(renderer, model); }
    parent.addChild(node);
    const thing = new ThingImpl(this, node, renderer, def, { m: model, p: def.held || !def.parent ? 0 : (def.parent as ThingImpl).id, h: def.held ? 1 : undefined, f: def.face });
    if (def.face) { this.facing.push(thing); this.turn(thing); }
    return thing;
  }

  /** The joint in front of the eye, and the camera that draws what hangs on it over everything else. */
  private inHand(): Node {
    if (this.hand) return this.hand;
    const hand = (this.hand = new Node('hand'));
    hand.layer = HELD;
    this.eye.addChild(hand);
    const holder = new Node('hand-camera');
    holder.layer = HELD;
    this.eye.addChild(holder);
    const cam = (this.handCamera = holder.addComponent(CcCamera));
    cam.priority = this.flat.priority - 1;
    cam.visibility = HELD;
    cam.clearFlags = CcCamera.ClearFlag.DEPTH_ONLY;
    cam.projection = CcCamera.ProjectionType.PERSPECTIVE;
    cam.fovAxis = CcCamera.FOVAxis.VERTICAL;
    cam.fov = this.camera.fov;
    cam.near = 0.02;
    cam.far = 20;
    cam.rect = this.camera.rect;
    cam.targetTexture = this.camera.targetTexture;
    return hand;
  }

  private turn(t: ThingImpl): void {
    if (!t.node.isValid) return;
    if (t.face === 'viewer') { t.node.setWorldRotation(this.eye.worldRotation); return; }
    const at = t.node.worldPosition, second = this.how !== 'none' ? this.eyes[1] : null;
    // With two viewers the thing looks to the middle between them: it cannot face both.
    const eye = second ? Vec3.lerp(new Vec3(), this.eye.worldPosition, second.node.worldPosition, 0.5) : this.eye.worldPosition;
    // Round the upright axis only, so that a character keeps standing when seen from above.
    t.node.setWorldRotationFromEuler(0, Math.atan2(eye.x - at.x, eye.z - at.z) / RAD, 0);
  }

  private aim(e: Eye): void {
    const { at, to } = e;
    e.node.setPosition(at.x, at.y, -at.z);
    const dir = new Vec3(at.x - to.x, at.y - to.y, -(at.z - to.z)).normalize();
    const q = new Quat();
    Quat.fromViewUp(q, dir);
    if (e.roll) Quat.multiply(q, q, Quat.fromAxisAngle(new Quat(), Vec3.UNIT_Z, e.roll * RAD));
    e.node.setRotation(q);
    e.sky.setPosition(e.node.position);
  }

  /**
   * How much taller than the design screen the picture is. A game that fills the screen (`screen.fill`) is shown more
   * of the world on a screen of another shape: on a longer one simply more to the sides, on a taller one the camera
   * opens by this much, so that what the design screen showed is still all there.
   */
  private grow = 1;
  private lens(e: Eye): void {
    if (e.fov === undefined) return;
    e.camera.fov = this.grow === 1 ? e.fov : (2 * Math.atan(Math.tan((e.fov * RAD) / 2) * this.grow)) / RAD;
  }

  /** The 3D picture fills exactly what the player sees of the game: the design screen, or more of it in a game that fills the screen. */
  private frame(force = false): void {
    // The window may be wider or taller than the design screen (a phone held upright with a game that lies on
    // its side): the design screen is fitted into it whole, and the 3D picture takes exactly that part.
    // The visible size is no help here: with the whole design shown it always equals the design size.
    const all = view.getFrameSize(), design = this.rt.def.screen, { width, height } = this.rt.full;
    const k = Math.min(all.width / design.width, all.height / design.height) || 1;
    const grow = Math.max(1, height / design.height);
    if (Math.abs(grow - this.grow) > 1e-4) {
      for (const e of this.eyes) e.fov ??= (2 * Math.atan(Math.tan((e.camera.fov * RAD) / 2) / this.grow)) / RAD;
      this.grow = grow;
      for (const e of this.eyes) this.lens(e);
    }
    const w = Math.min(1, (width * k) / all.width), h = Math.min(1, (height * k) / all.height), x = (1 - w) / 2, y = (1 - h) / 2;
    const old = this.wasFrame;
    const less = this.dots < 1 && this.how === 'none' && !!game.canvas;
    const sw = less ? Math.max(2, Math.round(game.canvas!.width * w * this.dots)) : 0, sh = less ? Math.max(2, Math.round(game.canvas!.height * h * this.dots)) : 0;
    if (!force && Math.abs(old.w - w) < 1e-4 && Math.abs(old.h - h) < 1e-4 && (this.small?.w ?? 0) === sw && (this.small?.h ?? 0) === sh) { if (this.handCamera) this.handCamera.fov = this.camera.fov; return; }
    this.wasFrame = { w, h };
    this.paintSmall(sw, sh);
    if (this.small) {
      for (const c of [this.camera, this.handCamera]) if (c) { c.targetTexture = this.small.tex; c.rect = new Rect(0, 0, 1, 1); }
      if (this.handCamera) this.handCamera.fov = this.camera.fov;
      return;
    }
    const second = this.eyes[1];
    if (this.how === 'columns') { this.camera.rect = new Rect(x, y, w / 2, h); second.camera.rect = new Rect(x + w / 2, y, w / 2, h); }
    // The picture's y runs upward, so the first viewer's upper half starts in the middle.
    else if (this.how === 'rows') { this.camera.rect = new Rect(x, y + h / 2, w, h / 2); second.camera.rect = new Rect(x, y, w, h / 2); }
    else this.camera.rect = new Rect(x, y, w, h);
    if (this.handCamera) { this.handCamera.rect = this.camera.rect; this.handCamera.fov = this.camera.fov; }
  }
  private wasFrame = { w: -1, h: -1 };
  /** The share of the screen's dots the picture is painted with (opts.dots), and what it is painted into while that is less than all. */
  private dots = 1;
  private small: { tex: RenderTexture; frame: SpriteFrame; node: Node; plain: Material; w: number; h: number } | null = null;
  /** Paints the picture into a smaller one of its own that a sprite behind the 2D world stretches over its place, or straight to the screen again. */
  private paintSmall(w: number, h: number): void {
    if (this.small && (this.small.w !== w || this.small.h !== h || !w)) {
      for (const c of [this.camera, this.handCamera]) if (c) c.targetTexture = null;
      this.small.node.destroy(); this.small.frame.destroy(); this.small.plain.destroy(); this.small.tex.destroy();
      this.small = null;
      this.flat.clearFlags = CcCamera.ClearFlag.DEPTH_ONLY;
    }
    if (!w || this.small) return;
    const tex = new RenderTexture();
    tex.reset({ width: w, height: h });
    const node = new Node('stage-picture'), { width, height } = this.rt.full;
    node.layer = this.rt.world.layer;
    this.rt.root.insertChild(node, 0);
    node.addComponent(UITransform).setContentSize(width, height);
    const sprite = node.addComponent(Sprite), frame = new SpriteFrame();
    frame.texture = tex;
    // With a material of its own the sprite shows such a picture upside down, so it is turned here.
    frame.flipUVY = true;
    sprite.sizeMode = Sprite.SizeMode.CUSTOM;
    sprite.spriteFrame = frame;
    // The picture is laid down as it is: what was see-through in it must not let the screen behind show.
    const plain = new Material();
    plain.copy(builtinResMgr.get<Material>('ui-sprite-material'));
    plain.overridePipelineStates({ blendState: { targets: [{ blend: false }] } });
    sprite.customMaterial = plain;
    this.small = { tex, frame, node, plain, w, h };
    // Nothing paints the whole screen first any more, so the 2D camera clears it as it did before there was a stage.
    this.flat.clearFlags = this.flatClear;
  }

  toScreen(x: number, y: number, z: number, n = 0): Vec2 | null {
    const e = (this.how !== 'none' && this.eyes[n]) || this.eyes[0], { width, height } = this.rt.full;
    const p = new Vec3(x, y, -z).subtract(e.node.position);
    const q = Quat.invert(new Quat(), e.node.rotation);
    Vec3.transformQuat(p, p, q);
    if (p.z > -e.camera.near) return null;
    // Each half has its own middle, and a half of half the height shows the same angle in half the pixels.
    const side = e === this.eyes[0] ? -1 : 1;
    const cx = this.how === 'columns' ? (side * width) / 4 : 0, cy = this.how === 'rows' ? (-side * height) / 4 : 0;
    const k = (this.how === 'rows' ? height / 2 : height) / 2 / Math.tan((e.camera.fov * RAD) / 2) / -p.z;
    return { x: cx + p.x * k, y: cy + p.y * k };
  }

  update(dt: number): void {
    this.frame();
    if (this.torchNear) this.relight();
    if (this.torching && this.torchesChanged) this.tellTorches();
    this.emptyTrash();
    // Things that went away with their parent drop out of the numbered list now and then, also while nobody watches.
    if (this.things.size > this.sweepAt) {
      for (const [id, t] of this.things) if (!t.node.isValid) this.things.delete(id);
      this.sweepAt = this.things.size * 2 + 256;
    }
    // Things that went away with their parent drop out here.
    if (this.facing.some((t) => !t.node.isValid)) this.facing = this.facing.filter((t) => t.node.isValid);
    for (const t of this.facing) this.turn(t);
    for (const t of this.waiting) if (!t.node.isValid || t.wear()) this.waiting.delete(t);
    if (this.figures.some((t) => !t.node.isValid)) this.figures = this.figures.filter((t) => t.node.isValid);
    // A copy of the list: a clip's `then` may place or remove figures.
    for (const t of [...this.figures]) if (t.node.isValid) t.step(dt);
    const f = this.fade;
    if (f) {
      const before = Math.floor((f.t / f.seconds) * 30);
      f.t = Math.min(f.seconds, f.t + dt);
      // Thirty steps are smooth enough, and the sky is not rebuilt in every frame.
      if (Math.floor((f.t / f.seconds) * 30) > before) this.wear(blend(f.from, f.to, f.t / f.seconds));
      if (f.t >= f.seconds) this.fade = null;
    }
    for (const e of this.eyes) {
      if (e.shakeLeft <= 0) continue;
      e.shakeLeft -= dt;
      this.aim(e);
      if (e.shakeLeft <= 0) continue;
      const k = e.shakeBy, p = e.node.position;
      e.node.setPosition(p.x + (Math.random() * 2 - 1) * k, p.y + (Math.random() * 2 - 1) * k, p.z);
    }
  }

  // ---- For watchers (live.ts) ----

  /** Whether this stage is still the one that is shown. */
  alive(): boolean { return !this.gone; }

  /** A new thing gets its number. */
  enrol(t: ThingImpl): void { t.id = ++this.thingCount; this.things.set(t.id, t); }

  private eyesNow(): number[][] {
    return this.eyes.map((e) => [r3(e.at.x), r3(e.at.y), r3(e.at.z), r3(e.to.x), r3(e.to.y), r3(e.to.z), r3(e.roll), r3(e.fov ?? e.camera.fov)]);
  }

  /**
   * What changed on this stage since the last reading. With `fresh` everything counts as new. With `all` everything is
   * given as it stands and nothing is remembered: that reading is for somebody who just came.
   */
  tell(all: boolean, fresh: boolean): Told {
    if (fresh) this.told = newSeen();
    const told = all ? newSeen() : this.told;
    const out: Told = { s: this.serial };
    if (!told.opts) { out.o = this.opts; told.opts = true; }
    for (const [name, d] of this.defs) {
      if (told.defs.get(name) === d.n) continue;
      // The text of a definition is made once, however many watchers come.
      (out.d ??= []).push([name, (d.json ??= JSON.stringify(d.call))]);
      told.defs.set(name, d.n);
    }
    if (told.defs.size > this.defs.size) for (const name of [...told.defs.keys()]) if (!this.defs.has(name)) { (out.dx ??= []).push(name); told.defs.delete(name); }
    const a = SCRATCH;
    for (const [id, t] of this.things) {
      if (!t.node.isValid) { this.things.delete(id); continue; }
      let was = told.things.get(id);
      if (!was) {
        told.things.set(id, (was = { a: [], m: t.born.m ?? null, beat: -1, parts: -1 }));
        (out.b ??= []).push([id, t.born]);
      }
      t.state(a);
      let same = was.a.length === a.length;
      for (let i = 0; same && i < a.length; i++) same = was.a[i] === a[i];
      if (!same) { was.a = a.slice(); (out.t ??= []).push([id, ...a]); }
      if (t instanceof FigureImpl) {
        if (t.beat !== was.beat) { was.beat = t.beat; (out.f ??= []).push([id, ...t.clipNow()]); }
        if (t.partsBeat !== was.parts) { was.parts = t.partsBeat; for (const part of Object.keys(t.partsOn)) (out.p ??= []).push([id, part, t.partsOn[part] ? 1 : 0]); }
      } else if (t.named !== null && t.named !== was.m) { was.m = t.named; (out.m ??= []).push([id, t.named]); }
    }
    if (!all && told.things.size > this.things.size) for (const id of [...told.things.keys()]) if (!this.things.has(id)) { (out.x ??= []).push(id); told.things.delete(id); }
    const eyes = this.eyesNow(), eyesText = eyes.join(';');
    if (eyesText !== told.eyes) { told.eyes = eyesText; out.e = eyes; }
    if (this.how !== told.how) { told.how = this.how; out.h = this.how; }
    if (this.looksRev !== told.looks) { told.looks = this.looksRev; out.l = this.now; }
    if (this.torching) {
      const text = JSON.stringify(this.torches);
      if (text !== told.torches) { told.torches = text; out.tc = this.torches; }
    }
    return out;
  }

  /** A watcher's stage: where the viewers stand, as the player's stage told it. */
  watchEyes(list: number[][]): void {
    list.forEach((v, i) => {
      const e = this.eyes[i];
      if (!e) return;
      e.at = { x: v[0], y: v[1], z: v[2] }; e.to = { x: v[3], y: v[4], z: v[5] }; e.roll = v[6]; e.fov = v[7]; this.lens(e);
      this.aim(e);
    });
  }
  watchEyesNow(): number[][] { return this.eyesNow(); }
  watchLooks(l: unknown): void { this.fade = null; this.wear(l as Looks); }
  watchTorches(list: unknown): void { if (this.torching) { this.torches = list as StageImpl['torches']; this.torchesChanged = true; } }

  dispose(): void {
    if (this.gone) return;
    this.gone = true;
    this.paintSmall(0, 0);
    if (this.flat.isValid) this.flat.clearFlags = this.flatClear;
    const scene = director.getScene();
    if (scene) scene.globals.fog.enabled = false;
    const skyMesh = this.sky.getComponent(MeshRenderer)?.mesh;
    this.rt.releasing.delete(this.onRelease);
    this.emptyTrash(true);
    this.root.destroy();
    skyMesh?.destroy();
    for (const m of Object.values(this.models)) m.mesh.destroy();
    for (const k of Object.values(this.kits)) { for (const list of k.meshes) for (const m of list) m.destroy(); for (const s of k.skeletons) s.destroy(); }
    for (const m of Object.values(this.paints)) m.destroy();
    for (const t of Object.values(this.textures)) t.destroy();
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
function times(a: Rgba, b?: Rgba): Rgba { return b ? [a[0] * b[0], a[1] * b[1], a[2] * b[2], a[3] * b[3]] : a; }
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

// ---- Showing the stage to watchers (live.ts) ----
// The player's stage tells what was defined on it (models, cards), which things stand on it and how they stand.
// A watcher builds a stage of its own from that with the same code, so meshes and paints are never sent.
// Bones are not sent either: a figure is told its clip and the time in it, and plays it by itself.

let stages = 0;

/** How a thing came onto the stage: its model, the number of its parent, held, facing, a figure from a file, or a bone of a figure. */
interface Born { m?: string | null; p?: number; h?: 1; /** Clothes worn by `p`. */ o?: 1; f?: 'upright' | 'viewer'; g?: 1; j?: [number, string, string] }

/** One reading of a stage. */
interface Told {
  s: number;
  o?: Stage3DOptions;
  /** Definitions by name, each as the text of ['m', parts, look] or ['c', def]; and names that were dropped. */
  d?: [string, string][];
  dx?: string[];
  b?: [number, Born][];
  /** id, x, y, z, turn (four numbers), size (three), on. */
  t?: number[][];
  m?: [number, string][];
  /** id, clip, time, speed, running, repeating. */
  f?: [number, string, number, number, number, number][];
  p?: [number, string, number][];
  x?: number[];
  e?: number[][];
  h?: 'none' | 'rows' | 'columns';
  l?: unknown;
  tc?: unknown;
}

interface Seen {
  opts: boolean;
  defs: Map<string, number>;
  things: Map<number, { a: number[]; m: string | null; beat: number; parts: number }>;
  eyes: string; how: string; looks: number; torches: string;
}
function newSeen(): Seen { return { opts: false, defs: new Map(), things: new Map(), eyes: '', how: 'none', looks: -1, torches: '' }; }

const SCRATCH: number[] = [];
function r3(v: number): number { return Math.round(v * 1000) / 1000; }
function r4(v: number): number { return Math.round(v * 10000) / 10000; }

/** Every text inside a definition that names a file of the game. */
function namesIn(v: unknown, rt: Runtime, into: Set<string>): void {
  if (typeof v === 'string') { if (rt.knows(v)) into.add(v); return; }
  if (!v || typeof v !== 'object') return;
  if (Array.isArray(v)) { for (const item of v) if (typeof item !== 'number') namesIn(item, rt, into); return; }
  for (const key of Object.keys(v)) namesIn((v as Record<string, unknown>)[key], rt, into);
}

/** The stage a watcher sees: built and moved from the readings of the player's stage. */
class Mirror {
  private stage: StageImpl | null = null;
  private serial = 0;
  private things = new Map<number, ThingImpl>();
  /** Readings are shown one after the other, also when one has to wait for a file. */
  private line: Promise<void> = Promise.resolve();
  private glides = new Map<number, { t: ThingImpl; a: number[]; b: number[] }>();
  private eyes: { a: number[][]; b: number[][] } | null = null;
  private from = 0;
  private span = 100;

  take(rt: Runtime, told: Told | null, gap: number): void {
    this.line = this.line.then(() => this.show(rt, told, gap)).catch((e) => console.error('[mw] live: the 3D stage could not be shown', e));
  }

  private put(t: ThingImpl, v: number[]): void {
    t.node.setPosition(v[0], v[1], v[2]);
    t.node.setRotation(v[3], v[4], v[5], v[6]);
    t.node.setScale(v[7], v[8], v[9]);
  }

  private settle(): void {
    for (const g of this.glides.values()) if (g.t.node.isValid) this.put(g.t, g.b);
    this.glides.clear();
    if (this.eyes && this.stage) this.stage.watchEyes(this.eyes.b);
    this.eyes = null;
  }

  private async show(rt: Runtime, told: Told | null, gap: number): Promise<void> {
    // A reading that brings the stage's own settings is a whole one: what stood here is built anew.
    if (!told || told.o || told.s !== this.serial) {
      if (told && !told.o) return;
      this.stage?.dispose();
      this.stage = null; this.serial = 0; this.things.clear(); this.glides.clear(); this.eyes = null;
      if (!told) return;
      await rt.first;
      this.stage = new StageImpl(rt, told.o!);
      this.serial = told.s;
    }
    const stage = this.stage!, things = this.things, born = new Set<number>();
    const attempt = (what: string, job: () => void) => { try { job(); } catch (e) { console.warn('[mw] live: ' + what, e); } };
    this.settle();
    for (const id of told.x ?? []) { const t = things.get(id); things.delete(id); if (t && t.node.isValid) t.remove(); }
    for (const name of told.dx ?? []) attempt('drop', () => stage.drop(name));
    for (const [name, text] of told.d ?? []) {
      const call = JSON.parse(text) as unknown[], names = new Set<string>();
      namesIn(call, rt, names);
      if (names.size) await rt.fetchNames([...names]);
      attempt('model ' + name, () => {
        // The same name again is a new definition: the old one has to go first.
        stage.drop(name);
        if (call[0] === 'm') stage.model(name, call[1] as Part[], call[2] as ModelLook); else stage.card(name, call[1] as CardDef);
      });
    }
    for (const [id, how] of told.b ?? []) {
      if (how.j) {
        const j = how.j, figure = things.get(j[0]);
        attempt('joint', () => { if (figure) things.set(id, figure.joint(j[1], j[2] as 'bone' | 'figure') as ThingImpl); });
      } else {
        if (how.g && how.m) await rt.fetchNames([how.m]);
        attempt('thing ' + how.m, () => {
          const at = how.p ? things.get(how.p) : undefined;
          if (how.o) { if (at) things.set(id, stage.add(how.m!, { on: at }) as ThingImpl); return; }
          things.set(id, stage.add(how.m ?? null, { parent: at, held: !!how.h, face: how.f }) as ThingImpl);
        });
      }
      born.add(id);
    }
    for (const v of told.t ?? []) {
      const t = things.get(v[0]);
      if (!t || !t.node.isValid) continue;
      const to = v.slice(1, 11), on = v[11] === 1;
      if (t.visible !== on) t.visible = on;
      // What is new, or was not to be seen, stands there at once; the rest glides.
      if (born.has(v[0]) || !on) this.put(t, to);
      else { const p = t.node.position, q = t.node.rotation, s = t.node.scale; this.glides.set(v[0], { t, a: [p.x, p.y, p.z, q.x, q.y, q.z, q.w, s.x, s.y, s.z], b: to }); }
    }
    for (const [id, name] of told.m ?? []) { const t = things.get(id); if (t) attempt('model of a thing', () => t.model(name)); }
    for (const [id, clip, at, rate, , loop] of told.f ?? []) {
      const t = things.get(id);
      if (!t || !clip) continue;
      attempt('clip ' + clip, () => {
        const same = t.clip === clip && t.playing;
        if (!same || Math.abs(t.time - at) > 0.25) { t.play(clip, { loop: !!loop, speed: rate, restart: true, fade: same || born.has(id) ? 0 : 0.15 }); t.time = at; }
        else t.play(clip, { loop: !!loop, speed: rate });
      });
    }
    for (const [id, part, on] of told.p ?? []) { const t = things.get(id); if (t) attempt('part ' + part, () => t.show(part, on === 1)); }
    if (told.h) stage.split(told.h);
    if (told.l) stage.watchLooks(told.l);
    if (told.tc) stage.watchTorches(told.tc);
    if (told.e) {
      if (told.o) stage.watchEyes(told.e);
      else this.eyes = { a: stage.watchEyesNow(), b: told.e };
    }
    this.from = performance.now();
    this.span = Math.max(30, gap);
  }

  step(dt: number): void {
    const stage = this.stage;
    if (!stage) return;
    if (this.glides.size || this.eyes) {
      const k = Math.min(1, (performance.now() - this.from) / this.span);
      for (const g of this.glides.values()) {
        if (!g.t.node.isValid) continue;
        const a = g.a, b = g.b, n = g.t.node;
        n.setPosition(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k);
        Quat.slerp(TURN, TURN_A.set(a[3], a[4], a[5], a[6]), TURN_B.set(b[3], b[4], b[5], b[6]), k);
        n.setRotation(TURN);
        n.setScale(a[7] + (b[7] - a[7]) * k, a[8] + (b[8] - a[8]) * k, a[9] + (b[9] - a[9]) * k);
      }
      const e = this.eyes;
      if (e) stage.watchEyes(e.b.map((to, i) => { const at = e.a[i] ?? to; return to.map((v, n) => at[n] + (v - at[n]) * k); }));
      if (k >= 1) { this.glides.clear(); this.eyes = null; }
    }
    stage.update(dt);
  }
}
const TURN = new Quat(), TURN_A = new Quat(), TURN_B = new Quat();

let toldStage = 0;
liveParts.read = (all, fresh) => {
  const stage = current && current.alive() ? current : null;
  if (stage) { if (!all) toldStage = stage.serial; return stage.tell(all, fresh); }
  // No stage: said with every whole reading, and once when the stage went.
  if (all || fresh) { if (!all) toldStage = 0; return null; }
  if (toldStage === 0) return undefined;
  toldStage = 0;
  return null;
};
const mirror = new Mirror();
liveParts.take = (rt, told, gap) => mirror.take(rt, told as Told | null, gap);
liveParts.step = (dt) => mirror.step(dt);

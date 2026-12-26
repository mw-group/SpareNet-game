// Reader for models made in Blender and exported as .glb (binary glTF 2.0).
//
// The base engine's own importer is not used: a game's models are read here, at run time, from the bytes of the
// file. That keeps bones and their animation out of the base engine's build (no extra engine parts), and gives
// the 3D stage the raw corners of a model, which it needs to work light into furniture.
//
// This file knows nothing about the base engine. It turns a file into plain arrays and works out poses.
// What is read: the node tree, meshes (positions, normals, corner colours, picture coordinates, bone weights),
// materials (base colour, base picture, two-sided, alpha mode), skins, animation (move, turn, size of nodes),
// pictures packed into the file. What is not: cameras, lights, morph targets, sparse data, files that point at
// other files, compressed meshes.

export type Quad = [number, number, number, number];
export type Trio = [number, number, number];

export interface GlbNode {
  name: string;
  parent: number;
  children: number[];
  /** Rest pose: place, turn (a quaternion x, y, z, w) and size. */
  t: Trio; r: Quad; s: Trio;
  /** Index into meshes and skins, or -1. */
  mesh: number;
  skin: number;
}

/** One part of a mesh that is painted with one material. */
export interface GlbPrim {
  positions: Float32Array;
  normals: Float32Array | null;
  /** Four numbers per corner, already as the screen shows them (see toScreenColor). */
  colors: Float32Array | null;
  uvs: Float32Array | null;
  /** Four bone numbers and four weights per corner, for skinned meshes. */
  joints: Float32Array | null;
  weights: Float32Array | null;
  indices: Uint32Array;
  material: number;
}
export interface GlbMesh { name: string; prims: GlbPrim[] }

/** How a material is drawn. The same words as the 3D stage's Paint. */
export type GlbPaint = 'solid' | 'shine' | 'clear' | 'glow' | 'cut' | 'veil' | 'veilnear';
export interface GlbMaterial {
  name: string;
  /** Base colour as the screen shows it, with alpha. */
  color: Quad;
  /** Index into images, or -1. */
  image: number;
  twoSided: boolean;
  paint: GlbPaint;
}

export interface GlbSkin {
  /** Node numbers of the bones, in the order the meshes count them. */
  joints: number[];
  /** Sixteen numbers per bone: from the mesh's space into the bone's, in the rest pose. */
  inverse: Float32Array;
}

export interface GlbTrack { node: number; path: 't' | 'r' | 's'; times: Float32Array; values: Float32Array; step: boolean }
export interface GlbClip { name: string; length: number; tracks: GlbTrack[] }

export interface GlbModel {
  nodes: GlbNode[];
  /** The nodes that stand at the top of the file's scene. */
  roots: number[];
  meshes: GlbMesh[];
  materials: GlbMaterial[];
  skins: GlbSkin[];
  clips: Record<string, GlbClip>;
  /** Pictures packed into the file, still as files (PNG or JPEG). */
  images: { mime: string; bytes: Uint8Array }[];
  /** Every node some clip moves. Only these change while a clip plays. */
  moved: number[];
}

const MAGIC = 0x46546c67, JSON_CHUNK = 0x4e4f534a, BIN_CHUNK = 0x004e4942;
const SIZE: Record<string, number> = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };

/**
 * A colour stored in a glTF file is in linear light; the stage paints numbers as they are, like a picture file.
 * This is the standard step between the two, so a colour looks here as it does in Blender's viewport.
 */
function toScreenColor(v: number): number {
  const c = Math.min(1, Math.max(0, v));
  return c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
}

/**
 * The paint a material asks for with the end of its name: wax_shine, flame_glow, leaf_cut, glass_clear, and ghost_veil
 * or ghost_veilnear for see-through of which only the outermost layer shows (the stage needs the effect 'lit' for these).
 */
function paintOf(name: string, alphaMode: string | undefined): GlbPaint {
  const m = /_(shine|glow|cut|clear|veil|veilnear)$/.exec(name);
  if (m) return m[1] as GlbPaint;
  return alphaMode === 'BLEND' ? 'clear' : alphaMode === 'MASK' ? 'cut' : 'solid';
}

/** Read a .glb file. Throws an Error that says what is wrong with the file. */
export function parseGlb(bytes: ArrayBuffer, label = 'model'): GlbModel {
  const view = new DataView(bytes);
  const bad = (why: string): never => { throw new Error(`${label}: ${why}`); };
  if (bytes.byteLength < 20 || view.getUint32(0, true) !== MAGIC) bad('this is not a .glb file');
  if (view.getUint32(4, true) !== 2) bad('only glTF 2.0 is read');
  let json: any = null, bin: Uint8Array | null = null;
  for (let at = 12; at + 8 <= bytes.byteLength;) {
    const size = view.getUint32(at, true), kind = view.getUint32(at + 4, true);
    const body = new Uint8Array(bytes, at + 8, size);
    if (kind === JSON_CHUNK) json = JSON.parse(new TextDecoder().decode(body));
    else if (kind === BIN_CHUNK && !bin) bin = body;
    at += 8 + size;
  }
  if (!json) bad('the file has no description part');
  const data = bin ?? new Uint8Array(0);

  /** The numbers of one accessor, one row per element. Whole numbers marked "normalized" become 0 to 1. */
  const read = (index: number, whole = false): Float32Array | Uint32Array => {
    const a = json.accessors[index];
    if (a.sparse) bad('sparse data is not read');
    const bv = json.bufferViews[a.bufferView];
    if ((bv.buffer ?? 0) !== 0) bad('data outside the file is not read; export as one .glb');
    const n = SIZE[a.type] ?? bad(`unknown data type ${a.type}`);
    const out = whole ? new Uint32Array(a.count * n) : new Float32Array(a.count * n);
    const dv = new DataView(data.buffer, data.byteOffset + (bv.byteOffset ?? 0) + (a.byteOffset ?? 0));
    const t = a.componentType as number;
    const width = t === 5120 || t === 5121 ? 1 : t === 5122 || t === 5123 ? 2 : 4;
    const stride = bv.byteStride || width * n;
    const scale = a.normalized ? (t === 5121 ? 1 / 255 : t === 5123 ? 1 / 65535 : t === 5120 ? 1 / 127 : t === 5122 ? 1 / 32767 : 1) : 1;
    for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) {
      const p = i * stride + k * width;
      const v = t === 5126 ? dv.getFloat32(p, true) : t === 5125 ? dv.getUint32(p, true) : t === 5123 ? dv.getUint16(p, true)
        : t === 5121 ? dv.getUint8(p) : t === 5122 ? dv.getInt16(p, true) : dv.getInt8(p);
      out[i * n + k] = v * scale;
    }
    return out;
  };
  const floats = (index: number | undefined): Float32Array | null => (index === undefined ? null : (read(index) as Float32Array));

  const nodes: GlbNode[] = (json.nodes ?? []).map((n: any, i: number): GlbNode => {
    if (n.matrix) bad(`node "${n.name ?? i}" has a matrix; apply transforms in Blender before the export`);
    return { name: n.name ?? 'node' + i, parent: -1, children: n.children ?? [], t: n.translation ?? [0, 0, 0], r: n.rotation ?? [0, 0, 0, 1], s: n.scale ?? [1, 1, 1], mesh: n.mesh ?? -1, skin: n.skin ?? -1 };
  });
  nodes.forEach((n, i) => { for (const c of n.children) nodes[c].parent = i; });
  const scene = json.scenes?.[json.scene ?? 0];
  const roots: number[] = scene?.nodes ?? nodes.map((_, i) => i).filter((i) => nodes[i].parent < 0);

  const materials: GlbMaterial[] = (json.materials ?? []).map((m: any, i: number): GlbMaterial => {
    const pbr = m.pbrMetallicRoughness ?? {}, f = pbr.baseColorFactor ?? [1, 1, 1, 1];
    const tex = pbr.baseColorTexture ? json.textures?.[pbr.baseColorTexture.index] : null;
    const name = m.name ?? 'material' + i;
    return { name, color: [toScreenColor(f[0]), toScreenColor(f[1]), toScreenColor(f[2]), f[3]], image: tex?.source ?? -1, twoSided: !!m.doubleSided, paint: paintOf(name, m.alphaMode) };
  });

  const meshes: GlbMesh[] = (json.meshes ?? []).map((m: any, i: number): GlbMesh => ({
    name: m.name ?? 'mesh' + i,
    prims: (m.primitives ?? []).filter((p: any) => (p.mode ?? 4) === 4).map((p: any): GlbPrim => {
      if (p.extensions?.KHR_draco_mesh_compression) bad('compressed meshes are not read; switch compression off in the export');
      const positions = floats(p.attributes.POSITION) ?? bad(`mesh "${m.name}" has no positions`);
      const count = positions.length / 3;
      let colors: Float32Array | null = null;
      if (p.attributes.COLOR_0 !== undefined) {
        const raw = floats(p.attributes.COLOR_0)!, n = raw.length / count;
        colors = new Float32Array(count * 4);
        for (let v = 0; v < count; v++) {
          for (let k = 0; k < 3; k++) colors[v * 4 + k] = toScreenColor(raw[v * n + k]);
          colors[v * 4 + 3] = n > 3 ? raw[v * n + 3] : 1;
        }
      }
      let indices: Uint32Array;
      if (p.indices !== undefined) indices = read(p.indices, true) as Uint32Array;
      else { indices = new Uint32Array(count); for (let v = 0; v < count; v++) indices[v] = v; }
      return {
        positions, normals: floats(p.attributes.NORMAL), colors, uvs: floats(p.attributes.TEXCOORD_0),
        joints: floats(p.attributes.JOINTS_0), weights: floats(p.attributes.WEIGHTS_0), indices, material: p.material ?? -1,
      };
    }),
  }));

  const skins: GlbSkin[] = (json.skins ?? []).map((s: any): GlbSkin => {
    const joints: number[] = s.joints;
    let inverse = floats(s.inverseBindMatrices);
    if (!inverse) { inverse = new Float32Array(joints.length * 16); for (let j = 0; j < joints.length; j++) for (const d of [0, 5, 10, 15]) inverse[j * 16 + d] = 1; }
    return { joints, inverse };
  });

  const clips: Record<string, GlbClip> = {};
  const movedSet = new Set<number>();
  for (const a of json.animations ?? []) {
    const tracks: GlbTrack[] = [];
    let length = 0;
    for (const c of a.channels ?? []) {
      const path = c.target.path === 'translation' ? 't' : c.target.path === 'rotation' ? 'r' : c.target.path === 'scale' ? 's' : null;
      if (!path || c.target.node === undefined) continue;
      const s = a.samplers[c.sampler];
      const times = floats(s.input)!;
      let values = floats(s.output)!;
      const n = path === 'r' ? 4 : 3;
      if (s.interpolation === 'CUBICSPLINE') {
        // Each key carries a tangent before and after its value; only the values are kept, joined by straight lines.
        const plain = new Float32Array(times.length * n);
        for (let k = 0; k < times.length; k++) for (let i = 0; i < n; i++) plain[k * n + i] = values[k * n * 3 + n + i];
        values = plain;
      }
      if (times.length) length = Math.max(length, times[times.length - 1]);
      tracks.push({ node: c.target.node, path, times, values, step: s.interpolation === 'STEP' });
      movedSet.add(c.target.node);
    }
    const name: string = a.name ?? 'clip' + Object.keys(clips).length;
    clips[name] = { name, length, tracks };
  }

  const images = (json.images ?? []).map((im: any, i: number) => {
    if (im.bufferView === undefined) bad(`picture ${im.name ?? i} is not packed into the file; export as one .glb`);
    const bv = json.bufferViews[im.bufferView];
    return { mime: im.mimeType ?? 'image/png', bytes: data.subarray(bv.byteOffset ?? 0, (bv.byteOffset ?? 0) + bv.byteLength) };
  });

  return { nodes, roots, meshes, materials, skins, clips, images, moved: [...movedSet].sort((a, b) => a - b) };
}

/** A pose: ten numbers per node of GlbModel.moved (place 3, turn 4, size 3). */
export type Pose = Float32Array;

/** The rest pose of the moved nodes. */
export function restPose(model: GlbModel): Pose {
  const out = new Float32Array(model.moved.length * 10);
  model.moved.forEach((n, i) => { const node = model.nodes[n]; out.set(node.t, i * 10); out.set(node.r, i * 10 + 3); out.set(node.s, i * 10 + 7); });
  return out;
}

/** Where each node of `moved` sits in a pose, by node number. Made once per model. */
export function slotsOf(model: GlbModel): Int32Array {
  const slots = new Int32Array(model.nodes.length).fill(-1);
  model.moved.forEach((n, i) => { slots[n] = i; });
  return slots;
}

/** Write the pose of `clip` at `time` into `out`. Nodes the clip does not move keep what `out` holds (fill it with the rest pose first). */
export function sample(clip: GlbClip, time: number, slots: Int32Array, out: Pose): void {
  for (const tr of clip.tracks) {
    const slot = slots[tr.node];
    if (slot < 0) continue;
    const n = tr.path === 'r' ? 4 : 3, at = slot * 10 + (tr.path === 't' ? 0 : tr.path === 'r' ? 3 : 7);
    const times = tr.times, last = times.length - 1;
    if (last < 0) continue;
    // The key at or before the time, by halving. Clips are short, and tracks that never change have two keys.
    let lo = 0, hi = last;
    if (time >= times[last]) lo = last;
    else if (time > times[0]) { while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (times[mid] <= time) lo = mid; else hi = mid; } }
    const a = lo * n, v = tr.values;
    if (tr.step || lo >= last || time <= times[lo]) { for (let i = 0; i < n; i++) out[at + i] = v[a + i]; continue; }
    const k = (time - times[lo]) / (times[lo + 1] - times[lo]), b = a + n;
    if (n === 3) { for (let i = 0; i < 3; i++) out[at + i] = v[a + i] + (v[b + i] - v[a + i]) * k; continue; }
    mixTurn(v[a], v[a + 1], v[a + 2], v[a + 3], v[b], v[b + 1], v[b + 2], v[b + 3], k, out, at);
  }
}

/** Mix two turns the short way round and keep the result a unit quaternion. Close keys make this as good as the exact arc. */
function mixTurn(ax: number, ay: number, az: number, aw: number, bx: number, by: number, bz: number, bw: number, k: number, out: Float32Array, at: number): void {
  const sign = ax * bx + ay * by + az * bz + aw * bw < 0 ? -1 : 1;
  const x = ax + (bx * sign - ax) * k, y = ay + (by * sign - ay) * k, z = az + (bz * sign - az) * k, w = aw + (bw * sign - aw) * k;
  const l = Math.hypot(x, y, z, w) || 1;
  out[at] = x / l; out[at + 1] = y / l; out[at + 2] = z / l; out[at + 3] = w / l;
}

/** Mix pose `a` into pose `b` (0 gives a, 1 gives b), writing into `out`. */
export function mixPose(a: Pose, b: Pose, k: number, out: Pose): void {
  for (let at = 0; at < out.length; at += 10) {
    for (const i of [0, 1, 2, 7, 8, 9]) out[at + i] = a[at + i] + (b[at + i] - a[at + i]) * k;
    mixTurn(a[at + 3], a[at + 4], a[at + 5], a[at + 6], b[at + 3], b[at + 4], b[at + 5], b[at + 6], k, out, at + 3);
  }
}

/** Sixteen numbers per node: where each node stands in the model's own space in the rest pose (columns first, as glTF writes them). */
export function restMatrices(model: GlbModel): Float32Array {
  const out = new Float32Array(model.nodes.length * 16), done = new Uint8Array(model.nodes.length);
  const local = new Float32Array(16);
  const solve = (i: number): void => {
    if (done[i]) return;
    const n = model.nodes[i], [x, y, z, w] = n.r, [sx, sy, sz] = n.s;
    // The parent first: it uses the same scratch numbers.
    if (n.parent >= 0) solve(n.parent);
    local[0] = (1 - 2 * (y * y + z * z)) * sx; local[1] = 2 * (x * y + z * w) * sx; local[2] = 2 * (x * z - y * w) * sx; local[3] = 0;
    local[4] = 2 * (x * y - z * w) * sy; local[5] = (1 - 2 * (x * x + z * z)) * sy; local[6] = 2 * (y * z + x * w) * sy; local[7] = 0;
    local[8] = 2 * (x * z + y * w) * sz; local[9] = 2 * (y * z - x * w) * sz; local[10] = (1 - 2 * (x * x + y * y)) * sz; local[11] = 0;
    local[12] = n.t[0]; local[13] = n.t[1]; local[14] = n.t[2]; local[15] = 1;
    if (n.parent < 0) out.set(local, i * 16);
    else {
      const p = n.parent * 16, o = i * 16;
      for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
        out[o + c * 4 + r] = out[p + r] * local[c * 4] + out[p + 4 + r] * local[c * 4 + 1] + out[p + 8 + r] * local[c * 4 + 2] + out[p + 12 + r] * local[c * 4 + 3];
      }
    }
    done[i] = 1;
  };
  for (let i = 0; i < model.nodes.length; i++) solve(i);
  return out;
}

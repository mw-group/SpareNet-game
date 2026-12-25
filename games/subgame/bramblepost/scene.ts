// Bramblepost, what is seen: the ground in blocks, the scenery in cells that are built while one walks, the courier, brambles,
// people and things, blades of light, light of the day. It reads the world and changes nothing in it.

import type { Ctx } from "../../../engine/api/core";
import { stage3d, type ModelLook, type Part, type Stage3D, type Thing } from "../../../engine/api/stage3d";
import { SORTS, type Foe } from "./foes";
import { BLOWS, turnTo } from "./hero";
import { blooms, EDGE, hash, kindAt, lush, mix, roadAt, soft as ease } from "./land";
import { IMAGES, MODELS, PAINTED } from "./look";
import { NESTS, region, SPOTS, type FoeKind, type Piece, type Spot } from "./things";
import { Roses } from "./roses";
import { VIEWS, type View } from "./views";
import { briarOf, type World } from "./world";

const DEG = 180 / Math.PI;
const CELL = 50, CELLS = (2 * EDGE) / CELL, TURF = 16;
/** Nearer than this the full scenery is shown, beyond it only what is large. */
const NEAR = 42;
const FAR_TOO = /^(rock-c|old|house|station|mill|tower|light|hall|wall-long|wall-end|hut|bridge|pier|menhir|briar|m2-slab-a|m2-pump|m2-mouth|m2-wall-(long|end)|m2-crane|m2-gatepost|m2-heap)/;
/** What stands far away in the place of a model: a file of its own, or the model itself if it is large. */
const farOf = (m: string, more?: RegExp): string => { const q = /^m\d-/.test(m) ? m.replace(/^(m\d-)/, "$1far-") : "far-" + m; return q !== m && MODELS[q] ? q : FAR_TOO.test(m) || more?.test(m) ? m : ""; };
/** The figure of every kind of foe, how many of a kind are drawn at the same time, metres per second at which its walk looks right. */
const FIGURES: Record<FoeKind, [model: string, most: number, stride: number]> = { thornling: ["thornling", 6, 1.3], stump: ["stump", 2, 1.6], crab: ["m2-crab", 3, 1.9], lantern: ["m2-lantern", 3, 1.3], pincer: ["m3-crab", 3, 1.9], gull: ["m3-gull", 4, 1.3], boar: ["m4-boar", 3, 1.9], owl: ["m4-owl", 3, 1.3] };
/** The marks on the ground before a blow; a kind of blow without one of its own gets that of the leap. */
const WARNS = ["leap", "sweep", "stomp", "dive", "charge"];
export const soft = (now: number, to: number, rate: number, dt: number): number => now + (to - now) * (1 - Math.exp(-rate * dt));

type Rgb = [number, number, number];
const rgb = (t: string): Rgb => [parseInt(t.slice(1, 3), 16), parseInt(t.slice(3, 5), 16), parseInt(t.slice(5, 7), 16)];
const hex = (c: Rgb): string => "#" + c.map((v) => Math.round(v).toString(16).padStart(2, "0")).join("");
/** Light over a day: hour, top of the sky, horizon, what everything is multiplied by. */
const SKIES: [at: number, top: Rgb, low: Rgb, tint: Rgb][] = ([
  [0, "#1c2a55", "#3d4f7e", "#7685b8"], [0.19, "#26376a", "#5a628e", "#808cba"], [0.245, "#5f7fc0", "#f3b48c", "#d9b6b4"], [0.31, "#2f86de", "#cfe5ea", "#fff3dc"], [0.5, "#2f86e0", "#cbe6ee", "#fffaf0"],
  [0.68, "#3f8ad8", "#f0e3c2", "#ffeccc"], [0.76, "#6a74b4", "#f5a672", "#efb79c"], [0.82, "#3a4480", "#8d6f98", "#9a8cba"], [0.88, "#1c2a55", "#3d4f7e", "#7685b8"], [1, "#1c2a55", "#3d4f7e", "#7685b8"],
] as [number, string, string, string][]).map(([t, a, b, c]) => [t, rgb(a), rgb(b), rgb(c)]);
export function light(clock: number, wet = 0, cast: Rgb | null = null, fog = 0): { sky: { top: string; horizon: string; bottom: string }; fog: { color: string; near: number; far: number }; tint: string } {
  let i = 0; while (i < SKIES.length - 2 && SKIES[i + 1][0] <= clock) i++;
  const a = SKIES[i], b = SKIES[i + 1], k = (clock - a[0]) / (b[0] - a[0]), mix = (n: 1 | 2 | 3): string => hex(a[n].map((v, q) => v + (b[n][q] - v) * k) as Rgb), low = mix(2);
  if (cast || fog > 0.01) {
    // Other lands lie under a sky of another colour; fog takes sky and distance away.
    const by = cast ?? [1, 1, 1], cool = (c: string): string => hex(rgb(c).map((v, q) => Math.min(255, v * by[q])) as Rgb), day = rgb(low).reduce((n, v) => n + v, 0) / 700, mist: Rgb = [176 * day, 178 * day, 200 * day].map((v) => Math.min(236, v)) as Rgb, k2 = Math.max(fog, 0.72 * wet), veil = (c: string, by: number): string => { const v = rgb(cool(c)); return hex(v.map((q, n) => q + (mist[n] - q) * by * k2) as Rgb); }, l = veil(low, 0.94);
    return { sky: { top: veil(mix(1), 0.92), horizon: l, bottom: l }, fog: { color: l, near: 110 - 65 * wet - (103 - 60 * wet) * fog, far: 860 - 500 * wet - (816 - 490 * wet) * Math.sqrt(fog) }, tint: veil(mix(3), 0.3) };
  }
  if (!wet) return { sky: { top: mix(1), horizon: low, bottom: low }, fog: { color: low, near: 110, far: 860 }, tint: mix(3) };
  // Rain draws a grey veil over sky and land.
  const veil = (c: string, by: number): string => { const v = rgb(c), g = (v[0] + v[1] + v[2]) / 3; return hex(v.map((q) => q + (g * 0.94 - q) * by * wet) as Rgb); }, l = veil(low, 0.75);
  return { sky: { top: veil(mix(1), 0.7), horizon: l, bottom: l }, fog: { color: l, near: 110 - 65 * wet, far: 860 - 500 * wet }, tint: veil(mix(3), 0.45) };
}
/** Quiet showers come and go; 0 is dry, 1 is rain. */
export function rain(seconds: number): number { const t = seconds / 210, i = Math.floor(t), v = i > 0 && hash(i, 3, 21) > 0.72 ? 1 : 0; return v * Math.min(1, (t - i) * 9, (1 - t + i) * 9); }
export const dark = (clock: number): boolean => clock < 0.235 || clock > 0.79;

/** A crescent in x and y with its middle ahead (+y), `half` degrees to each side. */
function crescent(r: number, wide: number, half: number): [number, number][] {
  const out: [number, number][] = [], back: [number, number][] = [], n = 14;
  for (let i = 0; i <= n; i++) { const a = ((i / n) * 2 - 1) * half / DEG, w = wide * Math.sin(Math.PI * Math.min(1, (i / n) * 0.9 + 0.08)); out.push([Math.sin(a) * r, Math.cos(a) * r]); back.unshift([Math.sin(a) * (r - w), Math.cos(a) * (r - w)]); }
  return [...out, ...back];
}

interface Figure { it: Thing; squash: number; foe: Foe | null; clip: string; shadow: Thing; danger: Thing; bark: boolean }
interface Burst { it: Thing; kind: string; t: number; long: number; size: number }

/** Clips that run once are a quarter longer in the files of courier and foes than they were drawn (24 pictures a second there, 30 here). */
const ONCE = 1.25;
/** Switching a thing on or off costs time, so it is done only where something changes. */
export const show = (it: Thing | null | undefined, on: boolean): void => { if (it && it.visible !== on) it.visible = on; };

export class Scene {
  readonly stage: Stage3D; readonly world: World;
  hero: Thing; private horn: Thing; private kite: Thing; private shade: Thing; private heroClip = ""; private leanX = 0; private leanZ = 0; private lastYaw = 0;
  private slash: Thing; private slashIn: Thing; private slashT = 9; private slashLong = 0.2;
  private ground: { by: Thing[]; x: number; z: number; now: number }[] = [];
  private clouds: { it: Thing; a: number; y: number; far: number }[] = []; private flock: { body: Thing; l: Thing; r: Thing }[] = []; private briars: { it: Thing; id: string; x: number; z: number; y: number; sink: number; far: boolean }[] = [];
  private cells: { x: number; z: number; pieces: Piece[]; near: Thing | null; far: Thing | null; hasNear: boolean; hasFar: boolean; shown: boolean }[] = [];
  /** Four cells drawn as one, where all four are far away. */
  private blocks: { x: number; z: number; cells: Scene["cells"]; it: Thing | null; has: boolean }[] = [];
  private turf = new Map<number, { its: (Thing | null)[]; x: number; z: number }>();
  private packs: Record<string, Figure[]> = {};
  private sparks: Thing[] = [];
  /** What only this land shows; how thick the fog is round the courier. */
  readonly view: View; private roses: Roses | null = null; fog = 0;
  private bursts: Burst[] = []; private rings: Burst[] = [];
  private spots = new Map<string, { s: Spot; it: Thing | null; extra?: Thing; swing: number; model: string; on: boolean }>();
  private strays: { body: Thing; l: Thing; r: Thing }[] = [];
  private lit: { it: Thing; x: number; z: number }[] = []; private drops: Thing[] = []; wet = 0;
  private water: Thing; private winds: Thing[] = []; private moodT = 0;
  /** Seconds since this land was built. */
  now = 0;
  /** Who is talking right now. */
  talker = ""; got = 0;

  constructor(ctx: Ctx, world: World) {
    this.world = world;
    const land = world.deeds.land, tag = land === 1 ? "" : land, L = light(world.clock, 0, region().cast), g = (this.stage = stage3d(ctx, { ...L, light: { dir: [0.62, -0.46, 0.6], sun: 0.56, ambient: 0.7 } }));
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      const x = -150 + i * 100, z = -150 + j * 100, put = (l: string): Thing => { const n = `land${tag}-${i}${j}${l}`; g.model("ground-" + n, [{ kind: "glb", name: n, bright: true }], { ground: { images: [land === 4 ? "g-snow" : "g-grass", "g-earth", "g-rock", "g-sand"], tile: [land === 4 ? 6.25 : 5, 5, 25, 5] } }); return g.add("ground-" + n, { x, z }); };
      this.ground.push({ by: [put("a"), put("m"), put("b")], x, z, now: 2 });
    }
    g.model("sea", [{ kind: "box", size: [1800, 0.04, 1800], color: region().sea ?? "#5fb0c0a8", bright: true }], { paint: "clear", image: "waves", tile: 16, cut: 75 });
    this.water = g.add("sea", { y: -0.02 });
    // Which cell every piece belongs to.
    for (let j = 0; j < CELLS; j++) for (let i = 0; i < CELLS; i++) this.cells.push({ x: -EDGE + (i + 0.5) * CELL, z: -EDGE + (j + 0.5) * CELL, pieces: [], near: null, far: null, hasNear: false, hasFar: false, shown: false });
    const at = (v: number): number => Math.max(0, Math.min(CELLS - 1, Math.floor((v + EDGE) / CELL)));
    for (const p of [...world.trees, ...world.houses]) this.cells[at(p.z) * CELLS + at(p.x)].pieces.push(p);
    for (let j = 0; j < CELLS; j += 2) for (let i = 0; i < CELLS; i += 2) this.blocks.push({ x: -EDGE + (i + 1) * CELL, z: -EDGE + (j + 1) * CELL, cells: [0, 1, CELLS, CELLS + 1].map((k) => this.cells[j * CELLS + i + k]), it: null, has: false });
    // Flat marks: shadows, warnings, the light of a blow.
    g.card("shade", { image: "shadow", height: 1, width: 1, origin: "middle", paint: "clear" });
    const flat = (name: string, points: [number, number][], color: string): void => g.model(name, [{ kind: "plate", points, depth: 0.012, color, bright: true }], "clear");
    const pie = (r: number, half: number): [number, number][] => { const q: [number, number][] = half < 180 ? [[0, 0]] : []; for (let i = 0; i <= 20; i++) { const a = ((i / 20) * 2 - 1) * half / DEG; if (half < 180 || i < 20) q.push([Math.sin(a) * r, Math.cos(a) * r]); } return q; };
    const RED = "#ff3048"; flat("warn-sweep", pie(3.2, 72), RED + "88"); flat("warn-stomp", pie(3.7, 180), RED + "80"); const strip = (r: number, far: number): [number, number][] => [[-r, 0.6], [r, 0.6], [r, far - 1.2], [r * 1.8, far - 1.2], [0, far], [-r * 1.8, far - 1.2], [-r, far - 1.2]]; flat("warn-dive", strip(0.45, 8), RED + "88"); flat("warn-charge", strip(0.75, 12), RED + "88"); flat("warn-leap", [[-0.32, 0.5], [0.32, 0.5], [0.32, 3.4], [0.7, 3.4], [0, 4.6], [-0.7, 3.4], [-0.32, 3.4]], RED + "88");
    ["d0", "88", "40"].forEach((a, i) => { flat("slash" + i, crescent(2.35, 0.75, 84), "#fffbe8" + a); flat("great" + i, crescent(2.7, 1.0, 62), "#ffe9a0" + a); flat("round" + i, crescent(3.1, 0.9, 175), "#ffe9a0" + a); });
    this.slash = g.add(null, { visible: false }); this.slashIn = g.add("slash0", { parent: this.slash });
    // Clouds of leaves and sparks: every step of the flight is a model of its own.
    const cloud = (name: string, colors: string[], n: number, r: number, size: number): void => { for (let k = 0; k < 6; k++) { const parts: Part[] = []; for (let i = 0; i < n; i++) { const a = i * 2.4, up = -0.35 + 1.3 * hash(i, 3, 9), t = (k + 1) / 6, out = r * (1 - (1 - t) * (1 - t)) * (0.55 + 0.45 * hash(i, 5, 9)), s = size * (1 - t * 0.72) * (0.7 + 0.6 * hash(i, 8, 9)); parts.push({ kind: "plate", points: [[-s, 0], [0, -s * 0.6], [s, 0], [0, s * 0.6]], depth: 0.02, color: colors[i % colors.length], bright: true, at: [Math.sin(a) * out, up * out - 0.9 * t * t * r, Math.cos(a) * out], turn: [i * 50 + k * 34, i * 80 + k * 20, 0] }); } g.model(name + k, parts); } };
    cloud("leaves", ["#84496a", "#4b2b40", "#e8508a", "#d78aa8"], 18, 1.7, 0.23); cloud("chips", ["#b98a5a", "#d6ab72", "#6b4a45"], 10, 1.3, 0.2); cloud("spark", ["#fffbe8", "#ffe36a"], 10, 1.15, 0.15); cloud("paper", ["#fff3d6", "#ffffff", "#f2c14a"], 12, 1.4, 0.18); cloud("dust", ["#f3ecd0", "#dfe3b4", "#ffffff"], 8, 0.9, 0.16); cloud("petal", ["#ffd0e0", "#fff3d6", "#a4cc5c", "#e8508a"], 26, 6, 0.24);
    ["c0", "80", "38"].forEach((a, i) => { g.model("gust" + i, [{ kind: "ring", radius: 1, thick: 0.045, sides: 26, turn: [90, 0, 0], color: "#fffbe8" + a, bright: true }], "clear"); g.model("wave" + i, [{ kind: "ring", radius: 1, thick: 0.05, sides: 26, color: "#fffbe8" + a, bright: true }], "clear"); });
    for (let i = 0; i < 10; i++) this.bursts.push({ it: g.add("leaves0", { visible: false }), kind: "", t: 9, long: 1, size: 1 });
    for (let i = 0; i < 8; i++) this.rings.push({ it: g.add("gust0", { visible: false }), kind: "", t: 9, long: 1, size: 1 });

    // The courier.
    this.shade = g.add("shade", { rx: 90, scale: 1.25 });
    this.hero = g.add("hero"); this.horn = g.add(this.wrap("horn"), { parent: this.hero, x: 0.1, y: 1.22, z: 0.36, visible: false }); this.kite = g.add(this.wrap("kite"), { parent: this.hero, y: 2.06, z: 0.22, visible: false });
    for (const kind of [...new Set(NESTS.flatMap((q) => q.foes.map((e) => e[0])))]) { const [model, n] = FIGURES[kind], big = !!SORTS[kind].heavy; this.packs[kind] = []; for (let i = 0; i < n; i++) this.packs[kind].push({ it: g.add(model, { visible: false }), squash: 0, foe: null, clip: "", shadow: g.add("shade", { rx: 90, visible: false, scale: big ? 2.6 : 1.3 }), danger: g.add("warn-leap", { visible: false }), bark: true }); }

    this.view = VIEWS[land]?.(this, world) ?? {};
    // Things with a story.
    // A leaf on a peg: something to read.
    g.model("note", [{ kind: "cylinder", radius: 0.045, height: 1, color: "#7a4f33", at: [0, 0.5, 0] }, { kind: "box", size: [0.5, 0.36, 0.03], color: "#fff1cf", bright: true, at: [0, 0.98, 0.06], turn: [-14, 0, 0] }, { kind: "box", size: [0.34, 0.03, 0.035], color: "#8a6a58", bright: true, at: [0, 1.04, 0.05], turn: [-14, 0, 0] }, { kind: "box", size: [0.34, 0.03, 0.035], color: "#8a6a58", bright: true, at: [0, 0.96, 0.07], turn: [-14, 0, 0] }]);
    for (const s of SPOTS) {
      const y = world.yOf(s), ry = s.ry ?? 0, o: { s: Spot; it: Thing | null; extra?: Thing; swing: number; model: string; on: boolean } = { s, it: null, swing: 0, model: "", on: false };
      if (s.kind === "stray") continue;
      if (s.kind === "letterbox") o.it = g.add(s.model ?? this.wrap("letterbox"), { x: s.x, y, z: s.z, ry });
      if (s.kind === "chest") { o.model = world.did(s.id) ? "chest-open" : "chest"; o.it = g.add(this.wrap(o.model), { x: s.x, y, z: s.z, ry }); }
      if (s.kind === "person") { o.it = g.add(s.model ? this.one(s.model) : (land === 1 ? s.id : `m${land}-${s.id === "pepper" ? "goat" : s.id}`), { x: s.x, y, z: s.z, ry }); o.extra = g.add("shade", { x: s.x, y: y + 0.04, z: s.z, rx: 90, scale: 1.2 }); }
      if (s.kind === "read" && s.model) o.it = g.add(this.one(s.model), { x: s.x, y, z: s.z, ry });
      if (s.kind === "dummy") o.it = g.add(this.wrap("dummy"), { x: s.x, y, z: s.z, ry });
      if (s.kind === "heart" && !world.did(s.id)) { const [bx, by, bz, bry, size] = briarOf(s, world.ground), it = g.add(this.wrap("briar"), { x: bx, y: by, z: bz, ry: bry }); it.scale(size); this.briars.push({ it, id: s.id, x: bx, z: bz, y: by, sink: 0, far: false }); }
      if (s.kind === "bell") { o.it = g.add(this.wrap("bell"), { x: s.x, y, z: s.z, ry }); o.extra = g.add(this.wrap("bell-cup"), { x: s.x, y: y + 1.84, z: s.z, ry }); }
      if (s.kind === "heart") { o.model = world.did(s.id) ? "bloom" : "heart"; o.it = g.add(this.wrap(o.model), { x: s.x, y, z: s.z }); }
      if (s.kind === "door" || s.kind === "gate") { o.it = g.add(this.wrap(s.kind === "door" ? "door-hall" : "gate"), { x: s.x, y, z: s.z, ry }); if (world.did(s.id)) o.it.visible = false; }
      if (s.kind === "horn") { o.it = g.add(this.wrap("horn"), { x: s.x, y: y + 1.1, z: s.z, visible: !world.deeds.horn }); o.it.scale(2.2); }
      o.it ??= this.view.spot?.(s, y) ?? null; this.spots.set(s.id, o);
    }
    for (const s of world.strays) { const body = g.add(this.wrap("bird"), { x: s.x, y: s.y, z: s.z, scale: 1.5 }), l = g.add(this.wrap("wing"), { parent: body, x: 0.03, y: 0.04 }), r = g.add(this.wrap("wing"), { parent: body, x: -0.03, y: 0.04 }); r.ry = 180; this.strays.push({ body, l, r }); }
    if (this.view.spark) for (let i = 0; i < 6; i++) this.sparks.push(g.add(this.one(this.view.spark), { visible: false }));
    // Clouds sail slowly round the horizon, and letters that nobody ever caught turn high above the valley.
    ["cloud-a", "cloud-b", "cloud-c"].forEach((image, i) => g.card(image, { image, height: [120, 74, 60][i], origin: "middle", paint: "clear" }));
    ([[0.62, 0, 96, 1], [1.02, 1, 74, 1.1], [1.5, 2, 118, 1], [1.95, 0, 88, 0.8], [2.6, 1, 92, 1.2], [3.3, 0, 104, 1.05], [4.0, 2, 82, 1.2], [4.6, 1, 84, 1], [5.3, 0, 100, 0.9], [0.18, 1, 108, 0.9], [5.9, 2, 130, 1]] as const).forEach(([a, k, y, size]) => { const it = g.add(["cloud-a", "cloud-b", "cloud-c"][k], { face: "upright", scale: size }); this.clouds.push({ it, a, y, far: 455 }); });
    for (let i = 0; i < 3; i++) { const body = g.add(this.wrap("bird"), { scale: 3.4 }), l = g.add(this.wrap("wing"), { parent: body, x: 0.03, y: 0.04 }), r = g.add(this.wrap("wing"), { parent: body, x: -0.03, y: 0.04 }); r.ry = 180; this.flock.push({ body, l, r }); }
    // Lamps behind the windows at night.
    // The houses stand mirrored as against their files.
    // The painted houses have warm panes of their own: they need only a breath of light on top.
    const core = land === 1 ? "#ffb85060" : land === 4 ? "#ff7a1070" : land === 5 ? "#ff5a0880" : "#ff8c20b0";
    const pane = (left: number, y: number, z: number, w: number, h: number, to = 0): Part[] => { const x = -left, turn = -to, a = turn / DEG, c = (q: number, up: number, color: string): Part => ({ kind: "plate", points: [[-w * q, -h * q], [w * q, -h * q], [w * q, h * q], [-w * q, h * q]], depth: 0.01, color, bright: true, at: [x + Math.sin(a) * up, y, z + Math.cos(a) * up], turn: [0, turn, 0] }); return [c(0.46, land === 4 ? 0.17 : 0.1, core)]; };
    const LIT = this.view.lit?.(pane) ?? {};
    // All panes of one cell are one model.
    for (const cell of this.cells) {
      const parts = cell.pieces.flatMap((p) => (LIT[p.model] ?? []).map((q) => {
        const { points, radius, at, turn = [0, 0, 0] } = q as { points?: number[][]; radius?: number; at: number[]; turn?: number[] }, a = p.ry / DEG, [x, y, z] = at.map((v) => v * p.size);
        return { ...q, ...(points ? { points: points.map((v) => v.map((n) => n * p.size)) } : {}), ...(radius ? { radius: radius * p.size } : {}), at: [p.x - cell.x + x * Math.cos(a) + z * Math.sin(a), p.y + y, p.z - cell.z - x * Math.sin(a) + z * Math.cos(a)], turn: [0, turn[1] + p.ry, 0] } as Part;
      }));
      if (parts.length) { const n = `lit-${cell.x},${cell.z}`; g.model(n, parts, "glow"); this.lit.push({ it: g.add(n, { x: cell.x, z: cell.z, visible: false }), x: cell.x, z: cell.z }); }
    }
    if (world.did("home5")) this.roses = new Roses(this, world, true);
    // Rain: thin threads in a box round the eye.
    g.model("rain", Array.from({ length: 90 }, (_, i): Part => ({ kind: "box", size: [0.012, 0.42, 0.012], color: "#dfeaf266", bright: true, at: [(hash(i, 1, 31) - 0.5) * 16, hash(i, 2, 31) * 9, (hash(i, 3, 31) - 0.5) * 16] })), "clear");
    for (let i = 0; i < 2; i++) this.drops.push(g.add("rain", { visible: false }));
    for (const v of world.place.vents) for (let i = 0; i < 3; i++) this.winds.push(g.add("wave1", { x: v.x, y: v.y, z: v.z }));
  }
  /** The brambles open into roses. */
  bloom(): void { this.roses ??= new Roses(this, this.world, false); }
  /** What a model is placed under: those of the sheet as built ones. */
  one(name: string): string { return PAINTED.has(name) ? this.wrap(name) : name; }
  /** Placed files cannot change into one another, built models can; and only these take their texture from the sheet. */
  wrap(name: string): string { this.stage.model("+" + name, [{ kind: "glb", name, bright: true }], PAINTED.has(name) ? this.sheet : {}); return "+" + name; }

  // ───────── the land ─────────
  /** What lies on the blocks: the land's one sheet of textures, if it has one. */
  get sheet(): ModelLook { const image = "sheet" + this.world.deeds.land; return IMAGES[image] ? { image, fit: "file" } : {}; }
  private look(pieces: Piece[], x: number, z: number, near: boolean): Part[] {
    const parts: Part[] = [];
    for (const p of pieces) {
      const m = near ? p.model : farOf(p.model, this.view.far);
      if (m) parts.push({ kind: "glb", name: m, at: [p.x - x, p.y, p.z - z], turn: [0, p.ry, 0], scale: p.size, bright: PAINTED.has(m) });
    }
    return parts;
  }
  private build(c: Scene["cells"][number], near: boolean): void {
    const g = this.stage, parts = this.look(c.pieces, c.x, c.z, near), name = `cell-${c.x},${c.z}${near ? "a" : "b"}`;
    const it = parts.length ? (g.model(name, parts, this.sheet), g.add(name, { x: c.x, z: c.z, visible: false })) : null;
    if (near) { c.near = it; c.hasNear = true; } else { c.far = it; c.hasFar = true; }
  }
  /** Builds what is missing round a place, the nearest first; returns whether there was something to do. */
  work(x: number, z: number, reach: number): boolean {
    let best: Scene["cells"][number] | null = null, d = 1e9, near = false;
    for (const c of this.cells) {
      const q = Math.hypot(c.x - x, c.z - z);
      if (!c.hasNear && q < reach && q < d) { best = c; d = q; near = true; }
      if (!c.hasFar && q + 40 < d) { best = c; d = q + 40; near = false; }
    }
    if (best) { this.build(best, near); return true; }
    const b = this.blocks.find((q) => !q.has);
    if (b) { const parts = this.look(b.cells.flatMap((c) => c.pieces), b.x, b.z, false), name = `block-${b.x},${b.z}`; b.has = true; if (parts.length) { this.stage.model(name, parts, this.sheet); b.it = this.stage.add(name, { x: b.x, z: b.z, visible: false }); } return true; }
    return this.sow(x, z);
  }
  /** Grass and flowers stand only round the courier. */
  private sow(x: number, z: number): boolean {
    const ci = Math.floor((x + EDGE) / TURF), cj = Math.floor((z + EDGE) / TURF), g = this.stage, land = this.world.ground;
    for (let ring = 0; ring <= 2; ring++) for (let j = cj - ring; j <= cj + ring; j++) for (let i = ci - ring; i <= ci + ring; i++) {
      const key = j * 100 + i; if (i < 0 || j < 0 || i >= (2 * EDGE) / TURF || j >= (2 * EDGE) / TURF || this.turf.has(key)) continue;
      const x0 = -EDGE + (i + 0.5) * TURF, z0 = -EDGE + (j + 0.5) * TURF, parts: Part[][] = [[], []];
      // Groups with quiet between them: long grass in broad patches, flowers of one kind together, hardly a blade elsewhere.
      for (let k = 0; k < 104; k++) {
        const px = x0 + (hash(i, j, 300 + k) - 0.5) * TURF, pz = z0 + (hash(i, j, 400 + k) - 0.5) * TURF, r = hash(i, j, 500 + k), long = lush(px, pz), bloom = blooms(px, pz);
        // What the ground is made of takes longest to find out, so it is asked last.
        if (r < 0.86 && bloom <= r * 1.15 && long * 0.62 <= r) continue;
        const own = this.view.plant?.(kindAt(land, px, pz), r, long, bloom, hash(i, j, 600 + k), px, pz); if (!own) continue; const [m, size, color] = own, y = land.at(px, pz);
        // Nothing grows through a pier or a wall. Beside a road all is low, and among the grass there are small tufts everywhere.
        if (this.world.place.floor(px, pz, y + 3).y > y + 0.15) continue;
        const low = mix(0.5, 1, ease(1, 8, roadAt(px, pz))) * (/tuft|mead|grass/.test(m) ? 0.42 + 0.43 * hash(i, j, 700 + k) : 0.9);
        parts[k % 5 < 3 ? 0 : 1].push({ kind: "glb", name: m, at: [px - x0, y, pz - z0], turn: [0, r * 7200, 0], scale: size * low, bright: true, ...(color ? { color } : {}) });
      }
      const its = parts.map((list, n) => { const name = `turf-${i},${j}-${n}`; return list.length ? (g.model(name, list, this.sheet), g.add(name, { x: x0, z: z0, visible: false })) : null; });
      this.turf.set(key, { its, x: x0, z: z0 }); return true;
    }
    return false;
  }
  /** What the eye can see, on the map: where it stands, where it looks, half its angle. The engine draws whatever is visible, also behind the eye. */
  cone = { x: 0, z: 0, yaw: 0, half: 60 };
  see(x: number, z: number, yaw: number, pitch: number, fov: number, aspect: number): void {
    const half = Math.atan(Math.tan(fov / 2 / DEG) * aspect) * DEG;
    this.cone = { x, z, yaw, half: half + 9 + Math.max(0, Math.abs(pitch) - 22) * 1.6 };
  }
  /** Whether a place, `r` wide, lies in the view. */
  seen(x: number, z: number, r: number): boolean {
    const c = this.cone, dx = x - c.x, dz = z - c.z, d = Math.hypot(dx, dz);
    if (d < r) return true;
    const a = Math.abs(((((Math.atan2(dx, dz) * DEG - c.yaw) % 360) + 540) % 360) - 180);
    return a < c.half + Math.asin(r / d) * DEG;
  }
  private turn = 0;
  private streams(): void {
    // The cone is a little wider than the view, so each kind of scenery needs its turn only now and then.
    const h = this.world.hero, turn = this.turn++ % 3;
    if (turn === 0) {
      // The ground lies in three nets: fine below the feet, half as fine across the valley, coarse beyond.
      for (const b of this.ground) { const d = Math.max(Math.abs(b.x - h.x), Math.abs(b.z - h.z)) - 50, on = this.seen(b.x, b.z, 74); b.now = d < (b.now === 0 ? 16 : 10) ? 0 : d < (b.now <= 1 ? 135 : 125) ? 1 : 2; b.by.forEach((it, i) => show(it, on && i === b.now)); }
    } else if (turn === 1) {
      // Four far cells that are all far away are drawn as one block.
      for (const b of this.blocks) {
        for (const c of b.cells) c.shown = c.hasNear && Math.hypot(c.x - h.x, c.z - h.z) < NEAR + (c.shown ? 8 : 0);
        const whole = b.has && b.cells.every((c) => !c.shown); show(b.it, whole && this.seen(b.x, b.z, 80));
        for (const c of b.cells) { const on = !whole && this.seen(c.x, c.z, 42); show(c.near, on && c.shown); show(c.far, on && !c.shown); }
      }
    } else for (const t of this.turf.values()) {
      // Far off the grass sinks slowly into the ground, first the greater half of it, then the rest: it never ends at a line.
      const d = Math.hypot(t.x - h.x, t.z - h.z), on = d < 34 && this.seen(t.x, t.z, 12);
      t.its.forEach((it, n) => { const end = n ? 34 : 25; if (it && on && d < end) it.y = -0.75 * ease(end - 12, end, d); show(it, on && d < end); });
    }
  }

  // ───────── small lights ─────────
  burst(kind: string, x: number, y: number, z: number, size = 1, long = 0.5): void { const b = this.bursts.reduce((a, q) => (q.t / q.long > a.t / a.long ? q : a)); Object.assign(b, { kind, t: 0, long, size }); b.it.x = x; b.it.y = y; b.it.z = z; b.it.ry = this.now * 400; b.it.scale(size); b.it.model(kind + "0"); b.it.visible = true; }
  ring(kind: "gust" | "wave", x: number, y: number, z: number, yaw: number, size: number, long: number, wait = 0): void { const b = this.rings.reduce((a, q) => (q.t / q.long > a.t / a.long ? q : a)); Object.assign(b, { kind, t: -wait, long, size }); b.it.x = x; b.it.y = y; b.it.z = z; b.it.ry = yaw; b.it.visible = false; }
  swing(name: string): void {
    const b = BLOWS[name]; this.slashT = -b.from; this.slashLong = b.to - b.from + 0.1; this.slash.visible = false;
    const kind = name === "whirl" || name === "plunge" ? "round" : b.heavy || name === "cut3" ? "great" : "slash";
    this.slashIn.model(kind + "0"); this.slash.scale(1); (this.slash as Thing & { kind?: string }).kind = kind;
    const upright = name === "cut3" || name === "cleave"; (this.slash as Thing & { low?: number }).low = upright ? 0.1 : 0.85;
    this.slashIn.rx = upright ? 0 : 90; this.slashIn.ry = upright ? 90 : 0; this.slashIn.rz = name === "cut1" ? 9 : name === "cut2" ? -9 : 0;
  }
  private lights(dt: number): void {
    for (const b of this.bursts) { if (b.t >= b.long) { b.it.visible = false; continue; } b.t += dt; b.it.model(b.kind + Math.min(5, Math.floor((b.t / b.long) * 6))); }
    for (const b of this.rings) { if (b.t >= b.long) { b.it.visible = false; continue; } b.t += dt; if (b.t < 0) continue; const k = b.t / b.long; b.it.visible = true; b.it.model(b.kind + Math.min(2, Math.floor(k * 3))); b.it.scale(b.size * (0.25 + 0.75 * (1 - (1 - k) ** 2))); if (b.kind === "gust") { b.it.x += Math.sin(b.it.ry / DEG) * dt * 15; b.it.z += Math.cos(b.it.ry / DEG) * dt * 15; } }
    if (this.slashT < this.slashLong) {
      const h = this.world.hero; this.slashT += dt; const k = this.slashT / this.slashLong, kind = (this.slash as Thing & { kind?: string }).kind;
      this.slash.visible = k >= 0 && k < 1; this.slash.x = h.x; this.slash.y = h.y + ((this.slash as Thing & { low?: number }).low ?? 0.85); this.slash.z = h.z; this.slash.ry = h.yaw;
      if (k >= 0) { this.slashIn.model(kind + String(Math.min(2, Math.floor(k * 3)))); this.slash.scale(0.8 + 0.2 * Math.min(1, k * 2)); }
    } else this.slash.visible = false;
  }

  // ───────── figures ─────────
  private courier(dt: number, stopped: boolean): void {
    const h = this.world.hero, it = this.hero; let clip = "idle", loop = true, speed = 1, fade = 0.12; const v = h.speed;
    const fighting = this.world.foes.some((f) => f.awake && Math.hypot(f.x - h.x, f.z - h.z) < 11);
    switch (h.state) {
      case "walk":
        if (this.talker) clip = "idle"; else if (this.got > 0) { clip = "got"; loop = false; } else if (h.sliding) clip = "fall"; else if (v > 6.3) { clip = "sprint"; speed = v / 7.6; } else if (v > 2.8) { clip = "run"; speed = v / 5.4; } else if (v > 0.35) { clip = "walk"; speed = 0.55 + v / 2.6; }
        else if (h.t < 0.26 && this.heroClip === "land") { clip = "land"; loop = false; } else { clip = fighting ? "ready" : "idle"; fade = 0.2; }
        break;
      case "air": clip = h.diving ? "plunge" : h.vy > 1.5 ? "jump" : "fall"; loop = clip === "fall"; fade = clip === "fall" ? 0.22 : 0.06; break;
      case "glide": clip = "glide"; fade = 0.2; break;
      case "climb": clip = "climb"; speed = Math.min(2.4, Math.hypot(h.climbing.x, h.climbing.y) / 2.3); break;
      case "swim": clip = v > 0.6 ? "swim" : "float"; fade = 0.3; break;
      case "swing": clip = h.blow === "plunge" ? "slam" : h.blow; loop = false; fade = 0.035; break;
      case "charge": clip = "charge"; loop = false; fade = 0.1; break;
      case "horn": case "hurt": case "vault": case "dodge": case "down": clip = h.state; loop = false; fade = 0.05; break;
    }
    if (this.landed > 0) { this.landed -= dt; if (h.state === "walk" && v < 2.8) { clip = "land"; loop = false; fade = 0.05; } }
    const pose = this.view.pose?.() ?? null; if (pose) { clip = pose; loop = true; speed = 1; fade = 0.15; }
    // The same blow twice in a row starts anew.
    const again = !loop && h.t < this.lastT;
    this.lastT = h.t;
    if (!loop) speed *= ONCE;
    if (clip !== this.heroClip || again) { it.play(clip, { loop, fade, speed, restart: !loop }); this.heroClip = clip; }
    it.speed = stopped ? 0.05 : speed;
    it.x = h.x; it.z = h.z; this.showY = h.state === "walk" ? soft(this.showY, h.y, 30, dt) : h.y; if (Math.abs(this.showY - h.y) > 0.5) this.showY = h.y; it.y = this.showY;
    // Leaning into curves, forward on wings.
    const turn = Math.max(-1, Math.min(1, ((((h.yaw - this.lastYaw + 540) % 360) - 180) / Math.max(dt, 0.001)) / 260)); this.lastYaw = h.yaw;
    this.leanZ = soft(this.leanZ, (h.state === "glide" ? -26 : v > 4 && h.state === "walk" ? -9 : 0) * turn, 7, dt); this.leanX = soft(this.leanX, h.state === "glide" ? Math.max(-12, Math.min(18, -h.vy * 2.4)) : 0, 6, dt);
    it.ry = turnTo(it.ry, h.yaw, h.state === "swing" ? 2000 * dt : 1100 * dt); it.rz = this.leanZ; it.rx = this.leanX;
    this.kite.visible = h.state === "glide"; this.horn.visible = h.state === "horn"; const armed = !(h.state === "climb" || h.state === "swim" || h.state === "glide" || this.talker !== "" || pose !== null); if (armed !== this.armed) { this.armed = armed; it.show("opener", armed); }
    // The shadow falls on what lies below.
    const f = this.world.place.floor(h.x, h.z, h.y), up = h.y - f.y; this.lay(this.shade, h.x, Math.max(f.y, this.world.place.sea + 0.02) + 0.05, h.z, f.built); this.shade.visible = h.state !== "climb" && h.state !== "swim" && up < 40; this.shade.scale(1.25 * Math.max(0.5, 1 - up * 0.02));
  }
  private armed = true; private showY = 0; private lastT = 0; landed = 0;
  /** Lays a flat mark on the slope. */
  private lay(t: Thing, x: number, y: number, z: number, built: boolean, yaw = 0, flat = 90): void {
    const s = built ? { x: 0, z: 0 } : this.world.ground.slope(x, z), sin = Math.sin(yaw / DEG), cos = Math.cos(yaw / DEG), on = s.x * sin + s.z * cos, side = s.x * cos - s.z * sin;
    t.x = x; t.y = y; t.z = z; t.rx = flat - Math.atan(on) * DEG; t.rz = Math.atan(side) * DEG; t.ry = yaw;
  }
  private brambles(dt: number, stopped: boolean): void {
    const w = this.world, h = w.hero;
    for (const kind of Object.keys(this.packs) as FoeKind[]) {
      const pack = this.packs[kind], big = !!SORTS[kind].heavy;
      for (const f of pack) if (f.foe && (!w.foes.includes(f.foe) || (!f.foe.alive && f.foe.goneFor > 0.16) || Math.hypot(f.foe.x - h.x, f.foe.z - h.z) > 71)) { f.foe = null; f.it.visible = f.shadow.visible = f.danger.visible = false; }
      const free = pack.filter((f) => !f.foe);
      if (free.length) for (const e of w.foes) { if (e.kind !== kind || !e.alive || pack.some((f) => f.foe === e)) continue; if (Math.hypot(e.x - h.x, e.z - h.z) < 66) { const f = free.pop(); if (!f) break; f.foe = e; f.clip = ""; f.it.visible = f.shadow.visible = true; f.it.ry = e.yaw; if (big) { f.bark = e.bark > 0; f.it.show("shield", f.bark); } } }
      for (const f of pack) {
        const e = f.foe; if (!e) continue; const v = Math.hypot(e.vx, e.vz);
        let clip = "idle", loop = true, speed = 1, fade = 0.14;
        if (!e.alive) { clip = "hit"; loop = false; fade = 0.03; } else switch (e.state) {
          case "wind": clip = kind === "thornling" ? "wind" : "wind-" + e.act; loop = false; fade = 0.1; break;
          case "leap": case "sweep": case "stomp": case "throw": case "dive": case "charge": case "hit": case "notice": case "rest": clip = e.state; loop = false; fade = 0.05; break;
          case "dazed": clip = "dazed"; break;
          default: if (kind === "thornling" && v > 2.4) { clip = "run"; speed = v / 4.1; } else if (v > 0.25) { clip = "walk"; speed = v / FIGURES[kind][2]; }
        }
        const own = this.view.clip?.(e, clip); if (own) { clip = own; loop = true; speed = 1; fade = 0.14; }
        if (!loop) speed *= ONCE;
        if (clip !== f.clip || (!loop && e.t < 0.02)) { f.it.play(clip, { loop, fade, speed, restart: !loop }); f.clip = clip; }
        f.squash = soft(f.squash, 0, 13, dt); const q = f.squash; f.it.scale(1 + 0.24 * q, 1 - 0.22 * q, 1 + 0.24 * q);
        f.it.speed = stopped ? 0.05 : speed * (w.slow > 0 ? 0.3 : 1);
        const on = this.seen(e.x, e.z, 4); show(f.it, on); show(f.shadow, on);
        f.it.x = e.x; f.it.y = e.y; f.it.z = e.z; f.it.ry = turnTo(f.it.ry, e.yaw, 700 * dt);
        if (big && f.bark !== e.bark > 0) { f.bark = e.bark > 0; f.it.show("shield", f.bark); }
        this.lay(f.shadow, e.x, w.place.floor(e.x, e.z, e.y).y + 0.05, e.z, false);
        const warns = e.alive && e.state === "wind" && e.act !== "throw"; f.danger.visible = warns;
        if (warns) { f.danger.model("warn-" + (WARNS.includes(e.act) ? e.act : "leap")); const k = Math.min(1, e.t / (e.warn * 0.8)); f.danger.scale(0.35 + 0.65 * k); this.lay(f.danger, e.x, e.y - e.lift + 0.09, e.z, false, e.yaw, 90); }
      }
    }
  }
  private things(dt: number): void {
    const w = this.world, h = w.hero, t = this.now;
    for (const o of this.spots.values()) {
      const s = o.s, it = o.it; if (!it) continue; const d = Math.hypot(s.x - h.x, s.z - h.z), on = d < (s.kind === "gate" ? 460 : s.kind === "person" ? 48 : s.kind === "read" ? 75 : 190) && !w.hidden(s) && this.seen(s.x, s.z, s.kind === "gate" ? 15 : 3); o.on = on;
      if (s.kind === "person") {
        it.visible = on; o.extra!.visible = on && d < 40; if (!on) continue;
        const talk = this.talker === s.id, look = d < 6 || talk ? Math.atan2(h.x - s.x, h.z - s.z) * DEG : (s.ry ?? 0);
        it.ry = turnTo(it.ry, look, 200 * dt); const clip = talk ? "talk" : d < 9 && d > 4.5 && !w.did("met-" + s.id) ? (s.id === "pepper" ? "hop" : "wave") : s.id === "pepper" ? "graze" : "idle"; if (it.clips.length) it.play(this.view.clip?.(s, clip) ?? clip, { fade: 0.3 });
      } else if (s.kind === "letterbox") it.visible = on;
      else if (s.kind === "chest") { it.visible = on; if (o.model === "chest" && w.did(s.id)) { o.model = "chest-open"; it.model(this.wrap(o.model)); } }
      else if (s.kind === "heart") {
        it.visible = on;
        if (o.model === "heart" && w.did(s.id)) { o.model = "bloom"; it.model(this.wrap(o.model)); o.swing = 0.01; }
        o.swing = soft(o.swing, 0, 6, dt); const k = o.model === "bloom" ? 1 - o.swing : 1 + 0.02 * Math.sin(t * 2.2) - o.swing * 0.12; it.scale(k * (1 + o.swing * 0.2), k, k * (1 + o.swing * 0.2));
      } else if (s.kind === "bell") { it.visible = o.extra!.visible = on; o.swing = Math.max(0, o.swing - dt * 0.28); const ringing = (w.bells[s.id] ?? 0) > 0; o.extra!.rx = Math.sin(t * 5.2) * 26 * Math.max(o.swing, ringing ? 0.22 : 0); }
      else if (s.kind === "dummy") { it.visible = on; o.swing = Math.max(0, o.swing - dt * 0.9); const k = o.swing * o.swing * Math.sin((1 - o.swing) * 11) * 17, a = Math.atan2(s.x - h.x, s.z - h.z) - (s.ry ?? 0) / DEG; it.rx = Math.cos(a) * k; it.rz = -Math.sin(a) * k; }
      else if (s.kind === "horn") { it.visible = !w.deeds.horn && on; it.ry = (t * 40) % 360; }
      else if (s.kind === "door" || s.kind === "gate") { if (!w.did(s.id)) it.visible = on; else if (it.visible) { it.y -= dt * (s.kind === "door" ? 2.2 : 6); if (it.y < w.yOf(s) - (s.kind === "door" ? 5.4 : 17)) it.visible = false; } }
      else show(it, on);
    }
    for (const c of this.clouds) { const a = c.a + t * 0.0022; c.it.x = this.cone.x + Math.sin(a) * c.far; c.it.z = this.cone.z + Math.cos(a) * c.far; c.it.y = c.y; }
    this.flock.forEach((o, i) => {
      const a = t * 0.13 - i * 0.16 - (i % 2) * 0.05, R = 46 + (i % 3) * 5, [fx, fz] = region().flock ?? [0, 0], x = fx + Math.sin(a) * R, z = fz + Math.cos(a) * R, on = Math.hypot(x - h.x, z - h.z) < 190 && this.seen(x, z, 4); o.body.visible = on; if (!on) return;
      const beat = Math.sin(t * 3.4 + i * 1.3) * 26 * Math.max(0, Math.sin(t * 0.5 + i)) + 14; o.body.x = x; o.body.z = z; o.body.y = 35 + i * 1.6 + Math.sin(t * 0.4 + i) * 2; o.body.ry = a * DEG + 90; o.body.rz = -14; o.l.rz = beat; o.r.rz = -beat;
    });
    for (const b of this.briars) { const d = Math.hypot(b.x - h.x, b.z - h.z); if (w.did(b.id)) { b.sink += dt * 3.2; b.it.y = b.y - b.sink; } b.it.visible = b.sink < 18 && d < 430 && this.seen(b.x, b.z, 9); const far = d > (b.far ? 58 : 66); if (far !== b.far) { b.far = far; b.it.model(this.wrap(far ? "far-briar" : "briar")); } }
    this.sparks.forEach((o, i) => { const s = w.sparks[i]; show(o, !!s); if (s) { o.x = s.x; o.y = s.y; o.z = s.z; o.scale(s.mine ? 1.7 : 1.35); } });
    w.strays.forEach((s, i) => { const o = this.strays[i], d = Math.hypot(s.x - h.x, s.z - h.z); o.body.visible = !s.gone && d < 90 && this.seen(s.x, s.z, 2); if (!o.body.visible) return; const fly = s.t < 1, f = fly ? Math.sin(t * 22) * 48 : 20 + Math.sin(t * 2.4 + i) * 14; o.body.x = s.x; o.body.y = s.y + (fly ? 0 : Math.sin(t * 1.9 + i) * 0.08); o.body.z = s.z; o.body.ry = fly ? Math.atan2(s.tx - s.fx, s.tz - s.fz) * DEG : (t * 12 + i * 40) % 360; o.l.rz = f; o.r.rz = -f; });
    w.place.vents.forEach((v, i) => { const on = Math.hypot(v.x - h.x, v.z - h.z) < 95 && this.seen(v.x, v.z, 4); for (let k = 0; k < 3; k++) { const o = this.winds[i * 3 + k]; o.visible = on; if (!on) continue; const p = (t * 0.22 + k / 3) % 1; o.y = v.y + 0.3 + p * 17; o.scale(1.2 + p * 2.2); } });
    const night = dark(w.clock); for (const l of this.lit) l.it.visible = night && Math.hypot(l.x - h.x, l.z - h.z) < 160 && this.seen(l.x, l.z, 42);
    this.wet = rain(w.deeds.time); this.drops.forEach((d, i) => { d.visible = this.wet > 0.15; d.x = h.x; d.z = h.z; d.y = h.y + 5.5 - ((t * 11 + i * 9) % 18); });
    this.water.y = w.place.sea - 0.02; this.water.x = (t * 0.35) % 16; this.water.z = (t * 0.2) % 16;
    this.got = Math.max(0, this.got - dt);
    this.view.update?.(dt); this.roses?.update(dt);
  }
  /** Struck brambles give way for a moment. */
  squash(foe: Foe, by: number): void { for (const f of this.packs[foe.kind]) if (f.foe === foe) f.squash = by; }
  /** Whether a spot was drawn in this frame. */
  spotSeen(id: string): boolean { return !!this.spots.get(id)?.on; }
  /** A bell was struck, a heart was hit. */
  nudge(id: string): void { const o = this.spots.get(id); if (o) o.swing = 1; }

  update(dt: number, stopped: boolean): void {
    this.now += dt;
    this.streams(); this.courier(dt, stopped); this.brambles(dt, stopped); this.things(dt); this.lights(dt);
    if ((this.moodT -= dt) <= 0) { const cast = region().cast, k = this.world.rules.fog ? 0.3 : 1; this.moodT = k; this.stage.mood(light(this.world.clock, this.wet, cast, this.fog), k); }
  }
  tall(f: Foe): number { return SORTS[f.kind].tall; }
}

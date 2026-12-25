// Seven Keys Till Dawn, building the shell of the house out of the plan: floors, ceilings, wallpaper, panelling, and
// the light of the lamps on them. The light is worked out when a model is built, so a room is built once for every set
// of lamps that burn in it, the first time it is needed. What stands in the rooms comes from assets/house.glb.

import type { Lamp, Part, Stage3D, Thing } from '../../../engine/api/stage3d';
import { HIGH, MAPS, ROOMS, STOREY, THICK, WALLS, WAYS } from './plan';
import { SPOTS, type Spot } from './spots';

const TILE: Record<string, number | [number, number]> = { 'w-lobby': 1.6, 'w-hall1': 1.4, 'w-hall2': 1.4, 'w-dining': 1.5, 'w-room': 1.4, 'w-panel': [1.1, 0.95], 't-parquet': 1.6, 't-carpet': 1.5, 't-red': 1.5, 't-tile': 1.5, 't-boards': 1.5, 't-ceiling': 1.45 };
/** How high the panelling reaches, and the openings. */
const PANEL = 0.95, OPENING = { arch: 2.4, door: 2.16, double: 2.36, gate: 2.42 };
const WOOD = '#5a3a26', WARM = '#ffc98a';

/** Lamps of a room and where their light comes from. */
type Burns = { spot: Spot; at: [number, number, number]; radius: number; power: number };
const LAMPS: Record<string, Burns[]> = {};
function lamps(room: string): Burns[] {
  if (LAMPS[room]) return LAMPS[room];
  const list: Burns[] = (LAMPS[room] = []);
  for (const s of SPOTS) {
    const kind = s.kind, y = kind === 'sconce' ? 1.95 : kind === 'lamp' ? 1.6 : kind === 'fire' ? 0.7 : kind === 'candle' ? 1.25 : 1.1;
    if (s.room !== room || !['sconce', 'lamp', 'fire', 'candle', 'nightlamp'].includes(kind)) continue;
    // The lamp on the corridor table burns with the wall lamps.
    list.push({ spot: s, at: [s.x + (kind === 'fire' ? 0.6 : 0), y, s.z - (kind === 'sconce' ? 0.35 : 0)], radius: kind === 'candle' ? 3.6 : kind === 'nightlamp' ? 5 : 5.6, power: kind === 'candle' ? 0.7 : kind === 'sconce' ? 0.8 : 1 });
  }
  return list;
}
export const lampsOf = (room: string): Spot[] => lamps(room).map((l) => l.spot);

export class Shell {
  private stage: Stage3D;
  private things: Record<string, { parts: { image: string; list: Part[] }[]; things: Thing[]; mask: number }> = {};
  constructor(stage: Stage3D) {
    this.stage = stage;
    for (const letter of Object.keys(ROOMS)) if (ROOMS[letter].name !== 'lift') this.things[letter] = { parts: this.plan(letter), things: [], mask: -1 };
  }

  /** The parts of a room, sorted by the picture that lies on them. */
  private plan(letter: string): { image: string; list: Part[] }[] {
    const r = ROOMS[letter], heaps: Record<string, Part[]> = {}, put = (image: string, at: [number, number, number], size: [number, number, number], color = '#ffffff'): void => { (heaps[image] ??= []).push({ kind: 'box', at: at, size: size, color: color }); };
    const map = MAPS[r.storey], base = r.storey * STOREY;
    let x0 = 99, x1 = 0, z0 = 99, z1 = 0;
    map.forEach((row, i) => [...row].forEach((c, x) => { if (c === letter) { const z = map.length - 1 - i; x0 = Math.min(x0, x); x1 = Math.max(x1, x + 1); z0 = Math.min(z0, z); z1 = Math.max(z1, z + 1); } }));
    const mx = base + (x0 + x1) / 2, mz = (z0 + z1) / 2;
    put(r.floor, [mx, -0.05, mz], [x1 - x0, 0.1, z1 - z0]);
    put('t-ceiling', [mx, HIGH + 0.05, mz], [x1 - x0, 0.1, z1 - z0], '#e6dccb');
    /** A stretch of wall seen from this room: `side` is +1 when the room lies north or east of it. */
    const face = (along: boolean, x: number, z: number, long: number, side: number, from: number): void => {
      const strip = (image: string, low: number, high: number, thick: number, color?: string): void => {
        if (high <= low) return;
        const off = side * (THICK / 2 - 0.05 + thick), y = (low + high) / 2;
        put(image, along ? [x + long / 2, y, z + off] : [x + off, y, z + long / 2], along ? [long, high - low, 0.1] : [0.1, high - low, long], color);
      };
      strip(r.wall, Math.max(from, PANEL), HIGH, 0, r.tint);
      if (from < PANEL) { strip('w-panel', from, PANEL, 0.008, '#cbb9a8'); strip('', PANEL - 0.02, PANEL + 0.05, 0.025, WOOD); strip('', 0, 0.13, 0.02, WOOD); }
      strip('', HIGH - 0.09, HIGH, 0.03, '#d9cdb8');
    };
    for (const w of WALLS) if (w.storey === r.storey) { if (w.high === letter) face(w.along, w.x, w.z, w.long, 1, 0); if (w.low === letter) face(w.along, w.x, w.z, w.long, -1, 0); }
    for (const w of WAYS) {
      if (w.a !== letter && w.b !== letter) continue;
      const north = map[map.length - 1 - w.z][w.x - base] === letter, top = OPENING[w.kind];
      face(w.along, w.x, w.z, w.wide, north ? 1 : -1, top);
      if (w.kind === 'door') {
        // Wood in the opening, so that no wallpaper shows in the gap beside the door.
        for (const [from, long, low, high] of [[0, 0.02, 0, top], [0.98, 0.02, 0, top], [0.02, 0.96, 2.1, top]]) put('', [w.x + from + long / 2, (low + high) / 2, w.z], [long, high - low, THICK - 0.01], WOOD);
        continue;
      }
      // Posts and a beam round the wide openings, drawn with the first of the two rooms.
      if (w.b !== letter) continue;
      const post = w.kind === 'gate' ? 0.25 : 0.1, deep = THICK + 0.07;
      const beam = (from: number, long: number, low: number, high: number): void => put('', w.along ? [w.x + from + long / 2, (low + high) / 2, w.z] : [w.x, (low + high) / 2, w.z + from + long / 2], w.along ? [long, high - low, deep] : [deep, high - low, long], WOOD);
      beam(-0.06, post + 0.06, 0, top + 0.1); beam(w.wide - post, post + 0.06, 0, top + 0.1); beam(post, w.wide - post * 2, top - 0.06, top + 0.1);
    }
    return Object.entries(heaps).map(([image, list]) => ({ image: image, list: list }));
  }

  /** Shows a room in the light of the lamps that burn in it, or hides it. */
  show(letter: string, on: boolean, burns: (s: Spot) => boolean): void {
    const t = this.things[letter];
    if (!t) return;
    if (!on) { for (const q of t.things) q.visible = false; return; }
    const list = lamps(letter), mask = list.reduce((m, l, i) => m + (burns(l.spot) ? 1 << i : 0), 0), fresh = mask !== t.mask;
    if (fresh) {
      const light: Lamp[] = list.filter((_, i) => mask & (1 << i)).map((l) => ({ at: l.at, color: WARM, radius: l.radius, power: l.power }));
      for (const [i, p] of t.parts.entries()) {
        const name = `shell-${letter}-${p.image}-${mask}`;
        this.stage.model(name, p.list, { ...(p.image ? { image: p.image, tile: TILE[p.image] } : {}), lamps: light, cut: 1 });
        if (t.things[i]) t.things[i].model(name); else t.things[i] = this.stage.add(name);
      }
      t.mask = mask;
    }
    for (const q of t.things) q.visible = true;
  }
}

/** Which rooms can be seen from one: through every opening that is not shut, two openings deep. */
export function seen(from: string, open: Record<string, number>): Set<string> {
  const out = new Set([from]);
  let edge = [from];
  for (let deep = 0; deep < 3; deep++) {
    const next: string[] = [];
    for (const w of WAYS) if (w.kind === 'arch' || w.kind === 'double' || open[w.id] > 0.01) for (const [p, q] of [[w.a, w.b], [w.b, w.a]]) if (edge.includes(p) && !out.has(q)) { out.add(q); next.push(q); }
    edge = next;
  }
  return out;
}
/** The sets of furniture in assets/house.glb. */
export const SETS = ['np-lobby', 'np-room', 'np-dining'];

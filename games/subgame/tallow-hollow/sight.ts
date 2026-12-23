// The Last Night of Tallow Hollow, which cells of the plan can be seen from where the player stands. All walls are higher
// than the eye, so what the plan hides is hidden in the picture as well and need not be drawn. Doors count as open.

import { CELL, type Area } from './rules';

const RAYS = 360;

export class Sight {
  private seen: Uint8Array;
  private x = 1e9;
  private z = 1e9;
  /** `far` in metres: where the fog has swallowed everything. */
  constructor(private area: Area, private far: number) { this.seen = new Uint8Array(area.w * area.h); }

  /** Looks around again when the player has gone a little way. True when something may have changed. */
  look(x: number, z: number): boolean {
    if (Math.hypot(x - this.x, z - this.z) < 0.4) return false;
    this.x = x; this.z = z;
    const { seen, area: { w, h, cells } } = this, px = x / CELL, pz = z / CELL, reach = this.far / CELL;
    seen.fill(0);
    for (let i = 0; i < RAYS; i++) {
      const a = (i * Math.PI * 2) / RAYS, dx = Math.sin(a), dz = Math.cos(a), sx = dx > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1;
      const ax = Math.abs(1 / (dx || 1e-9)), az = Math.abs(1 / (dz || 1e-9));
      let cx = Math.floor(px), cz = Math.floor(pz), tx = (dx > 0 ? cx + 1 - px : px - cx) * ax, tz = (dz > 0 ? cz + 1 - pz : pz - cz) * az;
      for (let t = 0; t < reach;) {
        if (cx < 0 || cz < 0 || cx >= w || cz >= h || !cells[cz * w + cx].floor) break;
        // The cells around it too: rays leave gaps far away, and the player goes on a little before the next look.
        for (let q = Math.max(0, cz - 1); q <= Math.min(h - 1, cz + 1); q++) for (let p = Math.max(0, cx - 1); p <= Math.min(w - 1, cx + 1); p++) seen[q * w + p] = 1;
        if (tx < tz) { t = tx; tx += ax; cx += sx; } else { t = tz; tz += az; cz += sz; }
      }
    }
    return true;
  }
  /** A place in metres. */
  at(x: number, z: number): boolean { return this.cells(Math.floor(x / CELL), Math.floor(z / CELL), 1); }
  /** Anything of a square of cells that begins at x, z. */
  cells(x: number, z: number, size: number): boolean {
    const { w, h } = this.area;
    for (let q = Math.max(0, z); q < Math.min(h, z + size); q++) for (let p = Math.max(0, x); p < Math.min(w, x + size); p++) if (this.seen[q * w + p]) return true;
    return false;
  }
}

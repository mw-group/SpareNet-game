// Daylight and lamps as one small picture laid over the box: evening and night colour it, lamps and windows take the dark away.
import type { Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import type { Box } from './box';
import { HOMES } from './beings';
import { H, W } from './ground';
import { CELL, FLOOR, TOP } from './look';

const COLS = 70, ROWS = 33, STEP = 4;
/** Red, green, blue and strength for morning, noon, evening and night. */
const TINT: [number, number, number, number][] = [[255, 214, 150, 0.12], [255, 255, 255, 0], [240, 120, 60, 0.2], [14, 24, 66, 0.62]];
const ROOM: [number, number, number, number][] = [[255, 214, 150, 0.1], [255, 255, 255, 0], [200, 92, 52, 0.26], [10, 16, 44, 0.72]];

export class Light {
  private map: Pixels; private room: Pixels;
  private now: number[]; private wall: number[]; private last = '';
  constructor(ctx: Ctx, private box: Box) {
    this.map = pixels(ctx, { x: 0, y: (TOP + FLOOR) / 2 - (ROWS * STEP - H) * CELL / 2, width: COLS * STEP * CELL, height: ROWS * STEP * CELL, cols: COLS, rows: ROWS, layer: 40, smooth: true });
    this.room = pixels(ctx, { x: 0, y: 0, width: 2600, height: 1500, cols: 2, rows: 2, layer: -60 });
    this.now = [...TINT[box.hour]]; this.wall = [...ROOM[box.hour]];
  }
  update(dt: number): void {
    const to = TINT[this.box.hour], wall = ROOM[this.box.hour], k = Math.min(1, dt * 0.9); let far = 0;
    for (let i = 0; i < 4; i++) { this.now[i] += (to[i] - this.now[i]) * k; this.wall[i] += (wall[i] - this.wall[i]) * k; far = Math.max(far, Math.abs(to[i] - this.now[i]) / (i === 3 ? 1 : 255)); }
    const key = this.box.homes.map((h) => h.k + ',' + h.x + ',' + h.y).join(';') + (far > 0.004 ? Math.random() : this.box.hour);
    if (key === this.last) return;
    this.last = key; this.draw();
  }
  private draw(): void {
    const { map, room, now, wall, box } = this, night = Math.max(0, now[3] - 0.15) / 0.47, d = map.data;
    const lamps = box.homes.flatMap((h) => { const k = HOMES[h.k]; return k.group === 'house' ? [{ x: h.x, y: h.y - 9, r: 34, p: 0.7 }] : k.id === 'lantern' ? [{ x: h.x, y: h.y - 16, r: 46, p: 1 }] : []; });
    for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
      const x = (i + 0.5) * STEP, y = (j + 0.5) * STEP; let glow = 0;
      for (const l of lamps) { const q = 1 - Math.hypot(x - l.x, y - l.y) / l.r; if (q > 0) glow = Math.max(glow, q * q * (3 - 2 * q) * l.p); }
      glow *= Math.min(1, night);
      const p = (j * COLS + i) * 4, a = now[3] * (1 - glow * 0.82);
      d[p] = now[0] + (255 - now[0]) * glow; d[p + 1] = now[1] + (186 - now[1]) * glow; d[p + 2] = now[2] + (96 - now[2]) * glow; d[p + 3] = a * 255;
    }
    map.paint();
    for (let i = 0; i < 4; i++) { room.data[i * 4] = wall[0]; room.data[i * 4 + 1] = wall[1]; room.data[i * 4 + 2] = wall[2]; room.data[i * 4 + 3] = wall[3] * 255; }
    room.paint();
  }
}
export const inside = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < W && y < H;

// One of Us Has the Wrong Map: a map on the table. The names always stand under the drawings; how something is drawn never matters.
import type { Actor } from '../../../engine/api/core';
import { INK, MAP } from './art';
import type { Stage } from './kit';
import { PLACES, type Place } from './map';
import { NAMES } from './words';
/** Everybody draws what they love a little larger. */
const LOVE: number[][] = [[5, 7, 26, 27], [8, 9, 10, 11, 22], [12, 13, 14, 15, 24], [16, 14, 18, 27], [4, 6, 21, 25, 22], [1, 23, 26, 18, 2]];
export class Sheet {
  readonly parts: Actor[] = []; readonly cells: Actor[][] = []; readonly n: number; readonly c: number; readonly x: number; readonly y: number; readonly k: number;
  private s: Stage;
  constructor(s: Stage, map: Place[], seen: boolean[] | null, who: number, x: number, y: number, k: number, layer: number) {
    this.s = s; this.n = Math.round(Math.sqrt(map.length)); this.x = x; this.y = y; this.k = k; this.c = MAP * k / this.n; this.parts.push(s.pic(`paper-${who}-${this.n}`, x, y, layer, k));
    map.forEach((p, i) => { const [u, v] = this.at(i), on = !seen || seen[i], out: Actor[] = []; if (on) { const z = this.c / 168 * (LOVE[who].includes(p) ? 1.12 : 0.98), name = s.pick(NAMES[p]), size = Math.min(25 * Math.max(0.93, k), (this.c - 8) / s.wide(name)); out.push(s.pic('p-' + PLACES[p], u, v + this.c * 0.09, layer + 1, z), s.text(u, v - this.c * 0.37, name, size, INK, layer + 2)); } else out.push(s.pic('dark', u, v, layer + 1, this.c / 172)); this.cells.push(out); this.parts.push(...out); });
  }
  at(i: number): [number, number] { const h = (this.n - 1) / 2; return [this.x + (i % this.n - h) * this.c, this.y + (Math.floor(i / this.n) - h) * this.c]; }
  kill(): void { for (const a of this.parts) if (a.alive) a.kill(); }
}

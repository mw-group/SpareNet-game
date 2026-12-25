// How every place looks: what lies behind it, what one stands on, for which size its picture was made, where things are, who lives there.
import type { Actor } from '../../../engine/api/core';
import { footOf } from './art';
import type { Stage } from './kit';
import { PLACES, type Place, type Size } from './rules';

export const FOOT = -205;
/** Where the middle of a picture of the ground lies, so that its upper edge is under the feet. */
export const LAND = FOOT - 192;
interface Look { bg: string; ground: string; home: number; /** Where the lost thing lies. */ x: number; life?: 'sparrow' | 'snail' | 'ant' | 'bee' | 'fish' }
const look = (bg: string, ground: string, home: number, x = 130, life?: Look['life']): Look => ({ bg: bg, ground: ground, home: home, x: x, life: life });
const LOOK: Record<Place, Look> = {
  porch: look('yard', 'wood', 0, 160, 'sparrow'), bed: look('yard', 'soil', 0, 160, 'snail'), stone: look('yard', 'soil', 0, 0, 'sparrow'), foot: look('yard', 'soil', 0, 0, 'snail'), gap: look('dark', 'soil', 1, 60, 'snail'), green: look('glass', 'wood', 0, 60), shelf: look('glass', 'wood', 1, 40), beam: look('glass', 'wood', 2, -210), pool: look('pond', 'stone', 0, 0, 'fish'), leaf: look('pond', 'leaf', 2, 60, 'fish'), lotus: look('pond', 'wax', 3, 60, 'bee'), lantern: look('pond', 'stone', 0), top: look('pond', 'stone', 1, 100), pear: look('tree', 'soil', 0, 130, 'sparrow'), hollow: look('dark', 'bark', 1, 60), cat: look('tree', 'soil', 1, 130), eaves: look('yard', 'iron', 1, 60, 'sparrow'), attic: look('attic', 'wood', 0, 90), clock: look('dark', 'iron', 2, 60), spring: look('dark', 'iron', 3, 60), crack: look('dark', 'wood', 2), hearth: look('house', 'wood', 2, 230), key: look('dark', 'iron', 3, -270), shed: look('shed', 'wood', 0, 180), hive: look('shed', 'wood', 2, 200, 'bee'), comb: look('honey', 'wax', 3, 60, 'bee'), ants: look('yard', 'soil', 2, 0, 'ant'), store: look('burrow', 'soil', 3, 110, 'ant'), pipe: look('pipe', 'clay', 2, 60),
};
export const lookOf = (at: number): Look => LOOK[PLACES[at]];
/** What covers each lost thing and which way it has to be moved. */
export const COVER: [string, 'up' | 'left' | 'right' | 'down'][] = [['c-pot', 'up'], ['c-soil', 'left'], ['c-leaf', 'right'], ['c-stone', 'right'], ['c-fur', 'up'], ['c-moss', 'left'], ['c-leaf', 'up'], ['c-wood', 'up'], ['c-straw', 'right'], ['c-straw', 'left'], ['c-dust', 'right'], ['c-wood', 'left'], ['c-dust', 'left'], ['c-soil', 'right'], ['c-web', 'left'], ['c-leaf', 'left'], ['c-straw', 'up'], ['c-dust', 'up'], ['c-petal', 'left'], ['c-web', 'right'], ['c-wood', 'right'], ['c-wax', 'up'], ['c-wax', 'right'], ['c-moss', 'right']];

/** How tall one stands on the screen in each size. */
export const TALL = [1.12, 0.92, 0.78, 0.66];
/** Here one stands inside, so that the picture frames the screen. */
const INSIDE: Place[] = ['gap', 'hollow', 'crack', 'key', 'store', 'pipe', 'clock'];
/** How much nearer the place is seen than its picture was made for. */
export const near = (at: number, size: Size): number => Math.max(INSIDE.includes(PLACES[at]) ? 1.9 : 0, [0.42, 0.62, 1, 1.62, 2.4, 2.8][Math.max(-2, Math.min(3, size - lookOf(at).home)) + 2]);

/** Oneself: one actor for every pose, only one of them shown. */
export class Me {
  private poses = new Map<string, Actor>(); private now = ''; private clock = 0; x = 0; foot = FOOT; face = 1; alpha = 1; scale: number;
  constructor(private s: Stage, size: Size, private layer: number, more = 1) { this.scale = TALL[size] * more; }
  pose(n: string): void {
    if (this.now !== n) { this.now = n; if (!this.poses.has(n)) this.poses.set(n, this.s.pic('me-' + n, 0, 0, this.layer, this.scale)); }
    for (const [q, a] of this.poses) a.visible = q === n; const a = this.poses.get(n)!; a.x = this.x; a.y = this.foot + footOf('me-' + n) * this.scale; a.scaleX = Math.abs(a.scaleX) * this.face; a.alpha = this.alpha;
  }
  /** Feet move with the way that was walked. */
  step(d: number): void { this.clock += d; this.pose('w' + (Math.floor(this.clock / (34 * this.scale)) % 4)); }
  get stride(): number { return Math.floor(this.clock / (68 * this.scale)); }
}
/** Puts a picture with its foot on the ground. */
export const standing = (s: Stage, name: string, x: number, foot: number, layer: number, scale = 1): Actor => s.pic(name, x, foot + footOf(name) * scale, layer, scale);

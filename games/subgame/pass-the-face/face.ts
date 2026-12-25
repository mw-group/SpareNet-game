// Pass the Face On, a face laid together from its parts, and the table where the player builds one.
import type { Actor } from '../../../engine/api/core';
import { CREAM, HEADS, INK, MUSTARD } from './art';
import { clamp, easeBack, L, type Stage } from './kit';
import { BROW, EAR, EYE, HAIR, HEAD, hatOf, KINDS, MOUTH, NOSE, PARTS, SNOWMAN, THING, VILLAGERS, type Face, type Say } from './rules';
import { hear } from './sounds';
import { PART } from './words';

const TOPS = [6, 7, 8, 9, 10, 12, 15, 16, 17], BROW_Y = [56, 60, 64, 66, 86, 84];
export interface Look { coat?: number; wear?: string; dark?: boolean[]; side?: boolean; hat?: [number, number] }
/** One face: about 440 by 470 at the scale 1, the middle between eyes and mouth is x, y. */
export class FaceView {
  face: Face; readonly k: number; private s: Stage; private part: Record<string, Actor> = {}; private how: Look; private layer: number; x: number; y: number; private near = 1;
  constructor(s: Stage, x: number, y: number, k: number, layer: number, face: Face, how: Look = {}) { this.s = s; this.x = x; this.y = y; this.k = k; this.layer = layer; this.how = how; this.face = face; for (const n of ['coat', 'head', 'earL', 'earR', 'hair', 'wear', 'flapL', 'flapR', 'brow', 'eye', 'mouth', 'thing', 'nose', 'hatch']) this.part[n] = s.ctx.world.spawn({ x: x, y: y, layer: layer, image: s.art.need('head-0') }); this.show(face); }
  get actors(): Actor[] { return Object.values(this.part); }
  /** Where a part lies on the screen, and how wide it is about. */
  spot(p: number): [number, number, number] { const h = HEADS[this.face[HEAD]], k = this.k; const m = this.mouthY(); const q: [number, number, number][] = [[0, h.chin + 26, h.w * 1.7], [0, h.top + 4, 190], [0, BROW_Y[this.face[EYE]], 200], [0, 24, 180], [0, -14, 110], [0, m, 150], [h.w + 12, 12, 100], this.thingAt(this.face[THING])]; return [this.x + q[p][0] * k, this.y + q[p][1] * k, q[p][2] * k]; }
  private mouthY(): number { const h = HEADS[this.face[HEAD]], n = this.face[NOSE]; return Math.max(h.chin + 34, -72 - [0, 0, 0, 18, 12, 26][n]); }
  private thingAt(t: number): [number, number, number] { const h = HEADS[this.face[HEAD]]; if (t === 1) return [62, -58, 70]; if (t === 2) return [0, 26, 230]; if (t === 3) return [0, this.mouthY() + 24, 170]; if (t === 4 || t === 14) return [0, h.chin - 36, 240]; if (t === 5) return [84 * h.w / 112, 118 + h.top - 136, 90]; if (t === 11) return [90, this.mouthY() - 6, 110]; if (t === 13) return [0, 40, 260]; if (TOPS.includes(t)) return [0, h.top + 40, 170]; return [96, -130, 60]; }
  show(face: Face): void {
    this.face = face; const { s, k } = this, h = HEADS[face[HEAD]], w = h.w / 112, up = h.top - 136, d = this.how.dark ?? [], hat = this.how.hat;
    const set = (n: string, pic: string | null, x = 0, y = 0, sx = 1, sy = 1): void => { const a = this.part[n]; a.visible = !!pic; if (!pic) return; a.setImage(s.art.need(pic)); a.x = this.x + x * k * this.near; a.y = this.y + y * k; a.scaleX = sx * k * this.near; a.scaleY = sy * k; };
    if (this.how.wear === 'snowman') { for (const n of Object.keys(this.part)) set(n, n === 'head' ? 'snowman' : null); return; }
    set('coat', this.how.coat === undefined ? null : 'coat-' + this.how.coat, 0, h.chin - 40); set('head', 'head-' + face[HEAD]); this.part.head.alpha = d[HEAD] ? 0.35 : 1;
    const e = face[EAR], ew = e < 5 ? 'ear-' + e : 'ear-5', ex = h.w + 46; set('earR', d[EAR] || (this.how.side && e !== 0) ? null : e === 5 ? 'ear-5b' : ew, ex, 8); set('earL', d[EAR] ? null : ew, -ex, 8, -1);
    const long = face[HAIR] === 5; set('hair', d[HAIR] ? null : 'hair-' + face[HAIR], 0, up, w * (long ? 1.02 : 1.04)); set('wear', hat ? 'cap' : this.how.wear ? 'wear-' + this.how.wear : null, 0, this.how.wear === 'barber' ? 0 : up, hat ? w * [0.96, 1.1, 1.26][hat[0]] : this.how.wear === 'barber' ? 1 : w, hat ? [0.9, 1.05, 1.25][hat[0]] : 1);
    for (const q of [-1, 1]) set(q < 0 ? 'flapL' : 'flapR', hat ? 'flap' : null, q * (h.w + 4), 30 - (hat?.[1] ?? 0) * 26, 0.8, [0.55, 0.85, 1.2][hat?.[1] ?? 0]);
    set('brow', d[BROW] ? null : 'brow-' + face[BROW], 0, BROW_Y[face[EYE]]); set('eye', d[EYE] ? null : 'eye-' + face[EYE], 0, 24); const m = this.mouthY(); set('mouth', d[MOUTH] ? null : 'mouth-' + face[MOUTH], 0, m); set('nose', d[NOSE] ? null : 'nose-' + face[NOSE], 0, face[NOSE] > 2 ? -18 : -10);
    const t = face[THING], top = TOPS.includes(t); set('thing', !t || d[THING] ? null : 'thing-' + t, t === 5 ? 84 * (w - 1) : t === 11 ? 0 : 0, t === 3 ? m + 78 : t === 4 || t === 14 ? h.chin + 138 : t === 11 ? m + 78 : t === 5 || t === 13 ? up : top ? up + (face[HAIR] === 4 && t !== 15 ? 22 : 0) : 0, t === 13 || t === 15 || t === 16 ? w : 1);
    set('hatch', this.how.side ? 'hatch' : null);
  }
  /** A part gives a little jump. */
  hop(p: number): void { const a = this.part[['head', 'hair', 'brow', 'eye', 'nose', 'mouth', 'earR', 'thing'][p]], b = p === EAR ? this.part.earL : null; const o = a.scaleX, v = a.scaleY, u = b?.scaleX ?? 0, f = this.face; void this.s.run(0.2, (k) => { if (this.face !== f || !a.alive) return; const z = 0.75 + 0.25 * easeBack(k); a.scaleX = o * z; a.scaleY = v * z; if (b) { b.scaleX = u * z; b.scaleY = v * z; } }); }
  move(x: number, y: number): void { this.x = x; this.y = y; this.show(this.face); }
  /** From 0 to 1 the paper turns over. */
  turn(k: number): void { this.near = Math.max(0.01, k); this.show(this.face); }
  set alpha(v: number) { for (const a of this.actors) a.alpha = v; if (v >= 1) this.show(this.face); }
  kill(): void { for (const a of this.actors) if (a.alive) a.kill(); }
}
const FOLK: Record<string, Face> = { fisher: [2, 1, 3, 2, 4, 3, 3, 3], baker: [2, 0, 1, 1, 1, 4, 1, 0], teacher: [0, 2, 1, 1, 3, 3, 1, 2], postman: [1, 1, 2, 2, 2, 1, 2, 0], barber: [0, 3, 4, 3, 1, 3, 2, 0], child: [2, 1, 1, 4, 1, 5, 4, 0], master: [3, 2, 3, 2, 3, 0, 2, 3], florist: [1, 5, 1, 4, 2, 3, 0, 0], granny: [5, 3, 1, 0, 1, 3, 3, 2], painter: [0, 4, 4, 3, 5, 2, 1, 0], milkman: [4, 2, 0, 1, 1, 4, 1, 0], snowman: [2, 0, 0, 0, 0, 0, 0, 0] };
/** A villager in person. */
export function person(s: Stage, who: number, x: number, y: number, k: number, layer: number): FaceView { const id = VILLAGERS[who].id; return new FaceView(s, x, y, k, layer, FOLK[id], { wear: id, coat: who === SNOWMAN ? undefined : who }); }
/** The face that somebody tells about. */
export function told(s: Stage, q: Say, x: number, y: number, k: number, layer: number, hat?: Face): FaceView { return new FaceView(s, x, y, k, layer, q.face, { dark: q.dark, side: q.side, hat: hat ? hatOf(hat) : undefined }); }
/** Pencil rings where two faces differ. */
export function rings(s: Stage, on: FaceView, other: Face, layer: number, dark: boolean[] = []): Actor[] { return on.face.flatMap((v, p) => { if (v === other[p] || dark[p]) return []; const [x, y, w] = on.spot(p), a = s.pic('ring', x, y, layer); a.scaleX = w / 148; a.scaleY = Math.min(1.5 * on.k, Math.max(0.55 * on.k, w / 190)); return [a]; }); }

/** Size and place of the small picture of a part in the row. */
function icon(p: number, v: number): { pic: string; k: number; y: number; x: number } { if (p === THING && !v) return { pic: 'less', k: 0.7, y: 0, x: 0 }; const k = [0.27, 0.27, 0.54, 0.5, 0.56, 0.62, 0.5, 0.4][p]; let y = 0, x = 0; if (p === HAIR) y = [117, 160, 110, 90, 90, 0][v]; if (p === EAR) x = 24; if (p === THING) { const at: Record<number, [number, number]> = { 1: [62, -58], 2: [0, 26], 3: [0, -54], 4: [0, -180], 5: [84, 118], 6: [0, 165], 7: [-50, 165], 8: [0, 168], 9: [0, 176], 10: [0, 182], 11: [72, -62], 12: [-66, 124], 13: [0, 60], 14: [0, -152], 15: [0, 100], 16: [0, 162], 17: [74, 148] }; [x, y] = at[v]; } return { pic: `${['head', 'hair', 'brow', 'eye', 'nose', 'mouth', 'ear', 'thing'][p]}-${v}`, k: p === THING ? [0, 1, 0.34, 0.6, 0.3, 0.9, 0.55, 0.7, 0.66, 0.7, 0.6, 0.7, 1, 0.24, 0.6, 0.32, 0.27, 1][v] : p === HAIR && v < 2 ? 0.8 : p === HAIR && v === 5 ? 0.2 : k, y: y, x: x }; }

/** The table: the large face, the six kinds of the chosen part, the eight parts. */
export class Table {
  face: Face; at = NOSE; on = true; touched = false; readonly view: FaceView; changed: (() => void) | null = null;
  private s: Stage; private tabs: Actor[][] = []; private strip: Actor[] = []; private kinds: number; private low = 0; private drag: { x: number; y: number; used: boolean; done: number } | null = null; private y: number; private made = '';
  constructor(s: Stage, face: Face, y: number, kinds: number) {
    this.s = s; this.face = [...face]; this.y = y; this.kinds = kinds; const paper = s.sheet(0, y, 500, 480, L.plate - 2); this.view = new FaceView(s, 0, y - 8, 0.94, L.plate, this.face); this.own = [paper, s.sheet(0, y - 312, 690, 118, L.plate - 2, '#f3d9a8')];
    for (let p = 0; p < PARTS; p++) { const x = (p - 3.5) * 87, b = s.sheet(x, y - 425, 80, 90, L.plate - 2, '#e6c48d'), t = s.ctx.world.spawn({ x: x, y: y - 425, tags: ['part' + p] }); b.onTap(() => { if (this.on) this.choose(p); }); this.tabs[p] = [b, t]; }
    this.draw(); s.each(() => this.step());
  }
  private own: Actor[] = [];
  /** Takes the whole table away. */
  kill(): void { this.on = false; this.view.kill(); for (const a of [...this.own, ...this.strip, ...this.tabs.flat()]) if (a.alive) a.kill(); }
  set(face: Face): void { this.face = [...face]; this.touched = true; this.view.show(this.face); this.draw(); }
  choose(p: number): void { this.at = (p + PARTS) % PARTS; hear(this.s.ctx, 'tap', { volume: 0.6 }); this.draw(); this.view.hop(this.at); }
  /** To the neighbour on the one or the other side; the row does not run round. */
  turn(d: number): void { this.put(clamp(this.face[this.at] + d, 0, (this.at === THING ? this.kinds : KINDS) - 1)); }
  put(v: number): void { if (v === this.face[this.at]) { hear(this.s.ctx, 'nope', { volume: 0.4 }); return; } this.face[this.at] = v; this.face = [...this.face]; this.touched = true; this.view.show(this.face); this.view.hop(this.at); hear(this.s.ctx, 'swap' + (1 + this.at % 3), { volume: 0.7, rate: 0.8 + v * 0.07 }); this.draw(); this.changed?.(); }
  draw(): void {
    const { s, y } = this, key = this.at + '/' + this.face.join(); if (key === this.made && this.strip.length) return; this.made = key; for (const a of this.strip) a.kill(); this.strip = [];
    const n = this.at === THING ? this.kinds : KINDS, v = this.face[this.at]; if (v < this.low) this.low = v; if (v > this.low + 5) this.low = v - 5; this.low = clamp(this.low, 0, n - KINDS);
    const small = (p: number, k: number, x: number, yy: number, z: number, layer: number): Actor => { const i = icon(p, k), a = s.pic(i.pic, x - i.x * i.k * z, yy - i.y * i.k * z, layer, i.k * z); return a; };
    for (let i = 0; i < KINDS; i++) { const k = this.low + i, x = (i - 2.5) * 112, me = k === v, b = s.sheet(x, y - 312, 104, 100, L.plate - 1, me ? CREAM : '#ecca92'); b.onTap(() => { if (this.on) this.put(k); }); this.strip.push(b, small(this.at, k, x, y - 312, 1, L.plate)); if (me) { const r = s.pic('ring', x, y - 312, L.plate + 1, 0.72); r.scaleY = 0.78; this.strip.push(r); } this.strip.push(s.ctx.world.spawn({ x: x, y: y - 312, tags: ['kind' + i] })); }
    if (n > KINDS) for (const q of [-1, 1]) if (q < 0 ? this.low > 0 : this.low + KINDS < n) { const a = s.pic('arrow', q * 338, y - 312, L.plate + 1, 0.6); a.scaleX *= q; this.strip.push(a); }
    for (let p = 0; p < PARTS; p++) { const [b] = this.tabs[p], me = p === this.at; b.setImage(s.art.sheet(80, 90, me ? MUSTARD : '#e6c48d')); b.y = y - 425 + (me ? 8 : 0); this.strip.push(small(p, this.face[p], b.x, b.y, 0.78, L.plate)); }
  }
  /** Which part lies under a finger. */
  private under(x: number, y: number): number { let best = HEAD, least = 1e9; for (const p of [HAIR, BROW, EYE, NOSE, MOUTH, EAR]) { const [a, b, w] = this.view.spot(p), dx = Math.max(0, Math.abs((p === EAR ? Math.abs(x) : x) - a) - w * 0.4), d = Math.hypot(dx, (y - b) * 1.4); if (d < least) { least = d; best = p; } } if (this.face[THING]) { const [a, b] = this.view.spot(THING); if (Math.hypot(x - a, y - b) < 34) return THING; } return least > 48 ? HEAD : best; }
  private step(): void {
    const { s } = this, q = s.ctx.input.pointer; if (!this.on || s.covered) { this.drag = null; return; }
    if (s.dy) this.choose(this.at - s.dy); if (s.dx) this.turn(s.dx);
    if (q.pressed && Math.abs(q.x) < 250 && Math.abs(q.y - this.y) < 235) this.drag = { x: q.x, y: q.y, used: false, done: 0 }; const d = this.drag; if (!d) return;
    const go = q.x - d.x, n = Math.trunc(go / 64);
    if (Math.abs(go) > 22 && !d.used) { d.used = true; const p = this.under(d.x, d.y); if (p !== this.at) { this.at = p; this.draw(); } if (n === 0) { this.turn(Math.sign(go)); d.done = Math.sign(go); } }
    if (d.used && n && n !== d.done && Math.abs(n) > Math.abs(d.done)) { this.turn(Math.sign(n - d.done)); d.done = n; }
    if (!q.down) { if (!d.used) { const p = this.under(d.x, d.y); if (p === this.at) { const m = p === THING ? this.kinds : KINDS; this.put((this.face[p] + 1) % m); } else this.choose(p); } this.drag = null; }
  }
}
/** What a part is called. */
export const named = (s: Stage, p: number): string => s.pick(PART[p]);
export const TEXT = INK;

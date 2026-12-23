/**
 * The fitting: lays the garments, drawn on one dummy, on people of every build, and puts the layers together.
 * Pure arithmetic on pixels like cloth.ts; where the masks come from is up to the caller.
 */
import { HEIGHT, holeAt, MIDDLE, shapeOf, weave, WIDTH, type Cloth, type Cut, type Pixels, type Rgb, type Shape, type Trim } from './cloth';
import { BASE, FITS } from './fits';

export type Place = 'dress' | 'top' | 'bottom' | 'outer' | 'shoes' | 'hat' | 'neck';

/** What the fitting has to know about a garment. */
export interface Piece { place: Place; cut: Cut; sleeves?: boolean; back?: boolean; high?: boolean; slim?: boolean; loose?: boolean; /** Wide sleeves, which would hang out of a coat. */ full?: boolean; /** Lies over the arms as well. */ covers?: boolean }

export interface Worn { id: string; cloth: Cloth; trim: Trim | null }
export type Outfit = Partial<Record<Place, Worn>> & { untucked?: boolean };

const blank = (): Pixels => ({ width: WIDTH, height: HEIGHT, data: new Uint8ClampedArray(WIDTH * HEIGHT * 4) });

/** Moves the edges of a mask from the dummy's body to somebody else's. */
export function fitMask(mask: Pixels, who: string, piece: Piece): Pixels {
  const fit = FITS[who];
  if (!fit) return mask;
  const out = blank(), s = mask.data, o = out.data, arms = !!piece.sleeves;
  const from: number[] = [], to: number[] = [];
  const row = (y: number, x0: number, k: number) => { // around x0, k times as wide
    from.push(x0 - 100, x0 + 100); to.push(x0 - 100 * k, x0 + 100 * k);
  };
  for (let y = 0; y < HEIGHT; y++) {
    from.length = to.length = 0;
    let lift = 0;
    if (piece.place === 'hat') {
      row(y, MIDDLE + fit.headX, fit.head);
      lift = (fit.head - 1) * 60;
      for (let i = 0; i < 2; i++) from[i] -= fit.headX; // the dummy's head is in the middle
    } else if (y < 180) row(y, MIDDLE, y < 160 ? fit.neck : fit.neck + (1 - fit.neck) * (y - 160) / 20);
    else {
      const at = Math.min(BASE.length - 1.001, (y - 180) / 10), i = Math.floor(at), t = i === 41 ? 0 : at - i; // row 590 is the last with arms, 600 the first with legs
      const b = (e: number) => BASE[i][e] * (1 - t) + BASE[i + 1][e] * t, d = (e: number) => fit.rows[i][e] * (1 - t) + fit.rows[i + 1][e] * t;
      const add = (x: number, move: number) => {
        const n = from.length;
        if (n && x <= from[n - 1] + 1) return;
        from.push(x); to.push(n ? Math.max(to[n - 1] + 1, x + move) : x + move);
      };
      if (y >= 600) { add(b(0), d(0)); add(b(1), d(1)); add(b(4), d(4)); add(b(5), d(5)); }
      else {
        // Both sides from the arm inwards, so that where a stout body meets the arm, the arm keeps its width.
        const hole = holeAt(y);
        const side = (sign: 1 | -1, outer: number, inner: number, body: number, e: [number, number, number]): [number, number][] => {
          const all: [number, number][] = [], put = (x: number, move: number) => {
            const n = all.length;
            if (n && x <= all[n - 1][0] + 1) return;
            all.push([x, n ? Math.max(all[n - 1][1] + 1, x + move * sign) : x + move * sign]);
          };
          if (arms) { put(outer, d(e[0])); if (y > 350) put(Math.min(inner, hole - 4), d(e[1])); put(hole, d(e[2])); }
          put(body, d(e[2]));
          return all;
        };
        const m2 = 2 * MIDDLE;
        for (const [f, g] of side(1, b(0), b(1), b(2), [0, 1, 2])) { from.push(f); to.push(g); }
        for (const [f, g] of side(-1, m2 - b(5), m2 - b(4), m2 - b(3), [5, 4, 3]).reverse()) { from.push(m2 - f); to.push(m2 - g); }
      }
    }
    const sy = Math.round(y + lift);
    if (sy < 0 || sy >= HEIGHT) continue;
    // From each place on the person back to the place on the dummy.
    let k = 0;
    const n = from.length;
    for (let x = 0; x < WIDTH; x++) {
      while (k < n - 2 && x > to[k + 1]) k++;
      let sx: number;
      if (piece.place !== 'hat' && y >= 180 && x <= to[0]) sx = x - to[0] + from[0];
      else if (piece.place !== 'hat' && y >= 180 && x >= to[n - 1]) sx = x - to[n - 1] + from[n - 1];
      else sx = from[k] + (x - to[k]) * (from[k + 1] - from[k]) / (to[k + 1] - to[k]);
      if (sx < 0 || sx >= WIDTH - 1) continue;
      const p = Math.floor(sx), f = sx - p, a = (sy * WIDTH + p) * 4, a0 = s[a + 3], a1 = s[a + 7], j = (y * WIDTH + x) * 4;
      const cover = a0 * (1 - f) + a1 * f;
      if (cover < 1) continue;
      o[j] = o[j + 1] = o[j + 2] = (s[a] * a0 * (1 - f) + s[a + 4] * a1 * f) / cover;
      o[j + 3] = cover;
    }
  }
  return out;
}

export interface Rack {
  /** The mask of a garment as it was cut; '<id>-back' for the inside of an open coat. */
  mask(id: string): Pixels;
  piece(id: string): Piece;
  /** The picture of a person: only what is seen between clothes, so a look must be complete. */
  person(who: string): Pixels;
}

/** Everything one person tries on; keeps what was measured and woven, so that a change costs one layer only. */
export class Fitting {
  private shapes = new Map<string, Shape>();
  private woven = new Map<string, { key: string; picture: Pixels }>();
  private body: Pixels;
  private rack: Rack;
  readonly who: string;
  readonly out = blank();
  /** The bare person without the slivers that clothes would leave: what a hand is cut from. */
  skin = new Uint8ClampedArray(0);
  /** Which place each pixel of the picture belongs to, for pressing on a garment: index into PLACES, plus 1. */
  readonly owner = new Uint8Array(WIDTH * HEIGHT);

  constructor(rack: Rack, who: string) { this.rack = rack; this.who = who; this.body = rack.person(who); }

  private shape(id: string, piece: Piece): Shape {
    let s = this.shapes.get(id);
    if (!s) {
      // Large maps: keep the few that are likely to come back.
      if (this.shapes.size > 9) this.shapes.delete(this.shapes.keys().next().value as string);
      s = shapeOf(fitMask(this.rack.mask(id), this.who, piece), piece.cut, !!piece.sleeves);
    } else this.shapes.delete(id);
    this.shapes.set(id, s);
    return s;
  }
  private layer(slot: string, id: string, piece: Piece, cloth: Cloth, trim: Trim | null): Pixels {
    const key = id + JSON.stringify([cloth.stuff, typeof cloth.pattern === 'object' ? cloth.pattern.name : cloth.pattern, cloth.dyes, trim]);
    let w = this.woven.get(slot);
    if (!w) this.woven.set(slot, (w = { key: '', picture: blank() }));
    if (w.key !== key) { weave(this.shape(id, piece), cloth, trim, w.picture); w.key = key; }
    return w.picture;
  }

  /** Puts the whole picture together. */
  dress(outfit: Outfit): Pixels {
    const { out, owner, rack } = this, o = out.data, body = this.body;
    o.fill(0); owner.fill(0);
    type Lay = { picture: Pixels; data: Uint8ClampedArray; mark: number; shape: Shape; place: Place };
    const lays: Lay[] = [];
    const wear = (place: Place): Lay | null => {
      const w = outfit[place];
      if (!w) return null;
      const piece = rack.piece(w.id);
      const picture = this.layer(place, w.id, piece, w.cloth, w.trim);
      return { picture, data: picture.data, mark: PLACES.indexOf(place) + 1, shape: this.shape(w.id, piece), place };
    };
    const dress = wear('dress'), top = dress ? null : wear('top'), bottom = dress ? null : wear('bottom'), shoes = wear('shoes'), outer = wear('outer'), neck = wear('neck'), hat = wear('hat');
    const high = shoes && bottom && rack.piece(outfit.shoes!.id).high && rack.piece(outfit.bottom!.id).slim;
    if (shoes && !high) lays.push(shoes);
    const loose = top && (outfit.untucked || rack.piece(outfit.top!.id).loose);
    if (loose) { if (bottom) lays.push(bottom); if (high) lays.push(shoes!); lays.push(top!); }
    else { if (top) lays.push(top); if (bottom) lays.push(bottom); if (high) lays.push(shoes!); }
    if (dress) lays.push(dress);
    // A sleeve under a coat stays inside the coat.
    if (outer && (rack.piece(outfit.outer!.id).sleeves || rack.piece(outfit.outer!.id).covers)) for (const l of lays) if (l.place === 'top' || l.place === 'dress')
      l.data = within(l.data, outer.data, outer.shape, l.place === 'dress' ? 430 : 585, !!rack.piece(outfit[l.place]!.id).full);
    if (outer) lays.push(outer);
    if (neck) lays.push(neck);
    if (hat) lays.push(hat);

    // The inside of an open coat hangs behind the body.
    if (outer && rack.piece(outfit.outer!.id).back) {
      const w = outfit.outer!, dark = w.cloth.dyes[0].map((v) => v * 0.62) as unknown as Rgb;
      const id = w.id + '-back', piece = { ...rack.piece(w.id), sleeves: false };
      over(o, this.layer('back', id, piece, { stuff: 'cotton', pattern: 'plain', dyes: [dark, dark, dark] }, null).data);
      mark(owner, this.layer('back', id, piece, { stuff: 'cotton', pattern: 'plain', dyes: [dark, dark, dark] }, null).data, outer.mark);
    }

    // The person, without the narrow strips of skin that would look out beside a sleeve or a trouser leg.
    const cover = new Uint8Array(WIDTH * HEIGHT);
    for (const l of lays) if (l.place !== 'hat' && l.place !== 'neck') { const d = l.data; for (let i = 0, j = 3; i < cover.length; i++, j += 4) if (d[j] > cover[i]) cover[i] = d[j]; }
    const skin = new Uint8ClampedArray(body.data);
    for (let y = 150; y < HEIGHT; y++) {
      const strip = y < 185 ? 9 : y < 540 ? 26 : y < 600 ? 0 : 16, r = y * WIDTH;
      if (!strip) continue;
      for (let x = 1; x < WIDTH - 1; x++) {
        if (skin[(r + x) * 4 + 3] < 20 || cover[r + x] > 200) continue;
        let e = x;
        while (e < WIDTH - 1 && skin[(r + e) * 4 + 3] >= 20 && cover[r + e] <= 200) e++;
        const clothLeft = cover[r + x - 1] > 200, clothRight = cover[r + e] > 200;
        // Where a sleeve or a trouser leg ends, the bare arm or leg begins: that stays.
        let on = y > 1080;
        const below = Math.min(HEIGHT - 1, y + 24) * WIDTH;
        for (let q = Math.max(0, x - 24); !on && q < Math.min(WIDTH, e + 24); q += 2) on = cover[below + q] > 200;
        if (on && e - x < strip && (clothLeft !== clothRight || (clothLeft && y > 600 && y < 1080) || (clothLeft && y > 240 && y < 540 && Math.abs(x - MIDDLE) > 60))) for (let q = x; q < e; q++) skin[(r + q) * 4 + 3] = 0;
        x = e;
      }
    }
    if (shoes) for (let x = 0; x < WIDTH; x++) { // no toes below a sole
      let y = HEIGHT - 1;
      while (y > 1060 && cover[y * WIDTH + x] < 128) y--;
      if (y > 1060) for (y++; y < HEIGHT; y++) skin[(y * WIDTH + x) * 4 + 3] = 0;
    }
    if (hat) { // no hair above a hat
      const h = hat.picture.data;
      for (let x = hat.shape.box.x0; x <= hat.shape.box.x1; x++) {
        let y = hat.shape.box.y0;
        while (y < 300 && h[(y * WIDTH + x) * 4 + 3] < 128) y++;
        if (y < 300) for (let q = 0; q < y; q++) skin[(q * WIDTH + x) * 4 + 3] = 0;
      }
    }
    this.skin = skin;
    over(o, skin);
    for (const l of lays) {
      over(o, l.data);
      mark(owner, l.data, l.mark);
    }
    return out;
  }
}

export const PLACES: readonly Place[] = ['dress', 'top', 'bottom', 'outer', 'shoes', 'hat', 'neck'];

function over(o: Uint8ClampedArray, p: Uint8ClampedArray): void {
  for (let i = 0; i < o.length; i += 4) {
    const a = p[i + 3];
    if (!a) continue;
    if (a === 255 || !o[i + 3]) { o[i] = p[i]; o[i + 1] = p[i + 1]; o[i + 2] = p[i + 2]; o[i + 3] = a; continue; }
    const k = a / 255, b = (o[i + 3] / 255) * (1 - k), all = k + b;
    o[i] = (p[i] * k + o[i] * b) / all; o[i + 1] = (p[i + 1] * k + o[i + 1] * b) / all; o[i + 2] = (p[i + 2] * k + o[i + 2] * b) / all;
    o[i + 3] = all * 255;
  }
}
function mark(owner: Uint8Array, p: Uint8ClampedArray, n: number): void {
  for (let i = 0, j = 3; i < owner.length; i++, j += 4) if (p[j] > 128) owner[i] = n;
}
/** A sleeve under a coat stays inside the coat. */
function within(d: Uint8ClampedArray, coat: Uint8ClampedArray, shape: Shape, low: number, full: boolean): Uint8ClampedArray {
  const out = new Uint8ClampedArray(d);
  for (let y = shape.box.y0 + 8; y < Math.min(low + 40, HEIGHT); y++) {
    const r = y * WIDTH;
    let a = 0, b = WIDTH - 1;
    while (a < WIDTH && coat[(r + a) * 4 + 3] < 128) a++;
    while (b > a && coat[(r + b) * 4 + 3] < 128) b--;
    if (a >= b || (a > holeAt(y) + 12 && y > 480)) { // below the end of the sleeve
      if (full && y > 480 && y < 625) for (let x = 0; x < WIDTH; x++) if (Math.abs(x - MIDDLE) > 95) out[(r + x) * 4 + 3] = 0;
      continue;
    }
    for (let x = 0; x < WIDTH; x++) if (x < a + 1 || x > b - 1) out[(r + x) * 4 + 3] = 0;
    // Nor does it show in the gap between the coat and its sleeve.
    if (y > 250 && y < low) {
      for (let x = a; x < MIDDLE - 70 && x < holeAt(y) + 60; x++) if (coat[(r + x) * 4 + 3] < 128) out[(r + x) * 4 + 3] = 0;
      for (let x = b; x > MIDDLE + 70 && x > 2 * MIDDLE - holeAt(y) - 60; x--) if (coat[(r + x) * 4 + 3] < 128) out[(r + x) * 4 + 3] = 0;
    }
  }
  return out;
}

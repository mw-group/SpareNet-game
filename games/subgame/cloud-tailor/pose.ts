/**
 * Life for a dressed person: takes the finished picture apart into body, head and forearms, so that the head can lean,
 * the eyes can close for a moment and an arm can go up. Pure arithmetic on pixels, like cloth.ts and figure.ts.
 */
import { HEIGHT, MIDDLE, WIDTH, type Pixels } from './cloth';
import { BASE, FITS } from './fits';
import { PLACES, type Fitting } from './figure';

/** A part and the point it turns about, in pixels of the whole picture; that point is the middle of the part's own picture. */
export interface Part { picture: Pixels; x: number; y: number }
export interface Parts { body: Pixels; head: Part; /** The head with closed eyes. */ shut: Part; /** The picture's left and right forearm; null where clothes would not follow. */ arms: [Part, Part] | null }

/** Both eyes: x, y, x, y. Wen has them closed already. */
const EYES: Record<string, [number, number, number, number]> = {
  linnet: [289, 111.5, 332, 111], baltasar: [288, 97, 329, 97], imara: [286, 98, 331.5, 97.5], teo: [286.5, 101.5, 330.5, 101.5],
  halla: [288, 107.5, 334, 107.5], oskar: [290.5, 101, 332.5, 100.5], suzu: [288.5, 124, 335.5, 123.5], kofi: [287.5, 97.5, 331.5, 97],
  ren: [289.5, 113, 332, 110.5], priya: [286.5, 117.5, 330, 117.5], veshka: [287, 112, 334, 111.5],
};
/** Where the head leaves the body, and how softly. */
const NECK = 176, SOFT = 16;
/** Half the side of a forearm's picture. */
const REACH = 300;

const empty = (width: number, height: number): Pixels => ({ width, height, data: new Uint8ClampedArray(width * height * 4) });

function headOf(from: Uint8ClampedArray, owner: Uint8Array): Part {
  const high = NECK + SOFT, turn = NECK - 8, p = empty(WIDTH, turn * 2), neck = PLACES.indexOf('neck') + 1;
  for (let y = 0; y < high; y++) for (let x = 0; x < WIDTH; x++) {
    const n = y * WIDTH + x, i = n * 4;
    if (!from[i + 3] || owner[n] === neck) continue;
    const k = y < NECK ? 1 : 1 - (y - NECK) / SOFT;
    p.data[i] = from[i]; p.data[i + 1] = from[i + 1]; p.data[i + 2] = from[i + 2]; p.data[i + 3] = from[i + 3] * k;
  }
  return { picture: p, x: MIDDLE, y: turn };
}

/** Closes the eyes: the colour of the skin around them, and the line of the lashes. */
function close(p: Pixels, eyes: [number, number, number, number]): void {
  const d = p.data, src = new Uint8ClampedArray(d), rx = 12.5, ry = 6.4;
  for (let e = 0; e < 2; e++) {
    const cx = eyes[e * 2], cy = eyes[e * 2 + 1];
    for (let x = Math.ceil(cx - rx); x <= cx + rx; x++) {
      const u = (x - cx) / rx, h = ry * Math.sqrt(1 - u * u), y0 = cy - h, y1 = cy + h;
      const up = (Math.round(cy - ry - 1.5) * p.width + x) * 4, low = (Math.round(cy + ry + 2) * p.width + x) * 4;
      const lash = cy + 2.6 - u * u * 3.4;
      for (let y = Math.floor(y0); y <= y1 + 1; y++) {
        const i = (y * p.width + x) * 4, t = Math.max(0, Math.min(1, (y - y0) / (y1 - y0 + 0.01)));
        const edge = Math.max(0, Math.min(1, (h - Math.abs(y - cy)) * 0.7 + 0.5));
        const line = Math.max(0, 1 - Math.abs(y - lash) / 1.35) * 0.72 * Math.min(1, (1 - Math.abs(u)) * 5);
        for (let c = 0; c < 3; c++) {
          // The lid is a little rounder and lighter in its middle.
          const skin = (src[up + c] * (1 - t) * 0.45 + src[low + c] * (0.55 + 0.45 * t)) * (0.95 + 0.06 * (1 - Math.abs(t - 0.4)));
          d[i + c] = src[i + c] * (1 - edge) + skin * edge * (1 - line) + skin * 0.22 * line * edge;
        }
      }
    }
  }
}

export function partsOf(f: Fitting, arms: boolean): Parts {
  const { out, owner, who } = f, o = out.data;
  const head = headOf(o, owner);
  const shut: Part = { ...head, picture: { ...head.picture, data: new Uint8ClampedArray(head.picture.data) } };
  const eyes = EYES[who], hat = PLACES.indexOf('hat') + 1;
  // What a hat covers stays covered.
  if (eyes && owner[Math.round(eyes[1]) * WIDTH + Math.round(eyes[0])] !== hat) close(shut.picture, eyes);
  const body: Pixels = { width: WIDTH, height: HEIGHT, data: new Uint8ClampedArray(o) };
  const neck = PLACES.indexOf('neck') + 1;
  for (let y = 0; y < NECK; y++) for (let x = 0; x < WIDTH; x++) if (owner[y * WIDTH + x] !== neck) body.data[(y * WIDTH + x) * 4 + 3] = 0;
  return { body, head, shut, arms: arms ? [forearm(f, body, -1), forearm(f, body, 1)] : null };
}

/** Cuts one forearm out of the body. */
function forearm(f: Fitting, body: Pixels, side: -1 | 1): Part {
  const { out, owner, skin } = f, fit = FITS[f.who].rows, d = out.data;
  const edge = (y: number, right: number, left: number): number => {
    const at = Math.max(0, Math.min(40.99, (y - 180) / 10)), i = Math.floor(at), t = at - i, e = side > 0 ? right : left;
    return (BASE[i][e] + fit[i][e]) * (1 - t) + (BASE[i + 1][e] + fit[i + 1][e]) * t;
  };
  const inner = (y: number) => edge(y, 4, 1), outer = (y: number) => edge(y, 5, 0), trunk = (y: number) => edge(y, 3, 2);
  // The bone from the elbow to the wrist.
  const ey = 424, wy = 585, ex0 = (inner(ey) + outer(ey)) / 2, wx = (inner(wy) + outer(wy)) / 2;
  const len = Math.hypot(wx - ex0, wy - ey), dx = (wx - ex0) / len, dy = (wy - ey) / len;
  // Across the bone: how far the sleeve reaches on both sides.
  const solid = (x: number, y: number) => { const X = Math.round(x), Y = Math.round(y); return X >= 0 && X < WIDTH && d[(Y * WIDTH + X) * 4 + 3] > 128; };
  const free = (x: number, y: number) => side * (x - (trunk(y) + inner(y)) / 2) > 0;
  const ax = dy * side, ay = -dx * side; // outwards
  let a = 0, b = 0;
  while (a < 60 && solid(ex0 + ax * (a + 1), ey + ay * (a + 1))) a++;
  while (b < 60 && solid(ex0 - ax * (b + 1), ey - ay * (b + 1)) && free(ex0 - ax * (b + 1), ey - ay * (b + 1))) b++;
  const ex = ex0 + ax * (a - b) / 2, eY = ey + ay * (a - b) / 2, r = (a + b) / 2 + 0.5;
  const bottom = PLACES.indexOf('bottom') + 1, scarf = PLACES.indexOf('neck') + 1;
  // Where the sleeve begins in each row, seen from the body: beyond the gap, or, where a wide skirt has none, beyond the skirt.
  const start: number[] = [];
  for (let y = 0; y < HEIGHT; y++) {
    const q = Math.min(y, 589), from = Math.round(trunk(q)) - side * 6, mid = (trunk(q) + inner(q)) / 2;
    let x = from;
    while (x > 0 && x < WIDTH - 1 && owner[y * WIDTH + x] && d[(y * WIDTH + x) * 4 + 3] > 128) x += side;
    const end = side * (x - outer(q)), gap = side * (x - mid);
    start.push(y < 440 ? mid : end > -14 && y < 589 ? mid : gap > 0 ? x + side : mid);
  }
  const size = REACH * 2, part = empty(size, size), cx = Math.round(ex), cy = Math.round(eY);
  for (let y = Math.max(0, cy - REACH); y < Math.min(HEIGHT, cy + REACH); y++) for (let x = Math.max(0, cx - REACH); x < Math.min(WIDTH, cx + REACH); x++) {
    const px = x - ex, py = y - eY, t = px * dx + py * dy, round = r + 0.5 - Math.hypot(px, py);
    if (t < -r || (t < 0 && round <= 0)) continue;
    const n = y * WIDTH + x, i = n * 4, j = ((y - cy + REACH) * size + x - cx + REACH) * 4;
    // Nothing of the arm stays behind; the soft rim of a skirt does.
    if (!owner[n] && t > 0 && round < 0 && side * (x - inner(Math.min(y, 589))) > -10 && !(owner[n - side] || owner[n - 2 * side]) && !(owner[n - WIDTH] || owner[n + WIDTH])) body.data[i + 3] = 0;
    const past = Math.abs(px * dy - py * dx), sleeve = owner[n] > 0 && owner[n] !== bottom && owner[n] !== scarf && side * (x - start[y]) >= 0;
    if (y > wy - 14) { // a bare hand, also where a wide skirt lies over it
      const from = y > 589 ? inner(589) + side * (y - 589) * 0.1 : inner(y);
      if (sleeve && t < len + 40) { for (let c = 0; c < 4; c++) part.data[j + c] = d[i + c]; body.data[i + 3] = 0; }
      else if (side * (x - from) > -16 && past < 100 && skin[i + 3]) { for (let c = 0; c < 4; c++) part.data[j + c] = skin[i + c]; if (!owner[n]) body.data[i + 3] = 0; }
      continue;
    }
    if (!d[i + 3] || (owner[n] ? !sleeve : !free(x, y)) || past > r + 40) continue;
    const k = t < 0 ? Math.min(1, round) : 1;
    for (let c = 0; c < 3; c++) part.data[j + c] = d[i + c];
    part.data[j + 3] = d[i + 3] * k;
    if (round < 1) body.data[i + 3] *= t > 0 ? Math.max(0, round) : 1;
  }
  return { picture: part, x: cx, y: cy };
}

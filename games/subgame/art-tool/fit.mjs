// Turns an original of any size into the exact picture a game needs, and refuses originals that
// cannot be used. Every function returns { img, notes }, or throws a Reject with the reason.
import { blank, paste, resample } from './png.mjs';

export class Reject extends Error {}

const SEEN = 24; // alpha above this counts as part of the picture
const HAZE = 20; // alpha up to this is background that was not removed completely
const MARGIN = 2;

/** Bounding box of what is visible inside the given area. Lines with a single stray pixel are ignored. */
export function bounds(img, area = { x: 0, y: 0, w: img.w, h: img.h }, seen = SEEN) {
  const cols = new Uint32Array(area.w), rows = new Uint32Array(area.h);
  for (let y = 0; y < area.h; y++) for (let x = 0; x < area.w; x++) if (img.data[((area.y + y) * img.w + area.x + x) * 4 + 3] > seen) { cols[x]++; rows[y]++; }
  const edge = (list) => [list.findIndex((n) => n > 1), list.findLastIndex((n) => n > 1)];
  const [x0, x1] = edge(cols), [y0, y1] = edge(rows);
  return x0 < 0 || y0 < 0 ? null : { x: area.x + x0, y: area.y + y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

/** Rejects a picture that should be cut out but has a background, painted or real. */
function checkCutOut(img, item) {
  let clear = 0;
  for (let i = 3; i < img.data.length; i += 4) if (img.data[i] <= 8) clear++;
  const share = clear / (img.w * img.h);
  if (share < 0.03) throw new Reject(`背景不透明（透明部分只有 ${(share * 100).toFixed(1)}%）`);
  const n = Math.max(2, Math.round(Math.min(img.w, img.h) * 0.01));
  const corners = [[0, 0], [img.w - n, 0]];
  // A bust or a row of hills may fill the lower corners.
  if (item.align !== 'bottom' && !item.tile) corners.push([0, img.h - n], [img.w - n, img.h - n]);
  for (const [cx, cy] of corners) {
    let sum = 0;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) sum += img.data[((cy + y) * img.w + cx + x) * 4 + 3];
    if (sum / (n * n) > 12) throw new Reject('角落不透明，背景没有去干净');
  }
}

const soft = (scale) => (scale > 1.3 ? [`原图偏小，放大了 ${scale.toFixed(1)} 倍，会发虚`] : []);

/**
 * The finished picture. Games show it at `item.size`; the file itself holds up to `item.density` times
 * as many pixels in each direction, so it stays sharp on phones, but never more than the original has.
 */
export function fit(img, item, twin = null) {
  if (item.transparent && !item.maxAlpha) img = clearHaze(img);
  const most = item.density ?? 1;
  let made = fitAt(img, item, twin, most);
  // A sheet keeps the full factor: the game cuts it by a fixed cell size.
  if (made.scale > 1 && most > 1 && !item.sheet) made = fitAt(img, item, twin, Math.max(1, most / made.scale));
  return { img: made.img, notes: [...made.notes, ...soft(made.scale)] };
}

/** Originals often have a barely visible haze over the empty part. It goes; what is above it stays as it was, without a step. */
function clearHaze(img) {
  const data = new Uint8Array(img.data);
  for (let i = 3; i < data.length; i += 4) if (data[i] < 2 * HAZE) data[i] = Math.max(0, 2 * (data[i] - HAZE));
  return { ...img, data };
}

const times = ([w, h], k) => [Math.round(w * k), Math.round(h * k)];

function fitAt(img, plain, twin, k) {
  const item = { ...plain, size: times(plain.size ?? [0, 0], k), margin: Math.round(MARGIN * k) };
  if (plain.sheet) item.sheet = { ...plain.sheet, cell: times(plain.sheet.cell, k), baseline: Math.round((plain.sheet.baseline ?? 4) * k) };
  const [W, H] = item.size;
  if (item.white) return fitWhite(img, item);
  if (item.wrap) return fitWrap(img, W, H);
  if (item.transparent) checkCutOut(img, item);
  else {
    let holes = 0;
    for (let i = 3; i < img.data.length; i += 4) if (img.data[i] < 250) holes++;
    if (holes > img.w * img.h * 0.002) throw new Reject('应该是不透明的背景图，但是有透明的地方');
    const scale = Math.max(W / img.w, H / img.h), w = W / scale, h = H / scale;
    return { img: resample(img, { x: (img.w - w) / 2, y: (img.h - h) / 2, w, h }, W, H, true), notes: [], scale };
  }
  if (item.sheet) return fitSheet(img, item);

  const own = bounds(img);
  if (!own) throw new Reject('图是空的');
  if (item.tile) return fitTile(img, own, item);
  if (item.skin) return fitSkin(img, own, item, k);
  if (item.core) return fitGlow(img, item);
  if (item.hub) return fitHub(img, own, item);
  const notes = [];
  let box = own;
  if (twin) {
    // Two versions of one thing must sit in the same place, so the second uses the first one's box.
    if (twin.w !== img.w || twin.h !== img.h) notes.push(`和 ${item.twin} 的原图尺寸不同，位置可能对不齐`);
    else box = bounds(twin) ?? own;
    const off = Math.max(Math.abs(own.x - box.x), Math.abs(own.y - box.y), Math.abs(own.x + own.w - box.x - box.w), Math.abs(own.y + own.h - box.y - box.h)) / Math.max(box.w, box.h);
    if (off > 0.06) notes.push(`和 ${item.twin} 的轮廓差 ${Math.round(off * 100)}%，换图时会跳动`);
  }
  if (item.hole) {
    const x = Math.round(box.x + box.w / 2), y = Math.round(box.y + box.h / 2);
    if (img.data[(y * img.w + x) * 4 + 3] > SEEN) throw new Reject('中间应该是空的，但是有东西');
  }
  if (item.fill) {
    // The game relies on every edge of this one, so it is stretched a little rather than left short.
    const off = (box.w / box.h) / (W / H);
    if (off > 1.2 || off < 1 / 1.2) throw new Reject(`长宽比不对：原图 ${(box.w / box.h).toFixed(2)}，清单要 ${(W / H).toFixed(2)}`);
    return { img: resample(img, box, W, H), notes, scale: Math.max(W / box.w, H / box.h) };
  }
  const margin = item.align === 'top' ? 0 : item.margin, scale = Math.min((W - margin * 2) / box.w, (H - margin * 2) / box.h);
  const w = Math.max(1, Math.round(box.w * scale)), h = Math.max(1, Math.round(box.h * scale)), out = blank(W, H);
  const y = item.align === 'bottom' ? H - h : item.align === 'top' ? 0 : Math.round((H - h) / 2);
  paste(out, resample(img, box, w, h), Math.round((W - w) / 2), y);
  const fill = Math.max(w / W, h / H), thin = Math.min(w / W, h / H);
  if (fill > 0 && thin < 0.35 && !item.thin) notes.push('长宽比和清单差得多，画面里会显得小');
  if (item.maxAlpha) notes.push(...thinOut(out, item.maxAlpha));
  return { img: out, notes, scale };
}

/** A solid disc with a halo: the disc gets its share of the width, the halo fades out before the edge. */
function fitGlow(img, item) {
  const [W, H] = item.size, disc = bounds(img, undefined, 230);
  if (!disc || Math.abs(disc.w / disc.h - 1) > 0.1) throw new Reject('找不到完整的圆');
  const w = disc.w / item.core, h = (w * H) / W;
  const out = resample(img, { x: disc.x + disc.w / 2 - w / 2, y: disc.y + disc.h / 2 - h / 2, w, h }, W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const far = Math.hypot((x + 0.5) / W - 0.5, (y + 0.5) / H - 0.5) * 2, k = Math.min(1, Math.max(0, (1 - far) / 0.35)), o = (y * W + x) * 4 + 3;
    out.data[o] = Math.round(out.data[o] * k);
  }
  return { img: out, notes: [], scale: W / w };
}

/** Something round with a part that sticks out at the top. It turns in the game, so the round part's middle goes to the middle. */
function fitHub(img, box, item) {
  const [W, H] = item.size, up = box.h - box.w / 2; // from the middle of the round part to the highest point
  if (up < box.w * 0.45 || up > box.w * 0.8) throw new Reject('圆的部分和伸出的部分比例不对，找不到转动中心');
  const scale = Math.min((W / 2 - item.margin) / (box.w / 2), (H / 2 - item.margin) / Math.max(up, box.w / 2));
  const w = Math.max(1, Math.round(box.w * scale)), h = Math.max(1, Math.round(box.h * scale)), out = blank(W, H);
  paste(out, resample(img, box, w, h), Math.round((W - w) / 2), Math.round(H / 2 - up * scale));
  return { img: out, notes: ['转动中心按花瓣的圆算出来，要看一眼'], scale };
}

/** Makes something that lies on top of other things see-through, however solid it was drawn. */
function thinOut(img, share) {
  const cap = Math.floor(share * 255);
  let top = 0;
  for (let i = 3; i < img.data.length; i += 4) top = Math.max(top, img.data[i]);
  if (top <= cap) return [];
  // Everything is scaled alike, so differences between clear and cloudy parts remain.
  for (let i = 3; i < img.data.length; i += 4) img.data[i] = Math.floor((img.data[i] * cap) / top);
  return [`透明度由程序压到最多 ${Math.round(share * 100)}%`];
}

/**
 * A skin for buttons, panels and bars. The game keeps the four corners and stretches what lies between them;
 * `item.skin` is how wide the kept edges are: [left, top, right, bottom], in the pixels it is shown at.
 * The left half is mirrored to the right, so all corners match, unless `item.uneven` is set.
 */
function fitSkin(img, box, item, k) {
  const [W, H] = item.size, [left, top, right, bottom] = item.skin.map((n) => Math.round(n * k));
  if (left + right >= W || top + bottom >= H) throw new Reject('清单写错：保留的边比整张图还宽');
  // The original is scaled evenly until its height fits. Left and right edge keep that shape, only the middle takes up the difference in width.
  const scale = H / box.h, a = left / scale, b = right / scale, inner = W - left - right;
  if (box.w - a - b < box.w * 0.08) throw new Reject(`长宽比不对：原图 ${(box.w / box.h).toFixed(2)}，清单要 ${(W / H).toFixed(2)}`);
  const out = blank(W, H), notes = [];
  paste(out, resample(img, { x: box.x, y: box.y, w: a, h: box.h }, left, H), 0, 0);
  paste(out, resample(img, { x: box.x + a, y: box.y, w: box.w - a - b, h: box.h }, inner, H), left, 0);
  paste(out, resample(img, { x: box.x + box.w - b, y: box.y, w: b, h: box.h }, right, H), W - right, 0);
  if (!item.uneven) for (let y = 0; y < H; y++) for (let x = 0; x < W >> 1; x++) { const a = (y * W + x) * 4; out.data.set(out.data.subarray(a, a + 4), (y * W + W - 1 - x) * 4); }
  // Anything with a shape of its own between the corners would be pulled long.
  const rough = (from, to, at) => { let sum = 0, n = 0; for (let i = from + 1; i < to; i++) for (let c = 0; c < 4; c++) { sum += Math.abs(out.data[at(i) + c] - out.data[at(i - 1) + c]); n++; } return n ? sum / n : 0; };
  let across = 0, down = 0;
  for (let y = 0; y < H; y++) across = Math.max(across, rough(left, W - right, (x) => (y * W + x) * 4));
  for (let x = 0; x < W; x++) down = Math.max(down, rough(top, H - bottom, (y) => (y * W + x) * 4));
  if (across > 6) notes.push('中间横向有花纹，拉宽后会变形，要看一眼');
  if (down > 6) notes.push('中间竖向有花纹，拉高后会变形，要看一眼');
  if (img.data[((box.y + (box.h >> 1)) * img.w + box.x + (box.w >> 1)) * 4 + 3] < 200 && !item.hollow) throw new Reject('中间是空的，做不了底板');
  return { img: out, notes: [`四边保留 ${item.skin.join('、')}`, ...notes], scale };
}

/** A particle or a mark that the game tints: brightness becomes opacity and every pixel turns white. A black background is as good as none. */
function fitWhite(img, item) {
  const [W, H] = item.size, data = new Uint8Array(img.data);
  for (let i = 0; i < data.length; i += 4) {
    const light = Math.max(data[i], data[i + 1], data[i + 2]) * (data[i + 3] / 255);
    data[i] = data[i + 1] = data[i + 2] = 255;
    data[i + 3] = Math.max(0, Math.min(255, Math.round((light - 14) * 1.08)));
  }
  const pic = { ...img, data }, box = bounds(pic);
  if (!box) throw new Reject('图是空的');
  if (box.w > img.w * 0.995 && box.h > img.h * 0.995) throw new Reject('整张都是亮的，没有分出图案');
  const scale = Math.min((W - item.margin * 2) / box.w, (H - item.margin * 2) / box.h), w = Math.max(1, Math.round(box.w * scale)), h = Math.max(1, Math.round(box.h * scale)), out = blank(W, H);
  paste(out, resample(pic, box, w, h), Math.round((W - w) / 2), Math.round((H - h) / 2));
  for (let i = 0; i < out.data.length; i += 4) out.data[i] = out.data[i + 1] = out.data[i + 2] = 255;
  return { img: out, notes: ['白色，颜色由游戏上'], scale };
}

/** Ground that repeats in both directions: large light and dark areas are evened out, then opposite edges are blended. */
function fitWrap(img, W, H) {
  const over = Math.round(Math.min(W, H) * 0.14), scale = Math.max((W + over) / img.w, (H + over) / img.h), w = (W + over) / scale, h = (H + over) / scale;
  const big = resample(img, { x: (img.w - w) / 2, y: (img.h - h) / 2, w, h }, W + over, H + over, true), bw = big.w, bh = big.h;
  const N = 6, mean = [0, 0, 0], grid = Array.from({ length: N * N }, () => [0, 0, 0, 0]);
  for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) { const g = grid[Math.floor((y * N) / bh) * N + Math.floor((x * N) / bw)], a = (y * bw + x) * 4; for (let c = 0; c < 3; c++) { g[c] += big.data[a + c]; mean[c] += big.data[a + c]; } g[3]++; }
  for (let c = 0; c < 3; c++) mean[c] /= bw * bh;
  const at = (x, y, c) => { const g = grid[Math.max(0, Math.min(N - 1, y)) * N + Math.max(0, Math.min(N - 1, x))]; return g[c] / g[3]; };
  const flat = new Float32Array(bw * bh * 3);
  for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) {
    const gx = ((x + 0.5) * N) / bw - 0.5, gy = ((y + 0.5) * N) / bh - 0.5, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy;
    for (let c = 0; c < 3; c++) { const low = (at(ix, iy, c) * (1 - fx) + at(ix + 1, iy, c) * fx) * (1 - fy) + (at(ix, iy + 1, c) * (1 - fx) + at(ix + 1, iy + 1, c) * fx) * fy; flat[(y * bw + x) * 3 + c] = big.data[(y * bw + x) * 4 + c] - (low - mean[c]) * 0.85; }
  }
  const out = blank(W, H), ease = (v) => v * v * (3 - 2 * v);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const tx = x < over ? ease(x / over) : 1, ty = y < over ? ease(y / over) : 1, o = (y * W + x) * 4;
    for (let c = 0; c < 3; c++) {
      const p = (px, py) => flat[(py * bw + px) * 3 + c];
      const row = (py) => p(x, py) * tx + (tx < 1 ? p(x + W, py) * (1 - tx) : 0);
      out.data[o + c] = Math.max(0, Math.min(255, Math.round(row(y) * ty + (ty < 1 ? row(y + H) * (1 - ty) : 0))));
    }
    out.data[o + 3] = 255;
  }
  return { img: out, notes: ['上下左右都能接上，接缝是程序混合的，要看一眼'], scale };
}

/** A strip that repeats sideways: the part past the right end is blended into the left end. */
function fitTile(img, box, item) {
  const [W, H] = item.size, over = Math.round(W * 0.08), scale = (W + over) / box.w, h = Math.max(1, Math.round(box.h * scale));
  const strip = blank(W + over, H);
  paste(strip, resample(img, box, W + over, h), 0, h > H ? 0 : H - h);
  const out = blank(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const o = (y * W + x) * 4, a = (y * strip.w + x) * 4;
    if (x >= over) { out.data.set(strip.data.subarray(a, a + 4), o); continue; }
    const b = a + W * 4, t = x / over, pa = strip.data[a + 3] * t, pb = strip.data[b + 3] * (1 - t), sum = pa + pb;
    for (let c = 0; c < 3; c++) out.data[o + c] = sum ? Math.round((strip.data[a + c] * pa + strip.data[b + c] * pb) / sum) : 0;
    out.data[o + 3] = Math.round(sum);
  }
  const notes = ['左右接缝是程序混合的，要看一眼'];
  if (h < H * 0.6) notes.push(`内容只有 ${h} 像素高，清单要 ${H}`);
  return { img: out, notes, scale };
}

/** Splits a line of occupied/empty counts into exactly `n` groups, or returns null. */
function groups(counts, n) {
  const runs = [];
  for (let i = 0; i < counts.length; i++) if (counts[i] > 1) { const last = runs.at(-1); if (last && last[1] === i - 1) last[1] = i; else runs.push([i, i]); }
  // Loose bits (a lantern on a stick, a drop of sweat) join their nearest neighbour first.
  while (runs.length > n) {
    let at = 0;
    for (let i = 1; i < runs.length - 1; i++) if (runs[i + 1][0] - runs[i][1] < runs[at + 1][0] - runs[at][1]) at = i;
    runs.splice(at, 2, [runs[at][0], runs[at + 1][1]]);
  }
  return runs.length === n ? runs : null;
}

/** Every pose is painted anew, so standing on its lowest pixel makes the head jump. This moves the frames of one
 * movement until head and trunk cover those of the first, then all together until the lowest foot is on the floor.
 * Returns how much smaller they must be to fit into their cells, 1 when they do. */
function steady(set, [from, to], cw, floor, margin) {
  const group = set.slice(from, to + 1), first = group[0], deep = Math.round(first.pic.h * 0.5), at = (p, x, y, c) => (x < 0 || y < 0 || x >= p.w || y >= p.h ? 0 : (p.data[(y * p.w + x) * 4 + c] * (c < 3 ? p.data[(y * p.w + x) * 4 + 3] : 255)) / 255);
  for (const f of group.slice(1)) {
    const off = (dx, dy) => {
      let sum = 0;
      for (let y = 0; y < deep; y += 2) for (let x = 0; x < first.pic.w; x += 2) for (let c = 0; c < 4; c++) sum += Math.abs(at(first.pic, x, y, c) - at(f.pic, x - dx, y - dy, c));
      return sum;
    };
    // The search starts where both heads have the same top, and gets finer.
    const wide = Math.ceil(first.pic.w * 0.3);
    let best = [Infinity, 0, 0];
    for (const [step, reach] of [[4, wide], [1, 4]]) {
      const [, cx, cy] = best;
      for (let dy = cy - (step > 1 ? 12 : reach); dy <= cy + (step > 1 ? 12 : reach); dy += step) for (let dx = cx - reach; dx <= cx + reach; dx += step) { const e = off(dx, dy); if (e < best[0]) best = [e, dx, dy]; }
    }
    f.x = first.x + best[1]; f.y = first.y + best[2];
  }
  const left = Math.min(...group.map((f) => f.x)), right = Math.max(...group.map((f) => f.x + f.pic.w)), top = Math.min(...group.map((f) => f.y)), low = Math.max(...group.map((f) => f.y + f.pic.h));
  const sx = Math.round((cw - left - right) / 2), sy = floor - low;
  for (const f of group) { f.x += sx; f.y += sy; }
  return Math.min(1, (cw - margin * 2) / (right - left), (floor - margin) / (low - top));
}

/** Gives every frame of a movement the upper body of its first frame, down to `share` of the height; only the legs still differ. */
function oneTrunk(set, [from, to], share) {
  const first = set[from], cut = Math.round(first.pic.h * share), soft = Math.max(2, Math.round(first.pic.h * 0.04));
  for (const f of set.slice(from + 1, to + 1)) {
    const x0 = Math.min(first.x, f.x), y0 = Math.min(first.y, f.y), w = Math.max(first.x + first.pic.w, f.x + f.pic.w) - x0, h = Math.max(first.y + first.pic.h, f.y + f.pic.h) - y0, made = blank(w, h);
    const at = (q, x, y) => { x -= q.x; y -= q.y; return x < 0 || y < 0 || x >= q.pic.w || y >= q.pic.h ? [0, 0, 0, 0] : q.pic.data.subarray((y * q.pic.w + x) * 4, (y * q.pic.w + x) * 4 + 4); };
    for (let y = 0; y < h; y++) {
      const t = Math.min(1, Math.max(0, (y0 + y - first.y - cut) / soft + 0.5)); // 0 trunk of the first, 1 own legs
      for (let x = 0; x < w; x++) {
        const a = at(first, x0 + x, y0 + y), b = at(f, x0 + x, y0 + y), pa = a[3] * (1 - t), pb = b[3] * t, sum = pa + pb, o = (y * w + x) * 4;
        for (let c = 0; c < 3; c++) made.data[o + c] = sum ? Math.round((a[c] * pa + b[c] * pb) / sum) : 0;
        made.data[o + 3] = Math.round(sum);
      }
    }
    const box = bounds(made);
    f.pic = blank(box.w, box.h); f.x = x0 + box.x; f.y = y0 + box.y;
    for (let y = 0; y < box.h; y++) { const from = ((box.y + y) * w + box.x) * 4; f.pic.data.set(made.data.subarray(from, from + box.w * 4), y * box.w * 4); }
  }
}

/** How far the top of the head moves from each frame to the next, the last one back to the first. */
function headWay(set, [from, to]) {
  const tops = set.slice(from, to + 1).map((f) => {
    // The middle of the highest part, a tenth of the height.
    let sum = 0, n = 0;
    for (let y = 0; y < f.pic.h * 0.1; y++) for (let x = 0; x < f.pic.w; x++) if (f.pic.data[(y * f.pic.w + x) * 4 + 3] > 128) { sum += x; n++; }
    return [f.x + sum / Math.max(1, n), f.y];
  });
  return tops.map((p, i) => { const q = tops[(i + 1) % tops.length]; return Math.hypot(q[0] - p[0], q[1] - p[1]); });
}

function fitSheet(img, item) {
  const { cols, rows, cell: [cw, ch], baseline, align = 'feet' } = item.sheet;
  const occupied = (length, other, at) => { const list = new Uint32Array(length); for (let i = 0; i < length; i++) for (let k = other[0]; k <= other[1]; k++) if (img.data[at(i, k) * 4 + 3] > SEEN) list[i]++; return list; };
  // A group must also lie where the grid says, otherwise frames were joined or left out.
  const inPlace = (list, size, n) => list.every(([a, b], i) => Math.abs((a + b + 1) / 2 / (size / n) - (i + 0.5)) < 0.42);
  const lines = groups(occupied(img.h, [0, img.w - 1], (y, x) => y * img.w + x), rows);
  if (!lines) throw new Reject(`动作表应该有 ${rows} 行，行与行之间没有分开`);
  if (!inPlace(lines, img.h, rows)) throw new Reject('动作表的行没有排在格子里');
  const frames = lines.flatMap((line, r) => {
    const list = groups(occupied(img.w, line, (x, y) => y * img.w + x), cols);
    if (!list) throw new Reject(`动作表第 ${r + 1} 行分不出 ${cols} 格（格子少了，或者连在一起）`);
    if (!inPlace(list, img.w, cols)) throw new Reject(`动作表第 ${r + 1} 行的格子没有排齐`);
    return list.map(([a, b]) => ({ line, box: bounds(img, { x: a, y: line[0], w: b - a + 1, h: line[1] - line[0] + 1 }) }));
  });
  if (frames.some((f) => !f.box)) throw new Reject('动作表里有空格子');

  // One scale for all frames, so the character never changes size.
  const tall = Math.max(...frames.map((f) => (align === 'line' ? f.line[1] - f.line[0] + 1 : f.box.h))), broad = Math.max(...frames.map((f) => f.box.w));
  let scale = Math.min((cw - item.margin * 2) / broad, (ch - baseline - item.margin) / tall);
  const out = blank(cw * cols, ch * rows), notes = [], small = [];
  const place = () => frames.map(({ box, line }) => {
    const w = Math.max(1, Math.round(box.w * scale)), h = Math.max(1, Math.round(box.h * scale));
    const floor = ch - baseline - (align === 'line' ? Math.round((line[1] + 1 - box.y - box.h) * scale) : 0);
    return { pic: resample(img, box, w, h), x: Math.round((cw - w) / 2), y: floor - h };
  });
  const ranges = item.sheet.steady ?? [], before = ranges.map((r) => headWay(place(), r));
  const lineUp = (set) => Math.min(1, ...ranges.map((r) => steady(set, r, cw, ch - baseline, item.margin)));
  let set = place();
  const fits = lineUp(set);
  // Lined up they may need more room. Everything shrinks alike, so the character keeps one size.
  if (fits < 1) { scale *= fits; set = place(); lineUp(set); }
  ranges.forEach((range, n) => {
    if (item.sheet.trunk) oneTrunk(set, range, item.sheet.trunk);
    const after = headWay(set, range), k = item.density ?? 1, text = (way) => way.map((v) => (v / k).toFixed(1)).join('、');
    notes.push(`第 ${range[0] + 1} 到 ${range[1] + 1} 格按头和身体对齐。头顶每格移动（显示像素）：原来 ${text(before[n])}；现在 ${text(after)}`);
    if (Math.max(...after) > 1.5 * k) notes.push('头还在跳，这几格不适合连着播放，要看一眼');
    const up = set.slice(range[0], range[1] + 1).map((f, i) => [range[0] + i + 1, (ch - baseline - f.y - f.pic.h) / k]).filter(([, v]) => v > 3);
    if (up.length) notes.push('脚离地：' + up.map(([n, v]) => `第 ${n} 格 ${v.toFixed(0)}`).join('、') + '（显示像素），离地多的格不要用在走路里');
  });
  frames.forEach((_, i) => {
    const { pic, x, y } = set[i], { w, h } = pic;
    paste(out, pic, (i % cols) * cw + x, Math.floor(i / cols) * ch + y);
    const mini = resample(pic, { x: 0, y: 0, w, h }, 16, 16);
    for (let k = 0; k < small.length; k++) {
      let diff = 0;
      for (let p = 0; p < 1024; p++) diff += Math.abs(mini.data[p] - small[k][p]);
      if (diff / 1024 < 1.2) notes.push(`第 ${k + 1} 格和第 ${i + 1} 格几乎一样`);
    }
    small.push(mini.data);
  });
  const areas = frames.map((f) => f.box.w * f.box.h).sort((a, b) => a - b), middle = areas[areas.length >> 1];
  if (areas[0] < middle * 0.4 || areas.at(-1) > middle * 2.2) notes.push('各格大小差得多，角色大小可能不一致，要看一眼');
  return { img: out, notes, scale };
}

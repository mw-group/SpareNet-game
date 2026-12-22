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
  const scale = Math.min((cw - item.margin * 2) / broad, (ch - baseline - item.margin) / tall);
  const out = blank(cw * cols, ch * rows), notes = [], small = [];
  frames.forEach(({ box, line }, i) => {
    const w = Math.max(1, Math.round(box.w * scale)), h = Math.max(1, Math.round(box.h * scale)), pic = resample(img, box, w, h);
    const floor = ch - baseline - (align === 'line' ? Math.round((line[1] + 1 - box.y - box.h) * scale) : 0);
    paste(out, pic, (i % cols) * cw + Math.round((cw - w) / 2), Math.floor(i / cols) * ch + floor - h);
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

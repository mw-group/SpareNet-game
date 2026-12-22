// PNG reading and writing plus resampling, in plain Node. Images are { w, h, data }, RGBA, 8 bit.
import { deflateSync, inflateSync } from 'node:zlib';

const SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

const CRC = new Int32Array(256).map((_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? (n >>> 1) ^ 0xedb88320 : n >>> 1;
  return n;
});
function crc32(buf) {
  let c = -1;
  for (let i = 0; i < buf.length; i++) c = CRC[(c ^ buf[i]) & 255] ^ (c >>> 8);
  return (c ^ -1) >>> 0;
}

const paeth = (a, b, c) => {
  const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
};

export function readPng(buf) {
  if (buf.length < 45 || !buf.subarray(0, 8).equals(SIGNATURE)) throw new Error('not a PNG file');
  let at = 8, head = null, palette = null, trns = null, ended = false;
  const idat = [];
  while (at + 12 <= buf.length && !ended) {
    const size = buf.readUInt32BE(at), type = buf.toString('latin1', at + 4, at + 8), body = buf.subarray(at + 8, at + 8 + size);
    if (at + 12 + size > buf.length) throw new Error('PNG file is cut short');
    if (type === 'IHDR') head = { w: body.readUInt32BE(0), h: body.readUInt32BE(4), depth: body[8], color: body[9], interlace: body[12] };
    else if (type === 'PLTE') palette = body;
    else if (type === 'tRNS') trns = body;
    else if (type === 'IDAT') idat.push(body);
    else if (type === 'IEND') ended = true;
    at += 12 + size;
  }
  if (!head || !ended || !idat.length) throw new Error('PNG file is cut short');
  const { w, h, depth, color, interlace } = head;
  const channels = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 }[color];
  if (!channels || interlace || !(depth === 8 || (depth === 16 && color !== 3))) throw new Error(`unsupported PNG kind (color ${color}, depth ${depth}, interlace ${interlace})`);
  const step = depth / 8, bpp = channels * step, stride = w * bpp;
  const raw = inflateSync(Buffer.concat(idat));
  if (raw.length < (stride + 1) * h) throw new Error('PNG pixel data is cut short');
  const px = new Uint8Array(stride * h);
  for (let y = 0; y < h; y++) {
    const filter = raw[y * (stride + 1)], src = y * (stride + 1) + 1, row = y * stride;
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? px[row + x - bpp] : 0, b = y ? px[row + x - stride] : 0, c = x >= bpp && y ? px[row + x - stride - bpp] : 0;
      const add = filter === 0 ? 0 : filter === 1 ? a : filter === 2 ? b : filter === 3 ? (a + b) >> 1 : paeth(a, b, c);
      px[row + x] = raw[src + x] + add;
    }
  }
  // 16-bit samples are big endian, so the first byte of each is the 8-bit value.
  const data = new Uint8Array(w * h * 4);
  for (let i = 0; i < w * h; i++) {
    const p = i * bpp, o = i * 4;
    if (color === 3) {
      const k = px[p];
      data[o] = palette[k * 3]; data[o + 1] = palette[k * 3 + 1]; data[o + 2] = palette[k * 3 + 2];
      data[o + 3] = trns && k < trns.length ? trns[k] : 255;
    } else if (color === 0 || color === 4) {
      data[o] = data[o + 1] = data[o + 2] = px[p];
      data[o + 3] = color === 4 ? px[p + step] : 255;
    } else {
      data[o] = px[p]; data[o + 1] = px[p + step]; data[o + 2] = px[p + step * 2];
      data[o + 3] = color === 6 ? px[p + step * 3] : 255;
    }
  }
  return { w, h, data };
}

/** Writes RGBA, or RGB when `opaque`. Each row uses the filter with the smallest sum. */
export function writePng({ w, h, data }, opaque = false) {
  const bpp = opaque ? 3 : 4, stride = w * bpp, out = Buffer.alloc((stride + 1) * h);
  let prev = new Uint8Array(stride);
  const tries = [0, 1, 2, 3, 4].map(() => new Uint8Array(stride));
  for (let y = 0; y < h; y++) {
    const cur = new Uint8Array(stride);
    for (let x = 0; x < w; x++) for (let c = 0; c < bpp; c++) cur[x * bpp + c] = data[(y * w + x) * 4 + c];
    let best = 0, low = Infinity;
    for (let f = 0; f < 5; f++) {
      let sum = 0;
      for (let x = 0; x < stride; x++) {
        const a = x >= bpp ? cur[x - bpp] : 0, b = prev[x], c = x >= bpp ? prev[x - bpp] : 0;
        const v = (cur[x] - (f === 0 ? 0 : f === 1 ? a : f === 2 ? b : f === 3 ? (a + b) >> 1 : paeth(a, b, c))) & 255;
        tries[f][x] = v;
        sum += v < 128 ? v : 256 - v;
      }
      if (sum < low) { low = sum; best = f; }
    }
    out[y * (stride + 1)] = best;
    out.set(tries[best], y * (stride + 1) + 1);
    prev = cur;
  }
  const chunk = (type, body) => {
    const b = Buffer.alloc(12 + body.length);
    b.writeUInt32BE(body.length, 0); b.write(type, 4, 'latin1'); body.copy(b, 8);
    b.writeUInt32BE(crc32(b.subarray(4, 8 + body.length)), 8 + body.length);
    return b;
  };
  const head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head[8] = 8; head[9] = opaque ? 2 : 6;
  return Buffer.concat([SIGNATURE, chunk('IHDR', head), chunk('IDAT', deflateSync(out, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}

export const blank = (w, h) => ({ w, h, data: new Uint8Array(w * h * 4) });

// Catmull-Rom: sharp when shrinking, no visible steps when enlarging.
const kernel = (x) => { x = Math.abs(x); return x < 1 ? 1.5 * x ** 3 - 2.5 * x * x + 1 : x < 2 ? -0.5 * x ** 3 + 2.5 * x * x - 4 * x + 2 : 0; };

function weights(from, length, size, limit) {
  const scale = length / size, wide = Math.max(1, scale), list = [];
  for (let i = 0; i < size; i++) {
    const mid = from + (i + 0.5) * scale - 0.5, lo = Math.ceil(mid - 2 * wide), hi = Math.floor(mid + 2 * wide), row = [];
    let sum = 0;
    for (let k = lo; k <= hi; k++) { const v = kernel((k - mid) / wide); sum += v; row.push([k, v]); }
    list.push(row.filter(([k, v]) => v && k >= 0 && k < limit).map(([k, v]) => [k, v / sum]));
  }
  return list;
}

/**
 * Resamples the part `box` {x, y, w, h} of `img` to outW x outH. Colour is weighted by alpha, so
 * transparent pixels never bleed into edges. `solid` treats the outside of the image as its edge.
 */
export function resample(img, box, outW, outH, solid = false) {
  const wx = weights(box.x, box.w, outW, img.w), wy = weights(box.y, box.h, outH, img.h);
  if (solid) for (const list of [wx, wy]) for (const row of list) { const s = row.reduce((n, q) => n + q[1], 0); for (const q of row) q[1] /= s; }
  const y0 = Math.min(...wy.flat().map((q) => q[0])), y1 = Math.max(...wy.flat().map((q) => q[0]));
  const mid = new Float32Array(outW * (y1 - y0 + 1) * 4);
  for (let y = y0; y <= y1; y++) for (let x = 0; x < outW; x++) {
    let r = 0, g = 0, b = 0, a = 0;
    for (const [k, v] of wx[x]) { const p = (y * img.w + k) * 4, q = v * img.data[p + 3]; r += img.data[p] * q; g += img.data[p + 1] * q; b += img.data[p + 2] * q; a += q; }
    const o = ((y - y0) * outW + x) * 4;
    mid[o] = r; mid[o + 1] = g; mid[o + 2] = b; mid[o + 3] = a;
  }
  const out = blank(outW, outH);
  for (let y = 0; y < outH; y++) for (let x = 0; x < outW; x++) {
    let r = 0, g = 0, b = 0, a = 0;
    for (const [k, v] of wy[y]) { const o = ((k - y0) * outW + x) * 4; r += mid[o] * v; g += mid[o + 1] * v; b += mid[o + 2] * v; a += mid[o + 3] * v; }
    const o = (y * outW + x) * 4;
    if (a < 0.5) continue;
    out.data[o] = clamp(r / a); out.data[o + 1] = clamp(g / a); out.data[o + 2] = clamp(b / a); out.data[o + 3] = clamp(a);
  }
  return out;
}
const clamp = (v) => (v < 0 ? 0 : v > 255 ? 255 : Math.round(v));

/** Copies `src` onto `dst` with its top left corner at x, y. Parts outside are cut off. */
export function paste(dst, src, x, y) {
  for (let j = Math.max(0, -y); j < src.h && y + j < dst.h; j++) for (let i = Math.max(0, -x); i < src.w && x + i < dst.w; i++) {
    const s = (j * src.w + i) * 4, d = ((y + j) * dst.w + x + i) * 4;
    if (src.data[s + 3]) dst.data.set(src.data.subarray(s, s + 4), d);
  }
}

export function rotate90(img) {
  const out = blank(img.h, img.w);
  for (let y = 0; y < img.h; y++) for (let x = 0; x < img.w; x++) out.data.set(img.data.subarray((y * img.w + x) * 4, (y * img.w + x) * 4 + 4), (x * out.w + (img.h - 1 - y)) * 4);
  return out;
}

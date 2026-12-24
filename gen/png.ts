// A PNG written by hand, for the few pictures that are made without a picture model: stand-ins and test pictures.

import { crc32, deflateSync, inflateSync } from 'node:zlib';

/** A PNG of the given size; `pixel` gives the colour of each point as red, green, blue and opacity (0 to 255). */
export function png(width: number, height: number, pixel: (x: number, y: number) => readonly [number, number, number, number]): Uint8Array {
  const w = Math.max(1, Math.min(2048, Math.round(width) || 64)), h = Math.max(1, Math.min(2048, Math.round(height) || 64));
  const row = 1 + w * 4, raw = Buffer.alloc(row * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) raw.set(pixel(x, y), y * row + 1 + x * 4);
  const chunk = (type: string, data: Buffer) => {
    const body = Buffer.concat([Buffer.from(type, 'latin1'), data]), out = Buffer.alloc(body.length + 8);
    out.writeUInt32BE(data.length, 0); body.copy(out, 4); out.writeUInt32BE(crc32(body) >>> 0, body.length + 4);
    return out;
  };
  const head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head.set([8, 6, 0, 0, 0], 8);
  return new Uint8Array(Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}

/**
 * A picture brought to an exact size: the largest middle part of the wanted shape is cut out and scaled. For the
 * store picture, which the picture model can only make in its own sizes. Reads plain 8-bit PNGs with or without
 * opacity; returns null for anything else, so the caller can keep the picture as it came.
 */
export function fitPng(bytes: Uint8Array, width: number, height: number): Uint8Array | null {
  try {
    const b = Buffer.from(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    if (b.readUInt32BE(0) !== 0x89504e47) return null;
    let at = 8, w = 0, h = 0, n = 0;
    const data: Buffer[] = [];
    while (at + 8 <= b.length) {
      const size = b.readUInt32BE(at), type = b.toString('latin1', at + 4, at + 8), body = b.subarray(at + 8, at + 8 + size);
      if (type === 'IHDR') {
        w = body.readUInt32BE(0); h = body.readUInt32BE(4);
        // Eight bits a channel, colour with or without opacity, not interlaced.
        if (body[8] !== 8 || (body[9] !== 2 && body[9] !== 6) || body[12] !== 0) return null;
        n = body[9] === 6 ? 4 : 3;
      } else if (type === 'IDAT') data.push(body);
      else if (type === 'IEND') break;
      at += size + 12;
    }
    if (!w || !h || !n) return null;
    const raw = inflateSync(Buffer.concat(data)), line = w * n, px = Buffer.alloc(line * h);
    // Each row is stored as its difference to the points left of and above it; undo that.
    for (let y = 0; y < h; y++) {
      const filter = raw[y * (line + 1)], from = y * (line + 1) + 1, to = y * line;
      for (let i = 0; i < line; i++) {
        const left = i >= n ? px[to + i - n] : 0, up = y > 0 ? px[to + i - line] : 0, corner = i >= n && y > 0 ? px[to + i - line - n] : 0;
        let add = 0;
        if (filter === 1) add = left;
        else if (filter === 2) add = up;
        else if (filter === 3) add = (left + up) >> 1;
        else if (filter === 4) { const p = left + up - corner, a = Math.abs(p - left), c = Math.abs(p - up), d = Math.abs(p - corner); add = a <= c && a <= d ? left : c <= d ? up : corner; }
        px[to + i] = (raw[from + i] + add) & 255;
      }
    }
    // The middle part of the wanted shape.
    const shape = width / height;
    const cw = Math.min(w, Math.round(h * shape)), ch = Math.min(h, Math.round(w / shape)), x0 = (w - cw) / 2, y0 = (h - ch) / 2;
    return png(width, height, (x, y) => {
      // Each point of the result is the mean of the points it covers (or a blend of its neighbours when enlarging).
      const fx = x0 + ((x + 0.5) * cw) / width - 0.5, fy = y0 + ((y + 0.5) * ch) / height - 0.5;
      const xa = Math.max(0, Math.min(w - 1, Math.floor(fx))), ya = Math.max(0, Math.min(h - 1, Math.floor(fy))), xb = Math.min(w - 1, xa + 1), yb = Math.min(h - 1, ya + 1);
      const tx = Math.max(0, Math.min(1, fx - xa)), ty = Math.max(0, Math.min(1, fy - ya));
      const out: [number, number, number, number] = [0, 0, 0, 255];
      for (let c = 0; c < n; c++) {
        const top = px[(ya * w + xa) * n + c] * (1 - tx) + px[(ya * w + xb) * n + c] * tx, low = px[(yb * w + xa) * n + c] * (1 - tx) + px[(yb * w + xb) * n + c] * tx;
        out[c] = Math.round(top * (1 - ty) + low * ty);
      }
      return out;
    });
  } catch { return null; }
}

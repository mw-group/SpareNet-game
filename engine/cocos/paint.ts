// Painted pictures on Cocos: the game's bytes go straight into a texture. Two modules share it: `pixels`
// (one picture per scene object, uploaded when the game says so) and `paint` (named pictures made from pixels).

import { SpriteFrame, Texture2D } from 'cc';
import type { PixelsDef } from '../api/pixels';
import type { PixelData } from '../api/paint';
import { registerModule, shownSize, type Runtime } from './runtime';

const MAX_SIDE = 2048;

function rawFrame(width: number, height: number, smooth: boolean): { frame: SpriteFrame; texture: Texture2D } {
  const texture = new Texture2D();
  texture.reset({ width, height, format: Texture2D.PixelFormat.RGBA8888 });
  const f = smooth ? Texture2D.Filter.LINEAR : Texture2D.Filter.NEAREST;
  texture.setFilters(f, f);
  texture.setWrapMode(Texture2D.WrapMode.CLAMP_TO_EDGE, Texture2D.WrapMode.CLAMP_TO_EDGE);
  const frame = new SpriteFrame();
  frame.texture = texture;
  return { frame, texture };
}

const whole = (n: number, what: string): number => {
  const v = Math.round(n);
  if (!(v >= 1 && v <= MAX_SIDE)) throw new Error(`[mw] ${what} must be between 1 and ${MAX_SIDE}, not ${n}`);
  return v;
};

let serial = 0;

registerModule('pixels', (rt: Runtime, opts) => {
  const def = opts as PixelsDef;
  const cols = whole(def.cols, 'pixels: cols'), rows = whole(def.rows, 'pixels: rows');
  const data = new Uint8Array(cols * rows * 4);
  const { frame, texture } = rawFrame(cols, rows, def.smooth === true);
  texture.uploadData(data);
  // The picture goes by a name of its own, so that the actor shows it the way it shows any picture.
  const name = `mw.pixels.${++serial}`;
  rt.images[name] = frame;
  const actor = rt.spawn({ x: def.x, y: def.y, layer: def.layer ?? 0, image: name, size: { width: def.width, height: def.height } });
  return {
    api: {
      cols, rows, data, actor,
      paint() { texture.uploadData(data); },
      get x() { return actor.x; }, set x(v: number) { actor.x = v; },
      get y() { return actor.y; }, set y(v: number) { actor.y = v; },
      get scale() { return actor.scaleX; }, set scale(v: number) { actor.scaleX = v; actor.scaleY = v; },
      get alpha() { return actor.alpha; }, set alpha(v: number) { actor.alpha = v; },
      get visible() { return actor.visible; }, set visible(v: boolean) { actor.visible = v; },
    },
    end() { delete rt.images[name]; frame.destroy(); texture.destroy(); },
  };
});

/** Pictures made with write, by name. They outlive scenes, so they are kept here and not in a scene's module. */
const made = new Map<string, { frame: SpriteFrame; texture: Texture2D; pixels: PixelData }>();

function canvasOf(width: number, height: number): { canvas: HTMLCanvasElement; pen: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = width; canvas.height = height;
  const pen = canvas.getContext('2d', { willReadFrequently: true })!;
  pen.imageSmoothingEnabled = true;
  pen.imageSmoothingQuality = 'high';
  return { canvas, pen };
}

registerModule('paint', (rt: Runtime) => ({
  api: {
    read(image: string, width?: number, height?: number): PixelData {
      const own = made.get(image);
      if (own) {
        const w = whole(width ?? own.pixels.width, 'paint.read: width'), h = whole(height ?? own.pixels.height, 'paint.read: height');
        if (w === own.pixels.width && h === own.pixels.height) return { width: w, height: h, data: new Uint8ClampedArray(own.pixels.data) };
        const from = canvasOf(own.pixels.width, own.pixels.height);
        from.pen.putImageData(new ImageData(new Uint8ClampedArray(own.pixels.data), own.pixels.width, own.pixels.height), 0, 0);
        const to = canvasOf(w, h);
        to.pen.drawImage(from.canvas, 0, 0, w, h);
        return { width: w, height: h, data: to.pen.getImageData(0, 0, w, h).data };
      }
      const frame = rt.images[image];
      if (!frame) throw new Error(`[mw] paint.read: the game has no picture named "${image}"`);
      const source = (frame.texture as Texture2D).image?.data as CanvasImageSource | null | undefined;
      if (!source) throw new Error(`[mw] paint.read: the picture "${image}" cannot be read`);
      const ow = frame.originalSize.width, oh = frame.originalSize.height, r = frame.rect;
      const w = whole(width ?? ow, 'paint.read: width'), h = whole(height ?? oh, 'paint.read: height');
      const { pen } = canvasOf(w, h);
      // The importer may have cut the empty margin off: the part that is left goes back to its place in the whole picture.
      const left = (ow - r.width) / 2 + frame.offset.x, top = (oh - r.height) / 2 - frame.offset.y;
      const kx = w / ow, ky = h / oh;
      if (frame.rotated) {
        // Stored turned a quarter (only pictures packed into an atlas are): turn it back while drawing.
        pen.save();
        pen.translate(left * kx, (top + r.height) * ky);
        pen.rotate(-Math.PI / 2);
        pen.drawImage(source, r.x, r.y, r.height, r.width, 0, 0, r.height * ky, r.width * kx);
        pen.restore();
      } else pen.drawImage(source, r.x, r.y, r.width, r.height, left * kx, top * ky, r.width * kx, r.height * ky);
      return { width: w, height: h, data: pen.getImageData(0, 0, w, h).data };
    },
    write(name: string, p: PixelData, size?: { width: number; height: number }): void {
      const w = whole(p.width, 'paint.write: width'), h = whole(p.height, 'paint.write: height');
      if (p.data.length !== w * h * 4) throw new Error(`[mw] paint.write: "${name}" needs ${w * h * 4} bytes for ${w} x ${h}, got ${p.data.length}`);
      if (rt.images[name] && !made.has(name)) throw new Error(`[mw] paint.write: "${name}" is a picture of the game's files; choose another name`);
      const bytes = new Uint8Array(p.data.buffer, p.data.byteOffset, p.data.length);
      const kept: PixelData = { width: w, height: h, data: new Uint8ClampedArray(p.data) };
      let m = made.get(name);
      if (m && m.pixels.width === w && m.pixels.height === h) { m.texture.uploadData(bytes); m.pixels = kept; }
      else {
        const old = m;
        m = { ...rawFrame(w, h, true), pixels: kept };
        m.texture.uploadData(bytes);
        made.set(name, m);
        rt.images[name] = m.frame;
        if (old) { old.frame.destroy(); old.texture.destroy(); }
      }
      if (size) shownSize.set(m.frame, { width: size.width, height: size.height }); else shownSize.delete(m.frame);
      rt.imageChanged(name);
    },
    drop(name: string): void {
      const m = made.get(name);
      if (!m) return;
      made.delete(name);
      delete rt.images[name];
      // Actors that still show the picture would draw from freed memory: they lose it first.
      rt.imageChanged(name);
      m.frame.destroy(); m.texture.destroy();
    },
    screen(width: number, height: number): Promise<PixelData | null> {
      return rt.still(whole(width, 'paint.screen: width'), whole(height, 'paint.screen: height'));
    },
  },
}));

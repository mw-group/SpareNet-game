// Middle engine API: pictures made from pixels (version 0, under review)
//
// Reads the pixels of a loaded picture and makes new pictures from pixels, for games that put pictures
// together themselves: a cloth laid into a drawn garment, a face from parts, a recoloured figure.
//
//   const tool = paint(ctx);
//   const dress = tool.read('dress'), cloth = tool.read('cloth', dress.width, dress.height);
//   ... mix the two into `out` ...
//   tool.write('dress-made', out, { width: 300, height: 600 });
//   ctx.world.spawn({ x: 0, y: 0, image: 'dress-made' });
//
// A picture made with write lives until drop or until the game ends, not only for the scene. Meant for a few
// pictures per tap, not for every frame: for that see pixels.ts.

import type { Ctx } from './core';

export function paint(ctx: Ctx): Paint {
  return ctx.use<Paint>('paint');
}

/** RGBA, four bytes a pixel, top row first, colours not multiplied by alpha. */
export interface PixelData { width: number; height: number; data: Uint8ClampedArray }

export interface Paint {
  /**
   * The pixels of a picture of assets.images, or of one made with write; scaled to width x height if given.
   * A new copy every time. Pictures are stored larger than they are shown, so without a size the copy can be
   * larger than the picture's display size.
   */
  read(image: string, width?: number, height?: number): PixelData;
  /**
   * Makes the picture `name`, or replaces it; every actor that shows it changes at once. The name works
   * wherever a picture's name does (ActorDef.image, setImage). `size` is the size it is shown at when the
   * actor asks for none; without it, one pixel is one unit of the game's screen.
   */
  write(name: string, pixels: PixelData, size?: { width: number; height: number }): void;
  /** Gives the memory of a picture made with write back. Actors that still show it keep what they show. */
  drop(name: string): void;
  /**
   * The picture of the next frame, all of `ctx.screen.full`, scaled to width x height; without the on-screen
   * controls. For one picture that has to go over into another: lay it over everything with pixels.ts, change what
   * is behind it, and let it go bit by bit. Reading it back stops the machine for a moment, so ask once and not
   * every frame. Null where it cannot be read; nothing comes while the page is hidden.
   */
  screen(width: number, height: number): Promise<PixelData | null>;
}

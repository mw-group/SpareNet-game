// How everything flat looks: sea glass set in brass for buttons, navy sailcloth for panels, handwriting for
// words. The pictures come from the list in ../art-tool/manifests/tidelight.json, see art.md.
import type { Color, Ctx, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Face, type Skin, type SkinStyle } from '../../../engine/api/skin';

export const PAL = { ink: '#14213d', paper: '#fffaf0', gold: '#ffd98a', dim: '#c3d0e6', tide: '#58cfe2', light: '#ffc64a', gift: '#7fdc9a' };

/** Shown sizes; the files are three times as large, `panel` twice, the white w- pictures as they are. */
export const SIZES: Record<string, [number, number]> = { 'ic-light': [48, 48], 'ic-tide': [48, 48], 'ic-lamp': [48, 48], 'ic-shell': [48, 48], 'ic-bubble': [48, 48], 'ic-kite': [48, 48] };
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'panel', 'plaque', 'bar', 'banner', ...Object.keys(SIZES), 'w-splash', 'w-foam', 'w-glint', 'w-drop'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};
export const icon = (name: string, size: number): { image: string; size: { width: number; height: number } } => ({ image: name, size: { width: size, height: size } });

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#0a1328cc', dy: -2, blur: 4 };
/** Gold letters with a dark edge, for titles and buttons. */
export const GILT: Letters = { gradient: ['#fffdf0', '#ffce78'], outline: { color: '#14213d', width: 4 }, shadow: SHADE };

const plate = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: plate('btn-main', [34, 26, 34, 26]), side: plate('btn-side', [34, 26, 34, 26]), panel: plate('panel', [52, 52, 52, 52], 2),
    plaque: plate('plaque', [22, 20, 22, 20]), frame: plate('bar', [16, 8, 16, 8]), banner: plate('banner', [60, 20, 60, 20]),
    mark: { color: '#fff3c4', color2: '#ffc45e', radius: 24 },
  },
  bar: { back: { color: '#0b1530', radius: 3 }, fill: { radius: 3, gloss: 0.45 }, padding: 1 },
};
export interface Kit { sk: Skin; fire: Fx }
/** Every scene puts on its own set of plates and effects. */
export function dress(ctx: Ctx): Kit { return { sk: skin(ctx, STYLE), fire: fx(ctx, { layer: 20, limit: 360 }) }; }
/** The colour of each gift's light. */
export const GIFT: Record<'shell' | 'bubble' | 'kite', Color> = { shell: '#ff9ecb', bubble: '#8fe6ff', kite: '#a5f08e' };

// How everything flat looks: post box enamel for buttons, postage stamps for the towns, airmail paper round
// the boards.
// The pictures come from ../art-tool/manifests/six-sided-town.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'tile', 'panel', 'plaque', 'star', 'ic-undo', 'ic-again', 'ic-look', 'ic-parcel', 'map-bg', 'w-splash', 'w-foam', 'w-glint', 'w-drop'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#140f30b0', dy: -2, blur: 3 };
/** Big letters: white and gold with an ink edge. */
export const GILT: Letters = { gradient: ['#ffffff', '#ffe3a6'], outline: { color: '#2a2350', width: 5 } };
/** The words on buttons. */
export const LABEL: Letters = { gradient: ['#ffffff', '#fff0cc'], spacing: 1 };

/** A picture cut in nine: `edges` are the shown widths of its corners, `file` how much larger the file is. */
const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26]), side: cut('btn-side', [34, 26, 34, 26]), tile: cut('tile', [18, 18, 18, 18]), panel: cut('panel', [54, 54, 54, 54], 2),
    plaque: cut('plaque', [22, 20, 22, 20]), mark: { color: '#fff3c4', color2: '#ffc45e', radius: 24 },
  },
  bar: { back: { color: '#17112f', radius: 3 }, fill: { radius: 3, gloss: 0.45 }, padding: 1 },
};

// How everything flat looks: origami paper for buttons, bamboo and indigo paper for boards, a garden stream
// behind the cards. The pictures come from ../art-tool/manifests/paper-boats.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';

export const IMAGES: Record<string, string> = Object.fromEntries(
  ['btn-main', 'btn-side', 'tile', 'panel', 'plaque', 'bar', 'star', 'face0', 'face1', 'face2', 'face3', 'ic-drop', 'map-bg', 'w-splash', 'w-foam', 'w-glint', 'w-drop'].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  text: 'fonts/text.ttf',
  number: 'fonts/title.ttf',
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#0a2430b0', dy: -2, blur: 3 };
/** Big letters: cream paper with an ink edge. */
export const GILT: Letters = { gradient: ['#ffffff', '#ffe9b8'], outline: { color: '#173a4a', width: 5 } };
/** The words on buttons. */
export const LABEL: Letters = { gradient: ['#ffffff', '#fff0cc'], spacing: 1 };

/** A picture cut in nine: `edges` are the shown widths of its corners, `file` how much larger the file is. */
const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: cut('btn-main', [34, 26, 34, 26]), side: cut('btn-side', [34, 26, 34, 26]), tile: cut('tile', [34, 34, 34, 34], 2), panel: cut('panel', [54, 54, 54, 54], 2),
    plaque: cut('plaque', [22, 20, 22, 20]), frame: cut('bar', [16, 8, 16, 8]), mark: { color: '#fff3c4', color2: '#ffc45e', radius: 24 },
  },
  bar: { back: { color: '#0b2330', radius: 3 }, fill: { radius: 3, gloss: 0.45 }, padding: 1 },
};

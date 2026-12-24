// Plates and letters: porcelain and slate, with a coral button for what comes next.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: 'fonts/text.ttf' };
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: { color: '#f58a66', color2: '#df5f3e', radius: 18, edge: 5, edgeColor: '#a63f27', gloss: 0.22, highlight: 0.6, shadow: { color: '#2c384450', dy: 4, blur: 8 } },
    side: { color: '#ffffff', color2: '#e9ebe6', radius: 16, edge: 4, edgeColor: '#b4bab6', gloss: 0, highlight: 0.8, shadow: { color: '#2c384440', dy: 3, blur: 7 } },
    dark: { color: '#33464f', color2: '#263640', radius: 16, edge: 4, edgeColor: '#16212a', gloss: 0.08, highlight: 0.3, shadow: { color: '#2c384450', dy: 3, blur: 7 } },
    sheet: { color: '#fdfcf7', color2: '#eff0ea', radius: 24, border: { color: '#ffffff', width: 3 }, edge: 6, edgeColor: '#b9c0bb', shadow: { color: '#1a242c70', dy: 10, blur: 24 } },
    say: { color: '#fffefa', color2: '#f8f6ee', radius: 16, border: { color: '#dcdcd2', width: 1.5 }, shadow: { color: '#2c384438', dy: 3, blur: 8 } },
    glass: { color: '#22343fee', color2: '#1a2932ee', radius: 14, border: { color: '#9fc2c255', width: 1.5 } },
    mark: { color: '#ffd98c', color2: '#f0b552', radius: 24 },
  },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.dim } },
};
Object.assign(LABEL, { main: { color: '#ffffff', shadow: { color: '#8e3420c0', dy: -1.5, blur: 2 } }, side: { color: PAL.ink }, dark: { color: '#eef5f3' } });

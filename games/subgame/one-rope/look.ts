// Plates and letters: flat ink, a thick black line, no shine, like pasted posters.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
const line = (width: number): { color: string; width: number } => ({ color: PAL.ink, width });
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: { color: PAL.red, color2: PAL.red, gloss: 0, highlight: 0, radius: 10, border: line(6), edge: 9, edgeColor: PAL.ink },
    side: { color: PAL.gold, color2: PAL.gold, gloss: 0, highlight: 0, radius: 10, border: line(5), edge: 7, edgeColor: PAL.ink },
    calm: { color: PAL.teal, color2: PAL.teal, gloss: 0, highlight: 0, radius: 10, border: line(5), edge: 7, edgeColor: PAL.ink },
    sheet: { color: PAL.cream, color2: PAL.cream, gloss: 0, highlight: 0, radius: 12, border: line(8), edge: 12, edgeColor: PAL.ink },
    strip: { color: PAL.ink, color2: PAL.ink, gloss: 0, highlight: 0, radius: 8 },
    note: { color: PAL.cream, color2: PAL.cream, gloss: 0, highlight: 0, radius: 8, border: line(5) },
    mark: { color: '#ffffff', color2: '#ffffff', gloss: 0, highlight: 0, radius: 14 },
  },
  dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } },
};
Object.assign(LABEL, { main: { color: PAL.cream }, side: { color: PAL.ink }, calm: { color: PAL.cream } });

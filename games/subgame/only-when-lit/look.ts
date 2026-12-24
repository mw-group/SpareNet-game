// Plates and letters: night blue enamel with a brass edge, and a warm button for what comes next.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-zh.ttf' } };
export const STYLE: SkinStyle = {
  font: 'text',
  panels: {
    main: { color: '#ffd46e', color2: '#f7a93a', radius: 30, edge: 7, edgeColor: '#a8622a', gloss: 0.3, highlight: 0.7, shadow: { color: '#06122a90', dy: 6, blur: 12 } },
    side: { color: '#37619a', color2: '#264a7e', radius: 26, border: { color: '#7fa9d8', width: 2 }, edge: 6, edgeColor: '#142c52', gloss: 0.1, highlight: 0.35, shadow: { color: '#06122a80', dy: 5, blur: 10 } },
    off: { color: '#8b7f70', color2: '#756a5e', radius: 26, edge: 5, edgeColor: '#51483f', shadow: { color: '#3a251460', dy: 4, blur: 8 } },
    sheet: { color: '#1e3d6e', color2: '#142b53', radius: 40, border: { color: '#e8b765', width: 4 }, edge: 8, edgeColor: '#0b1a35', shadow: { color: '#040c1ea0', dy: 12, blur: 30 } },
    strip: { color: '#0f2347ec', color2: '#0b1b39ec', radius: 26, border: { color: '#7fa9d870', width: 2 } },
    round: { color: '#37619a', color2: '#203f70', radius: 62, border: { color: '#ffd46e', width: 4 }, edge: 7, edgeColor: '#0f2347', gloss: 0.12, shadow: { color: '#06122a90', dy: 6, blur: 12 } },
    tag: { color: '#fff4da', color2: '#efdcb4', radius: 14, border: { color: '#a8763f', width: 2 }, shadow: { color: '#3a251450', dy: 3, blur: 6 } },
    mark: { color: '#ffffff', color2: '#ffe9b0', radius: 34 },
  },
  dialog: { title: { color: PAL.cream }, text: { color: PAL.foam } },
};
Object.assign(LABEL, { main: { color: '#4a2a14' }, side: { color: PAL.cream, shadow: { color: '#0b1a35', dy: -2, blur: 2 } }, off: { color: '#e6dccb' }, round: { color: PAL.cream }, tag: { color: '#5a3a1c' } });

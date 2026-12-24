// Plates and letters: square corners, one thick dark line, a darker lower edge, like keys of an old game machine.
import type { SkinStyle } from '../../../engine/api/skin';
import { PAL } from './art';
import { LABEL } from './ui';

export const FONTS = { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/title-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/title-ja.ttf' }, num: 'fonts/title-en.ttf' };
const flat = (color: string, edgeColor: string, edge = 8): NonNullable<SkinStyle['panels']>[string] => ({ color, color2: color, gloss: 0, highlight: 0, radius: 3, border: { color: PAL.ink, width: 4 }, edge, edgeColor });
export const STYLE: SkinStyle = { font: 'text', panels: { main: flat(PAL.honey, '#b9780f'), side: flat(PAL.cream, '#c7a983'), calm: flat('#5fd0c2', '#14776c'), sheet: flat(PAL.cream, '#c7a983', 10), strip: flat(PAL.ink, '#1a1026', 0), mark: flat('#ffffff', '#ffffff', 0) }, dialog: { title: { color: PAL.ink }, text: { color: PAL.ink } } };
Object.assign(LABEL, { main: { color: PAL.ink }, side: { color: PAL.ink }, calm: { color: PAL.ink } });

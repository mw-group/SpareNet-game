// How everything flat looks: lacquered festival boards, indigo cloth, smoked cedar.
// The pictures come from ../art-tool/manifests/lantern-drums.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';
import { SONGS } from './songs';

export const W = 960, H = 540;
export const PAL = { night: '#0c1230', ink: '#141a3c', paper: '#fff6e2', gold: '#ffd257', dim: '#b9c3ea', left: '#ff8a3c', right: '#8df0ff', main: '#d8452c', mainInk: '#6b1712', good: '#c9f2b4', miss: '#8b95bf' };
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['lane', 'lamp-l', 'lamp-r', 'lamp-b', 'bead', 'ring', 'drum', 'stick', 'great-on', 'great-off', 'btn-main', 'btn-side', 'panel', 'plaque', ...SONGS.map((s) => 'art-' + s.id)].map((n) => [n, `img/${n}.png`]),
);
// Until these three are painted, others stand in for them.
Object.assign(IMAGES, { bead: 'img/lamp-b.png', plaque: 'img/btn-side.png', 'art-firstlight': 'img/lamp-l.png' });
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  number: 'fonts/title.ttf',
  text: 'fonts/text.ttf',
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#080a1ec0', dy: -2, blur: 4 };
/** Big brush letters, lit from within like a lantern. */
export const GILT: Letters = { gradient: ['#fff9e0', '#ffb54d'], outline: { color: '#7a2114', width: 6 } };

const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const STYLE: SkinStyle = {
  font: 'text',
  button: { ...cut('btn-side', [34, 28, 34, 28]), press: 'shrink', sound: 'tap', text: { size: 24, color: PAL.paper, shadow: SHADE } },
  buttons: { primary: cut('btn-main', [34, 28, 34, 28]) },
  panel: cut('panel', [48, 48, 48, 48], 2),
  panels: { main: cut('btn-main', [34, 28, 34, 28]), side: cut('btn-side', [34, 28, 34, 28]), panel: cut('panel', [48, 48, 48, 48], 2), plaque: cut('plaque', [28, 22, 28, 22]), mark: { color: '#fff3c4', color2: '#ffc45e', radius: 22 } },
  dialog: { title: { font: 'title', ...GILT }, text: { color: PAL.dim } },
  bar: { back: { color: '#0a0e2acc', radius: 7 }, fill: { color: '#ffe48a', color2: '#ff9a3c', radius: 5, gloss: 0.4 }, padding: 2 },
};

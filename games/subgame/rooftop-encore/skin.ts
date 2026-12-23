// How everything flat looks: plates of smoked glass lit from inside, over the night of the city.
// The pictures come from ../art-tool/manifests/rooftop-encore.json, see art.md.
import type { TextDef } from '../../../engine/api/core';
import type { Face, SkinStyle } from '../../../engine/api/skin';
import { SONGS } from './songs';

export const W = 960, H = 540;
export const PAL = { night: '#0b0a24', ink: '#0d0f2a', paper: '#f2f4ff', dim: '#a9b0dc', cyan: '#35f0ff', pink: '#ff4fae', gold: '#ffd27a', good: '#7df5c4', fair: '#b7a6ff', miss: '#8088b0' };
/** Left, down, up, right: every direction has its own colour. */
export const DIRS = ['#ff4fae', '#ffc25a', '#4df0b0', '#35d8ff'];
export const TURN = [90, 180, 0, -90];
export const IMAGES: Record<string, string> = Object.fromEntries(
  ['facade-a', 'facade-b', 'floor', 'skyline', 'holo-a', 'holo-b', 'holo-c', 'arrow-0', 'arrow-1', 'arrow-2', 'arrow-3', 'done-0', 'done-1', 'done-2', 'done-3', 'btn-main', 'btn-side', 'panel', 'star-on', 'star-off', ...SONGS.map((s) => 'art-' + s.id)].map((n) => [n, `img/${n}.png`]),
);
export const FONTS: Record<string, string | Record<string, string>> = {
  title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' },
  number: 'fonts/title.ttf',
  text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' },
};

export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const SHADE = { color: '#05061ad0', dy: -1, blur: 5 };
/** Big letters like a sign of light. */
export const GILT: Letters = { gradient: ['#ffffff', '#8feeff'], outline: { color: '#2a1360', width: 5 } };

const cut = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
const main = cut('btn-main', [36, 28, 36, 28]), side = cut('btn-side', [36, 28, 36, 28]), panel = cut('panel', [52, 52, 52, 52], 2);
export const STYLE: SkinStyle = {
  font: 'text',
  button: { ...side, press: 'shrink', sound: 'pick', text: { size: 22, color: PAL.paper, shadow: SHADE } },
  buttons: { primary: main },
  panel,
  panels: { main, side, panel, plaque: { color: '#0d0f2ac8', color2: '#0d0f2ac8', radius: 12, highlight: 0 }, mark: { color: '#c9fbff', color2: '#35f0ff', radius: 14 } },
  dialog: { title: { font: 'title', ...GILT }, text: { color: PAL.dim } },
  bar: { back: { color: '#0a0b22cc', radius: 6 }, fill: { color: '#ff8fd0', color2: '#ff3da5', radius: 4, gloss: 0.3 }, padding: 2 },
};

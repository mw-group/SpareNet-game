// Four Corners, One Sheet: four people hold a sheet, everybody has one key, and lifting only pushes things away.
//
// rules.ts   the sheet without a screen: heights, slopes, things that roll, the family, twelve days
// words.ts   every word, three languages      sounds.ts  names of the sounds
// brush.ts   painting in clay      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress      view.ts  the sheet that bends, the four, baskets, rain
// play.ts    a round      pages.ts   title, days, shed, playing with others, the count of the day
// Proof after a change of rules: node check-days.mjs 100.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterDays, enterParty, enterResult, enterShop, enterTitle } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = [], player?: 1 | 2 | 3 | 4): ActionDef => ({ kind: 'button', label, keys, player });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB. Two people can share one pad with its shoulder buttons.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, lift: b('Lift', ['Space']), ok: b('Lift', ['Enter']), back: b('Back', ['Backspace']), y1: b('-'), rb: b('Lift'), lb: b('Lift'), kz: b('Near left', ['KeyZ']), km: b('Near right', ['KeyM']), kp: b('Far right', ['KeyP']), kq: b('Far left', ['KeyQ']), pause: b('Pause', ['Escape']),
    a2: b('Lift', [], 2), x2: b('-', [], 2), b2: b('-', [], 2), y2: b('-', [], 2), r2: b('Lift', [], 2), l2: b('Lift', [], 2), a3: b('Lift', [], 3), a4: b('Lift', [], 4),
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, days: { enter: enterDays, controls: none }, shop: { enter: enterShop, controls: none }, party: { enter: enterParty, controls: none }, play: { enter: enterPlay, controls: none }, result: { enter: enterResult, controls: none } },
});

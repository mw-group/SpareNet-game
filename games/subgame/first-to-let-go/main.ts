// First to Let Go: a chore nobody wants, a jar that fills with candy, and everybody holds on. Whoever lets go first gets the candy and has to go.
//
// rules.ts   the night without a screen: dread, candy, who lets go when, ten houses, the shop
// words.ts   every word, three languages      sounds.ts  names of the sounds
// pop.ts     flat inks, thick lines, printed dots      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress
// play.ts    a night, alone or with up to six people      pages.ts   title, houses, cupboard, party, landlord's list, wall, morning after
// Proof after a change of rules: node check-nights.mjs 200.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterHouses, enterList, enterParty, enterResult, enterShop, enterTitle, enterWall } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = [], player?: 1 | 2 | 3 | 4): ActionDef => ({ kind: 'button', label, keys, player });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/sign-en.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB. Two people can share one pad with its shoulder buttons.
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, a1: b('Hold'), x1: b('-'), back: b('Back', ['Backspace']), y1: b('-'), rb: b('Hold'), lb: b('Hold'),
    space: b('Hold', ['Space']), ok: b('Hold', ['Enter']), ka: b('Hold', ['KeyA']), kf: b('Hold', ['KeyF']), kj: b('Hold', ['KeyJ']), ks: b('Hold', ['Semicolon']), pause: b('Pause', ['Escape']),
    a2: b('Hold', [], 2), x2: b('-', [], 2), b2: b('-', [], 2), y2: b('-', [], 2), r2: b('Hold', [], 2), l2: b('Hold', [], 2), a3: b('Hold', [], 3), x3: b('-', [], 3), b3: b('-', [], 3), y3: b('-', [], 3), r3: b('Hold', [], 3), l3: b('Hold', [], 3), a4: b('Hold', [], 4),
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, houses: { enter: enterHouses, controls: none }, shop: { enter: enterShop, controls: none }, party: { enter: enterParty, controls: none }, list: { enter: enterList, controls: none }, wall: { enter: enterWall, controls: none }, play: { enter: enterPlay, controls: none }, result: { enter: enterResult, controls: none } },
});

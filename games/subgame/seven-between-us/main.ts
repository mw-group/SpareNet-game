// Seven Between Us: one street, seven corks for everybody. A missed shot hands the cork to somebody else.
//
// rules.ts   a street without a screen: corks, people, donkey, train      towns.ts   fourteen towns, three streets each
// words.ts   every word, three languages                                  sounds.ts  names of the sounds
// px.ts      squared paper      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress      scene.ts  what a street looks like
// play.ts    a street in play   pages.ts   title, towns, shop, wall of hats, hat day, reckoning
// Proof after a change of rules or towns: node check-streets.mjs whole 12; node check-streets.mjs fair 10.
import { defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterFair, enterMap, enterResult, enterShop, enterTitle, enterWall } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const;
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: {
    move: { kind: 'stick', label: 'Walk', keys: 'both' }, aim: { kind: 'stick', label: 'Aim', keys: 'none' },
    roll: { kind: 'button', label: 'Roll', keys: ['Space'] }, pop: { kind: 'button', label: 'Pop', keys: ['KeyJ', 'Enter'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, y: { kind: 'button', label: '-', keys: [] }, rb: { kind: 'button', label: 'Pop', keys: [] }, lb: { kind: 'button', label: '-', keys: [] }, rt: { kind: 'button', label: 'Pop', keys: [] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, map: { enter: enterMap, controls: none }, shop: { enter: enterShop, controls: none }, wall: { enter: enterWall, controls: none }, fair: { enter: enterFair, controls: none }, play: { enter: enterPlay, controls: none }, result: { enter: enterResult, controls: none } },
});

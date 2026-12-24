// One Lap Later: beans that miss go round the little planet and come back from behind, hotter with every half lap.
//
// rules.ts   the planet without a screen: beans, bugs, great ones, parts      planets.ts  the twelve planets
// words.ts   every word, three languages                                      sounds.ts   names of the sounds
// cut.ts     scissors and paper      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress      scene.ts  what the planet looks like while it turns
// play.ts    a planet in play        pages.ts    title, star map, workshop, result
// Proof after a change of rules or planets: node check-planets.mjs 10; node check-planets.mjs endless.
import { defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterMap, enterResult, enterShop, enterTitle } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B.
  actions: {
    move: { kind: 'stick', label: 'Walk', keys: 'both' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] }, fire: { kind: 'button', label: 'Shoot', keys: ['KeyJ', 'Enter'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: 'none' }, map: { enter: enterMap, controls: 'none' }, shop: { enter: enterShop, controls: 'none' }, play: { enter: enterPlay, controls: 'none' }, result: { enter: enterResult, controls: 'none' } },
});

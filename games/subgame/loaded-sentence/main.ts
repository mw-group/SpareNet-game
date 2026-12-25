// Loaded Sentence: the ammunition belt is a sentence of word cards, read from left to right. Order decides how hard it hits.
//
// rules.ts   cards, how a sentence is read, books, prices, small tasks      fight.ts   one page as numbers, all foes and authors      check-sentence.mjs  proof of both
// flow.ts    what comes after what     page.ts   the fight on the screen     desk.ts   choosing and ordering words     pages.ts   title, shelf, talk, shop, album, ends
// words.ts   every word, three languages     riso.ts  two-colour print     art.ts  every picture, drawn by program until a file replaces it     kit.ts  writing, cards, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { enterDesk } from './desk';
import { H, W } from './kit';
import { enterPage } from './page';
import { enterAlbum, enterLimits, enterOver, enterRule, enterShelf, enterShop, enterTalk, enterTitle } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B.
  actions: { move: { kind: 'stick', label: 'Walk; choose', keys: 'both' }, roll: b('Roll, choose', ['Space']), reload: b('Reload; hold a word back', ['KeyR']), back: b('Back', ['Backspace']), ok: b('Choose', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, shelf: { enter: enterShelf, controls: none }, talk: { enter: enterTalk, controls: none }, desk: { enter: enterDesk, controls: none }, page: { enter: enterPage, controls: none }, over: { enter: enterOver, controls: none }, shop: { enter: enterShop, controls: none }, album: { enter: enterAlbum, controls: none }, limits: { enter: enterLimits, controls: none }, rule: { enter: enterRule, controls: none } },
});

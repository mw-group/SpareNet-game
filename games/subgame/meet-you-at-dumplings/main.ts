// Meet You at the Dumplings: everybody says where he goes, then everybody decides where he really goes.
//
// rules.ts  stalls, twenty habits, eleven nights     check-nights.mjs  proof by simulated players
// evening.ts  one evening of eight rounds     pages.ts  title, nights, swapping, neighbours, friends, results, the end     words.ts  all words
// cut.ts  scissors and red paper     art.ts  every picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { enterPlay } from './evening';
import { H, W } from './kit';
import { enterDone, enterEnd, enterFolk, enterFriends, enterShop, enterTitle, enterTown } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-zh.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B.
  actions: { move: { kind: 'stick', label: 'Choose a stall', keys: 'both' }, ok: b('Say, go', ['Enter', 'Space']), book: b('Notebook', ['KeyB', 'Tab']), back: b('Back', ['Backspace']), pause: b('Pause', ['Escape']), s1: b('Dumplings', ['Digit1']), s2: b('Noodles', ['Digit2']), s3: b('Sweet soup', ['Digit3']), s4: b('The pot', ['Digit4']), s5: b('Sweet potato', ['Digit5']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, town: { enter: enterTown, controls: none }, shop: { enter: enterShop, controls: none }, folk: { enter: enterFolk, controls: none }, friends: { enter: enterFriends, controls: none }, play: { enter: enterPlay, controls: none }, done: { enter: enterDone, controls: none }, end: { enter: enterEnd, controls: none } },
});

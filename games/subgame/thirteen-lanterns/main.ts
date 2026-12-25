// Thirteen Lanterns: a teacher walks twelve children home at night. At the first bend there are thirteen, and all of them are from the class.
//
// rules.ts  children, ten ways to look, nights, how an evening is dealt     check-nights.mjs  proof by simulated teachers
// run.ts  the evening that is being walked     road.ts  the road, the roll book     stop.ts  the ten kinds of stops     stone.ts  the stone at the pass, home, the last night
// pages.ts  title, school, shop, diaries, old roll books     words.ts, diaries.ts, books.ts  all words
// lacquer.ts  lacquer, gold powder, mother-of-pearl     art.ts  every picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterBooks, enterDiaries, enterSchool, enterShop, enterTitle } from './pages';
import { enterRoad } from './road';
import { MUSIC, SOUNDS } from './sounds';
import { enterEnd, enterHome, enterLast, enterStone } from './stone';
import { enterStop } from './stop';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Walk, move the light', keys: 'both' }, ok: b('Stop here, choose', ['Enter', 'Space']), call: b('Roll call', ['Digit1', 'KeyR']), back: b('Back', ['Backspace']), book: b('Roll book', ['Tab', 'KeyB']), talk: b('Talk', ['KeyE']), candy: b('Give a sweet', ['KeyC']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, school: { enter: enterSchool, controls: none }, shop: { enter: enterShop, controls: none }, diaries: { enter: enterDiaries, controls: none }, books: { enter: enterBooks, controls: none }, road: { enter: enterRoad, controls: none }, stop: { enter: enterStop, controls: none }, stone: { enter: enterStone, controls: none }, home: { enter: enterHome, controls: none }, last: { enter: enterLast, controls: none }, end: { enter: enterEnd, controls: none } },
});

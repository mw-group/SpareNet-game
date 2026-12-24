// A Minute Later: everybody walks a round, one place a minute. Turn the little clocks at the doors and let some people leave later, until the ones who always miss each other meet.
//
// walk.ts    how a morning goes, who meets whom, counting every way, mornings by dice      days.ts  the twenty-eight mornings
// lines.ts   what they say when they meet     words.ts  every other word, three languages     sounds.ts  names of the sounds
// facet.ts   solids of flat facets            art.ts    every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress   street.ts the town on the screen, drawn from the time alone
// morning.ts one morning                      pages.ts  title, the house of mornings, things for the town, the end
// Proof after a change of mornings or lines: node check-days.mjs.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterMorning } from './morning';
import { enterEnd, enterHouse, enterTitle, enterTown } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, sign: { ja: 'fonts/body-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Choose a person, turn the clock', keys: 'arrows' }, a1: b('Let it be morning, choose', ['Space']), undo: b('One step back', ['KeyZ']), back: b('Back', ['Backspace']), pair: b('Choose a second person', ['KeyX', 'Tab']), later: b('Time forward', ['KeyD']), early: b('Time back', ['KeyA']), tie: b('Tie two clocks', ['KeyC']), ok: b('Choose', ['Enter']), more: b('A minute later', ['WheelUp']), less: b('A minute earlier', ['WheelDown']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, house: { enter: enterHouse, controls: none }, morning: { enter: enterMorning, controls: none }, town: { enter: enterTown, controls: none }, end: { enter: enterEnd, controls: none } },
});

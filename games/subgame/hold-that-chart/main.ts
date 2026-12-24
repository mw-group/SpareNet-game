// Hold That Chart: three charts a morning. Pull each one honest, ask the reporter, decide about the headline; in the evening the neighbours stand in front of the board.
//
// charts.ts  what a chart is, its look for every position of the handles, right or wrong     thirty.ts  the thirty charts     daily.ts  charts made by dice
// words.ts   every word, three languages      sounds.ts  names of the sounds
// gouache.ts poster paint and dry brush       art.ts     every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress   plate.ts   a chart on the screen
// desk.ts    the desk where charts are changed      board.ts   the board in the street      pages.ts  title, days, old pages, neighbours, drawing it loud
// Proof after a change of charts: node check-charts.mjs.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { enterBoard } from './board';
import { enterDesk } from './desk';
import { H, W } from './kit';
import { enterDays, enterDrawer, enterTitle, enterTurns, enterWall } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B.
  actions: { move: { kind: 'stick', label: 'Move', keys: 'arrows' }, a1: b('Choose, hold a handle', ['Space']), tab: b('Next handle', ['Tab', 'KeyX']), back: b('Back', ['Backspace']), ok: b('Choose', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, days: { enter: enterDays, controls: none }, desk: { enter: enterDesk, controls: none }, board: { enter: enterBoard, controls: none }, wall: { enter: enterWall, controls: none }, drawer: { enter: enterDrawer, controls: none }, turns: { enter: enterTurns, controls: none } },
});

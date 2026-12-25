// Made to Spin: a skirt is cut from four choices, and only its movement counts: how it opens, runs on, floats, lies on the floor.
//
// rules.ts   how a skirt moves, the twelve dances, points, prices     check-skirts.mjs   proof: the table of the plan, simulated tailors
// motion.ts  a dance as a pure function of time     figure.ts  dancers, skirts, prints, the yellow fans     marker.ts  markers and ink     view.ts  the sheet they are drawn on
// room.ts    the workroom: try, rehearse, look, change     pages.ts  title, dances, patterns, performance, result, rail, after the curtain     words.ts  every word
// art.ts     every fixed picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterDances, enterDone, enterDye, enterEnd, enterMore, enterOwn, enterRail, enterRoom, enterShow, enterTitle } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-zh.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, right and left shoulder.
  actions: {
    move: { kind: 'stick', label: 'Choose, change', keys: 'both' }, tune: { kind: 'stick', label: 'Change', keys: 'none', axes: 'horizontal' }, ok: b('Rehearse, choose', ['Enter', 'Space']), perform: b('Perform', ['KeyF']), back: b('Back', ['Backspace']), last: b('Skirt before', ['KeyR']), viewR: b('Turn the view', ['KeyE']), viewL: b('Turn the view back', ['KeyQ']), pause: b('Pause', ['Escape']),
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, dances: { enter: enterDances, controls: none }, play: { enter: enterRoom, controls: none }, dye: { enter: enterDye, controls: none }, show: { enter: enterShow, controls: none }, done: { enter: enterDone, controls: none }, rail: { enter: enterRail, controls: none }, more: { enter: enterMore, controls: none }, own: { enter: enterOwn, controls: none }, end: { enter: enterEnd, controls: none } },
});

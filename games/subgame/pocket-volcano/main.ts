// Hold It, Little Volcano: a hand-sized volcano on a cake stand breathes in once a minute. Few breaths let go make a beach, many make a cliff, very many an island far out; fourteen residents each want another kind of place.
//
// rules.ts   the slopes, three ways of letting go, who wants what, who is seated where, the sea; check.mjs plays it with three kinds of players
// state.ts   what is saved, and the minutes that pass while the game is closed; lines.ts the twenty lines (make-lines.mjs)
// view.ts    the island as a cut cake with residents, boat and weather; blow.ts holding and letting go; island.ts one visit
// rooms.ts   title, album, other islands, lines to copy, the last evening
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; words.ts all words; sounds.ts sounds (sound-make.py)

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { islandScene } from './island';
import { albumScene, endScene, lineScene, moreScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'arrows' }, blow: { kind: 'button', label: 'Hold', keys: ['Space'] }, takeL: { kind: 'button', label: 'Carry left', keys: ['KeyQ'] }, takeR: { kind: 'button', label: 'Carry right', keys: ['KeyE'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] }, sideL: { kind: 'button', label: 'Left slope', keys: ['KeyA'] }, sideR: { kind: 'button', label: 'Right slope', keys: ['KeyD'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, island: { enter: islandScene, controls: 'none' }, album: { enter: albumScene, controls: 'none' }, more: { enter: moreScene, controls: 'none' }, line: { enter: lineScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});

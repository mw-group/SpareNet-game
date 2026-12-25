// Long Rope Lane: those who jump the rope and those who turn it are the same children, taking turns within one song.
//
// rules.ts    bars, rope passes, fourteen cards, ten tricks, points, the computer's children, the twelve lanes; check.mjs proves and simulates
// play.ts     one song at the rope: beat band, buttons, cards; two at one machine as well; hundred.ts a hundred turns together
// figures.ts  the children made of parts, and the rope whose angle comes from the beat; street.ts the twelve places
// rooms.ts    title, hopscotch map, sticker stall, notebook, points, last evening; state.ts what is saved
// art.ts      every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts      colours, buttons and their focus; words.ts all words; sounds.ts sounds and songs (sound-make.py)

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { hundredScene } from './hundred';
import { ropeScene } from './play';
import { bookScene, endScene, mapScene, resultScene, shopScene, titleScene, twoScene } from './rooms';
import { SOUNDS } from './sounds';

const key = (label: string, code: string): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: [code] });
export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  // The order gives the gamepad its buttons: A jumps, X is the first trick (or hides a card), B ducks, Y and the shoulder are the other tricks.
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'arrows' }, space: key('Jump', 'Space'), t1: key('Trick 1', 'KeyX'), down: key('Duck', 'ArrowDown'), t2: key('Trick 2', 'KeyC'), t3: key('Trick 3', 'KeyV'), menu: key('Back', 'Escape'), ok: key('OK', 'Enter'), up: key('Jump', 'ArrowUp'), left: key('Left', 'ArrowLeft'), right: key('Right', 'ArrowRight'), keyW: key('Jump', 'KeyW'), keyS: key('Duck', 'KeyS'), keyA: key('Left', 'KeyA'), keyD: key('Right', 'KeyD') },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, rope: { enter: ropeScene, controls: 'none' }, result: { enter: resultScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, book: { enter: bookScene, controls: 'none' }, friends: { enter: twoScene, controls: 'none' }, hundred: { enter: hundredScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});

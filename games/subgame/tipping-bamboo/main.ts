// The Bamboo Tips Over: water falls a spoon a second; bamboo, stones and bowls make a clock of it.
//
// rules.ts     water, wishes and moss without any picture; check-garden.mjs runs all of it
// art.ts       every picture (painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// board.ts     one stream on the screen; corner.ts a corner with its wish, today's wish, the free garden
// garden.ts    title, the garden from above, the shelf with the twelve things, the tea room
// kit.ts       colours, buttons and their focus; state.ts what is saved and how moss grows; words.ts all words
// sounds.ts    sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { cornerScene } from './corner';
import { gardenScene, goodsScene, teaScene, titleScene } from './garden';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title.ttf' }, body: 'body.ttf' } },
  actions: {
    walk: { kind: 'stick', label: 'Move', keys: 'both' },
    use: { kind: 'button', label: 'OK', keys: ['Enter', 'KeyE'] }, back: { kind: 'button', label: 'Back', keys: ['Escape'] },
    hurry: { kind: 'button', label: 'Hurry', keys: ['Space'] }, remove: { kind: 'button', label: 'Take out', keys: ['Backspace', 'Delete'] },
    // The engine's own names: 'Dash' is the minus key, 'NumPlus' and 'NumSubtract' are on the number pad.
    more: { kind: 'button', label: '+', keys: ['Equal', 'NumPlus', 'WheelUp'] }, fewer: { kind: 'button', label: '-', keys: ['Dash', 'NumSubtract', 'WheelDown'] },
    undo: { kind: 'button', label: 'Undo', keys: ['KeyZ'] },
    tool1: { kind: 'button', label: '1', keys: ['Digit1'] }, tool2: { kind: 'button', label: '2', keys: ['Digit2'] }, tool3: { kind: 'button', label: '3', keys: ['Digit3'] }, tool4: { kind: 'button', label: '4', keys: ['Digit4'] },
  },
  start: 'title',
  // Everything can be touched, so no pads are drawn on phones.
  scenes: { title: { enter: titleScene, controls: 'none' }, garden: { enter: gardenScene, controls: 'none' }, corner: { enter: cornerScene, controls: 'none' }, goods: { enter: goodsScene, controls: 'none' }, tea: { enter: teaScene, controls: 'none' } },
});

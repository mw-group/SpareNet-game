// The Crows Remember: dress three scarecrows every morning, so that thieves fly off and helpers stay. Birds get used to whatever they see.
// Files: rules.ts (clothes, birds, a year; lived through by check-year.mjs), store.ts (what is kept, how a day is settled), play.ts (morning, noon, evening), pages.ts (title, market, notebook, parade), words.ts (all texts), art.ts and crayon.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { bookScene, marketScene, paradeScene, titleScene } from './pages';
import { fieldScene } from './play';
import { SOUNDS } from './sounds';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { field: 'sfx/field.mp3', evening: 'sfx/evening.mp3', parade: 'sfx/parade.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'arrows' }, use: key('Put on', 'Space'), next: key('Next field', 'KeyE'), prev: key('Last field', 'KeyQ'), undo: key('As it was', 'KeyZ'), back: key('Menu', 'Escape'), go: key('Begin the day', 'Enter'), try: key('Press', 'Enter') },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, field: { enter: fieldScene, controls: 'none' }, market: { enter: marketScene, controls: 'none' }, book: { enter: bookScene, controls: 'none' }, parade: { enter: paradeScene, controls: 'none' } },
});

// The Coat That Stayed: one garment, eight owners. Three pieces of work for each; what is cut off comes back only at a price.
// Files: rules.ts (measures, crafts, wishes, the family generator; proved by check-coats.mjs), store.ts (what is kept, people and garments), play.ts (workshop, photograph), pages.ts (title, rail, album, shop, own family), words.ts (all texts), art.ts and sketch.ts (everything painted), kit.ts, sounds.ts.
import { defineGame } from '../../../engine/api/core';
import { FILES, H, W } from './art';
import { albumScene, homeScene, shelfScene, shopScene, titleScene } from './pages';
import { deskScene } from './play';
import { SOUNDS } from './sounds';

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: {
    images: FILES, sounds: SOUNDS, music: { work: 'sfx/work.mp3', album: 'sfx/album.mp3' },
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'arrows' }, use: key('Do this work', 'Space'), undo: key('Undo', 'KeyZ'), back: key('Menu', 'Escape'), go: key('Snip the thread', 'Enter'), album: key('Album', 'Tab', 'KeyB'), try: key('Press', 'Enter') },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, shelf: { enter: shelfScene, controls: 'none' }, desk: { enter: deskScene, controls: 'none' }, album: { enter: albumScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, home: { enter: homeScene, controls: 'none' } },
});

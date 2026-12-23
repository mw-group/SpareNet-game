// Bramblepost, the look: every picture with its size on the flat screen, colours, the style of buttons and panels, the
// models. How each picture was asked for: ../art-tool/manifests/bramblepost.json; models: blender/.

import type { SkinStyle, TouchButtonStyle } from '../../../engine/api/skin';

export const W = 1280, H = 720;
export const INK = '#3d2a24', CREAM = '#fff6e0', GOLD = '#ffd25a', RED = '#c23a22', DUST = '#7d6656', EDGE_COLOR = '#2a1b1c';

/** Pictures of the flat screen: width and height. */
export const SIZES: Record<string, [width: number, height: number]> = {
  seal: [96, 96], 'seal-off': [96, 96], stamp: [96, 96], letter: [96, 96], bird: [96, 96], 'btn-map': [96, 96], 'btn-menu': [96, 96],
  'do-jump': [96, 96], 'do-light': [96, 96], 'do-dodge': [96, 96], 'do-heavy': [96, 96], 'do-horn': [96, 96], 'do-use': [96, 96],
  'm-box': [64, 64], 'm-hero': [64, 64], 'm-goal': [64, 64], title: [1280, 720], map: [600, 600], map2: [600, 600], map3: [600, 600], map4: [600, 600], map5: [600, 600], mist: [256, 256],
};
const OTHER = ['btn-red', 'btn-blue', 'btn-paper', 'panel', 'plate', 'talk', 'grain', 'waves', 'shadow', 'cloud-a', 'cloud-b', 'cloud-c'];
/** The ground's four pictures, made by make-ground.mjs. */
const GROUND = ['g-grass', 'g-earth', 'g-rock', 'g-sand'];
export const IMAGES: Record<string, string> = {};
for (const n of [...Object.keys(SIZES), ...OTHER]) IMAGES[n] = n + '.png';
for (const n of [...GROUND, 'g-snow']) IMAGES[n] = n + '.jpg';
/** One picture per land for everything in its blocks that has a texture; made by make-models.mjs. */
for (const land of [1, 2, 3, 4, 5]) IMAGES['sheet' + land] = `sheet${land}.jpg`;

export const MODELS: Record<string, string> = {};
const add = (list: string): string[] => list.split(' ').map((n) => { MODELS[n] = n + '.glb'; return n; });
const tiles = (tag: string): string[] => { const out: string[] = []; for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) for (const l of 'amb') out.push(`land${tag}-${i}${j}${l}`); return add(out.join(' ')); };
/** What every land needs. */
const COMMON = [...add('hero thornling kite horn fern reed tuft briar snag rock-a rock-b rock-c pier fence sign hay chest chest-open letterbox heart bloom gate bird wing far-snag far-rock-c far-pier far-gate far-briar m5-rose'), ...GROUND, 'waves', 'shadow', 'cloud-a', 'cloud-b', 'cloud-c'];
/** What only one land needs; it is given back on the way into another. */
export const LANDS: Record<number, string[]> = {
  1: ['map', 'sheet1', ...tiles(''), ...add('odila tobit pim hanne runa ansgar maren stump oak pine birch old bush wheat cabbage mead dummy flower-a flower-b flower-c house-a house-b house-c station mill sails tower light wall-long wall-low wall-end pillar stub plinth hall hall-roof menhir well cart stall hut crate bridge bell bell-cup door-hall far-oak far-pine far-birch far-house-a far-house-b far-house-c far-station far-hut far-old far-tower far-hall far-mill far-sails far-light far-wall-long far-wall-end far-bridge')],
  2: ['map2', 'sheet2', 'mist', ...tiles('2'), ...add('m2-berthe m2-ebba m2-nils m2-orlo m2-goat m2-crab m2-lantern m2-spark m2-house-a m2-house-b m2-winder m2-wheel m2-mouth m2-tub m2-tub-full m2-rail m2-crane m2-saw m2-gatepost m2-slab-a m2-slab-b m2-slab-c m2-heap m2-peat m2-lamp m2-flame m2-gorse m2-bent m2-heather-a m2-heather-b m2-cotton m2-wall-long m2-wall-low m2-wall-end m2-pier m2-trough m2-sluice m2-sluice-wheel m2-board m2-pump m2-beam m2-far-house-a m2-far-house-b m2-far-bent m2-far-slab-a m2-far-slab-c m2-far-heap m2-far-wall-long m2-far-wall-end m2-far-winder m2-far-wheel m2-far-pump m2-far-mouth m2-far-gatepost m2-far-crane')],
  3: ['map3', 'sheet3', ...tiles('3'), ...add('m3-femke m3-joost m3-mirre m3-crab m3-gull m3-house-a m3-house-b m3-seamark m3-bell m3-jetty m3-rowboat m3-oar m3-wreck m3-net m3-buoy m3-trap m3-shells m3-snail m3-drift m3-pine m3-dune m3-weed m3-stack-a m3-stack-b m3-stack-c m3-wall-long m3-wall-low m3-wall-end m3-gate m3-room m3-shutter m3-wheel m3-stake m3-tidepost m3-roll m3-far-house-a m3-far-house-b m3-far-pine m3-far-seamark m3-far-gate m3-far-stack-a m3-far-jetty m3-far-wreck m3-far-stack-b m3-far-wall-long m3-far-wall-end m2-ebba m2-peat')],
  4: ['map4', 'sheet4', 'g-snow', ...tiles('4'), ...add('m4-halvar m4-signe m4-tove m4-boar m4-owl m4-page m4-snowman m4-house-a m4-house-b m4-station m4-bullwheel m4-sock m4-cabin m4-mast m4-lever m4-lever-base m4-wall-long m4-wall-low m4-wall-end m4-pillar m4-gate m4-fall m4-icicles m4-rock-a m4-rock-b m4-rock-c m4-cairn m4-flags m4-whirl m4-whirl-sails m4-sled m4-fence m4-fir m4-drift m4-tuft m4-star m4-peaks m4-far-house-a m4-far-house-b m4-far-station m4-far-mast m4-far-gate m4-far-rock-a m4-far-rock-b m4-far-wall-long m4-far-wall-end m4-far-fall m4-far-fir crate bell bell-cup')],
  5: ['map5', 'sheet5', ...tiles('5'), ...add('odila m5-jorun stump m2-crab m2-lantern m2-spark m3-crab m3-gull m4-boar m4-owl m5-page m5-arm m5-heart m5-thorn m5-front m5-hand m5-wall-long m5-wall-low m5-wall-end m5-wall-high m5-pillar m5-arch m5-floor m5-gallery m5-shelf m5-shelf-low m5-desk m5-chute m5-trolley m5-heap-a m5-heap-b m5-loose m5-letter m5-tree m5-sapling m5-grass m5-root-a m5-root-b m5-root-c m5-oldest m5-far-front m5-far-shelf m5-far-heap-b m5-far-root-a m5-far-root-b m5-far-root-c m5-far-arch m5-far-wall-long m5-far-wall-high m5-far-wall-end m5-far-tree')],
};
/** Models that carry their light in their texture: nothing is shaded on top of it. */
export const PAINTED = new Set(('house-a house-b house-c station hut stall tower hall hall-roof door-hall mill sails light oak pine birch old snag briar bush '
  + 'wall-long wall-low wall-end pillar stub plinth menhir rock-a rock-b rock-c bridge pier fence sign gate '
  + 'letterbox chest chest-open crate cart well bell bell-cup dummy kite horn heart bird wing m2-house-a m2-house-b m2-winder m2-wheel m2-pump m2-beam m2-mouth m2-gatepost m2-crane m2-tub m2-tub-full m2-rail m2-saw m2-lamp m2-flame m2-trough m2-sluice m2-board m2-sluice-wheel m2-wall-long m2-wall-end m2-wall-low m2-pier m2-slab-a m2-slab-b m2-slab-c m2-heap m2-peat m2-bent m2-gorse m2-heather-a m2-heather-b m2-cotton '
  + 'm3-house-a m3-house-b m3-seamark m3-gate m3-room m3-shutter m3-wheel m3-bell m3-stack-a m3-stack-b m3-stack-c m3-wall-long m3-wall-end m3-wall-low m3-snail m3-shells m3-drift m3-jetty m3-wreck m3-rowboat m3-oar m3-net m3-buoy m3-roll m3-tidepost m3-stake m3-trap m3-pine m3-dune m3-weed '
  + 'm4-house-a m4-house-b m4-station m4-cabin m4-mast m4-bullwheel m4-sock m4-cairn m4-fall m4-gate m4-icicles m4-peaks m4-pillar m4-rock-a m4-rock-b m4-rock-c m4-wall-end m4-wall-long m4-wall-low m4-fence m4-flags m4-lever-base m4-lever m4-sled m4-snowman m4-star m4-whirl-sails m4-whirl m4-drift m4-fir m4-tuft m5-arch m5-floor m5-front m5-gallery m5-hand m5-pillar m5-stairs m5-wall-end m5-wall-high m5-wall-long m5-wall-low m5-chute m5-desk m5-heap-a m5-heap-b m5-letter m5-loose m5-shelf-low m5-shelf m5-trolley m5-grass m5-oldest m5-root-a m5-root-b m5-root-c m5-sapling m5-tree m5-rose tuft mead flower-a flower-b flower-c wheat cabbage fern reed hay bloom').split(' ').flatMap((n) => [n, n.replace(/^(m\d-)?/, '$1far-')]));
/** Not needed for the title: fetched while it is shown, or on the way into a land. */
export const needs = (land: number): string[] => [...COMMON, ...(LANDS[land] ?? LANDS[1])];
export const LATER = [...COMMON, ...Object.values(LANDS).flat()];

/** The files hold three pixels for every pixel on screen. */
const cut = (l: number, t: number, r: number, b: number): [number, number, number, number] => [l * 3, t * 3, r * 3, b * 3];
const button = (image: string) => ({ image, inset: cut(46, 42, 46, 44), scale: 1 / 3, press: 'shrink' as const, sound: 'tap', text: { size: 30, color: CREAM, outline: { color: EDGE_COLOR, width: 4 } } });
const touch = (icon: string): TouchButtonStyle => ({ image: icon, label: '', press: 'shrink' });

export const STYLE: SkinStyle = {
  font: 'sign',
  button: button('btn-paper'),
  buttons: { red: button('btn-red'), blue: button('btn-blue') },
  panel: { image: 'panel', inset: cut(52, 52, 52, 52), scale: 1 / 3 },
  panels: { plate: { image: 'plate', inset: cut(34, 30, 34, 30), scale: 1 / 3 }, talk: { image: 'talk', inset: cut(40, 40, 40, 40), scale: 1 / 3 } },
  dialog: { title: { color: INK }, text: { color: INK } },
  controls: {
    buttons: { jump: touch('do-jump'), light: touch('do-light'), dodge: touch('do-dodge'), heavy: touch('do-heavy'), horn: touch('do-horn') },
    stick: { base: { color: '#1a203644', color2: '#1a203644', border: { color: '#fff6e088', width: 4 }, gloss: 0 }, knob: { color: '#4f86c6', color2: '#2f5e9c', border: { color: '#fff6e0', width: 3 }, gloss: 0.3 } },
    alpha: 0.84,
  },
};

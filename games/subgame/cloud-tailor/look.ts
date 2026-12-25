// The Tailor Above the Clouds, the look: every picture with its size on screen.
// How each one was asked for: list.py, which writes ../art-tool/manifests/cloud-tailor.json.
import { GARMENTS } from './wardrobe';

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  title: [860, 1584], paper: [360, 360],
  'btn-blue': [270, 92], 'btn-coral': [270, 92], 'btn-cream': [270, 92],
  knob: [90, 90], 'knob-off': [90, 90], basket: [240, 240],
  'i-dice': [110, 110], 'i-camera': [110, 110], 'i-tuck': [110, 110], 'i-none': [110, 110],
};
/** The guests who have a figure of their own, and the places they go to. */
const PEOPLE = ['linnet', 'baltasar', 'imara', 'teo', 'halla', 'wen', 'oskar', 'suzu', 'kofi', 'ren', 'priya', 'veshka'];
const SCENES = ['bg-shop', 'bg-fit', 'at-ridge', 'at-orchard', 'at-concert', 'at-hill', 'at-beach', 'at-glasshouse', 'at-market', 'at-tram', 'at-moon', 'at-kites', 'at-airship'];
for (const s of SCENES) SIZES[s] = [860, 1584];

/** How much of each edge stays as it is when a picture is stretched, in units of the screen: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  paper: [34, 34, 34, 34], 'btn-blue': [25, 25, 25, 25], 'btn-coral': [25, 25, 25, 25], 'btn-cream': [25, 25, 25, 25],
};
/** Screen units per pixel of the file. */
export const FINE: Record<string, number> = { paper: 0.24, 'btn-blue': 0.2, 'btn-coral': 0.2, 'btn-cream': 0.2 };

const MASKS = GARMENTS.flatMap((g) => (g.back ? [g.id, g.id + '-back'] : [g.id]));
export const MOTIFS = ['flower', 'leaf', 'bird', 'star', 'cloud', 'fish', 'wave'];

export const IMAGES: Record<string, string> = {};
for (const n of Object.keys(SIZES)) IMAGES[n] = n + '.png';
for (const m of MASKS) IMAGES[m] = 'wear/' + m + '.png';
for (const g of GARMENTS) IMAGES['th-' + g.id] = 'thumb/' + g.id + '.png';
for (const g of PEOPLE) IMAGES['who-' + g] = 'who/' + g + '.png';
for (const m of MOTIFS) IMAGES['k-' + m] = 'k-' + m + '.png';

export const HAVE = new Set(Object.keys(IMAGES));
/** What the title needs; the rest is loaded while the player looks at it. */
const FIRST = ['title', 'paper', 'btn-blue', 'btn-coral', 'btn-cream'];
export const LATER = Object.keys(IMAGES).filter((n) => !FIRST.includes(n));
/** Needed as soon as somebody is dressed. */
export const FITTING = ['bg-fit', 'knob', 'knob-off', 'i-dice', 'i-tuck', 'i-none', ...GARMENTS.map((g) => 'th-' + g.id), ...MOTIFS.map((m) => 'k-' + m)];

// Colours, files, and the light of the day. The models are made in Blender: blender/land.py, props.py, things.py, people.py.
import type { Mood } from '../../../engine/api/stage3d';
import { CROP_IDS, CURIOS, FISH_IDS, PEOPLE, type Season, type Weather, type Who } from './data';

export const W = 540, H = 960;
export const PAL = { ink: '#3b2f3a', soft: '#7d6a62', paper: '#fffaf0', coral: '#e4614a', coralInk: '#7e2a1d', sea: '#2f8aa8', seaInk: '#174a5e', gold: '#ffd766', ok: '#4f9a4a', bad: '#c2503f', light: '#fff3d8', pale: '#b9d3cf' };

const DECOR_NAMES = ['flowers', 'pond', 'scarecrow', 'swing', 'parasol', 'hammock', 'garland', 'telescope', 'birdbath', 'signpost', 'pinwheels', 'castle'].map((n) => 'x-' + n);
const each = (names: string): string[] => names.split(' ');
export const PROPS = [
  ...[0, 1, 2, 3].flatMap((s) => ['leaf' + s, 'bush' + s, 'tuft' + s, 'edge' + s, 'posy' + s]), 'pebble', ...CROP_IDS.map((c) => 'c-' + c), ...each('wood stone rope glass curio clam crab kelp').map((n) => 'd-' + n), ...DECOR_NAMES,
  ...each('pine0 pine3 rock reed hut oto shed guest stall glass pump vane bath board bench lamp well0 well1 bed0 bed1 sprout young fruit oranges pier0 pier1 bridge rowboat bibiboat ferry bell mud0 mud1 frame stump site shrine buoy rod can'),
];
export const FIGURE: Record<Who | 'hero', string> = { ...(Object.fromEntries(PEOPLE.map((w) => [w, w])) as Record<Who, string>), oto: 'p-oto', hero: 'hero' };
export const MODELS: Record<string, string> = Object.fromEntries([...PROPS, 'land0', 'land1', 'land2', 'land3', ...Object.values(FIGURE)].map((n) => [n, n + '.glb']));
/** Only one of the four grounds is needed at a time. */
export const LATER = ['land0', 'land1', 'land2', 'land3'];
export const LIGHT = { dir: [0.5, -1, 0.45] as [number, number, number], sun: 0.42, ambient: 0.62 };

/** Pictures of things: which sheet and which place on it. */
const GOODS = ['wood', 'stone', 'rope', 'glass', 'clam', 'crab', 'kelp', 'orange', 'coins', 'heart', 'can', 'bell'];
export const SHEETS: Record<string, readonly string[]> = { 'ic-crops': CROP_IDS, 'ic-goods': GOODS, 'ic-fish': FISH_IDS, 'ic-curios': [...CURIOS, 'plaque', 'mallet'], 'ic-decor': DECOR_NAMES, 'ic-faces': [...PEOPLE, 'hero', 'gull', 'cat', 'dog'] };
export const iconOf = (item: string): string => Object.keys(SHEETS).find((s) => SHEETS[s].includes(item)) ?? 'ic-goods';

// ───────── Light ─────────

type Rgb = [number, number, number];
const hex = (c: string): Rgb => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) as Rgb;
const str = (c: Rgb): string => '#' + c.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join('');
const mix = (a: string, b: string, t: number): string => { const p = hex(a), q = hex(b); return str(p.map((v, i) => v + (q[i] - v) * t) as Rgb); };
const times = (a: string, b: string): string => { const p = hex(a), q = hex(b); return str(p.map((v, i) => (v * q[i]) / 255) as Rgb); };

/** Hour, tint of everything, horizon, upper sky. The night is blue but bright enough to see each plant. */
const HOURS: [number, string, string, string][] = [
  [0, '#8c9ad6', '#4a62a8', '#24346f'], [4.5, '#929dd4', '#5a6cb0', '#2c3c7a'], [6.5, '#ffe2cf', '#ffcfb0', '#8fb9e6'], [9, '#ffffff', '#c4ecfa', '#5fb4ee'], [15.5, '#ffffff', '#c4ecfa', '#5fb4ee'],
  [17.5, '#ffdcb4', '#ffc490', '#7fa8dd'], [19, '#cdb0d6', '#d896a8', '#5a62ac'], [20.5, '#98a4da', '#5a6cb0', '#2c3c7a'], [24, '#8c9ad6', '#4a62a8', '#24346f'],
];
/** `far` pushes the haze away, for pictures taken from a long way off. */
export function moodOf(hour: number, weather: Weather, season: Season, far = 1): Mood {
  let i = 0;
  while (i < HOURS.length - 2 && HOURS[i + 1][0] <= hour) i++;
  const [a, b] = [HOURS[i], HOURS[i + 1]], t = (hour - a[0]) / (b[0] - a[0]);
  let tint = mix(a[1], b[1], t), low = mix(a[2], b[2], t), top = mix(a[3], b[3], t);
  const grey = { sun: 0, wind: 0.05, cloud: 0.3, snow: 0.45, rain: 0.6, fog: 0.7 }[weather];
  tint = times(tint, mix('#ffffff', '#cfd6e2', grey));
  low = mix(low, times(low, '#dfe4ea'), grey); top = mix(top, mix(low, '#a9b6c6', 0.5), grey);
  if (season === 2) tint = times(tint, '#fff6e6');
  const fog = weather === 'fog' ? { near: 15, far: 34 } : weather === 'rain' || weather === 'snow' ? { near: 24, far: 70 } : { near: 34, far: 110 };
  const haze = weather === 'fog' ? times('#e6ebee', mix(a[1], b[1], t)) : low;
  return { sky: { top, horizon: haze, bottom: haze }, fog: { color: haze, near: fog.near * far, far: fog.far * far }, tint };
}
export const isDark = (hour: number): boolean => hour >= 18 || hour < 5.7;

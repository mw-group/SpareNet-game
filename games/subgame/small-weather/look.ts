// Small Weather, the look: every picture with its width and height on screen at full size.
// How each one was asked for: make-manifest.py.

const all = (names: string, size: [number, number]): Record<string, [number, number]> => { const out: Record<string, [number, number]> = {}; for (const n of names.split(' ')) out[n] = size; return out; };
const FORMS = 'fair rain thunder snow fog wind glow hail frost storm rainbow stars';
const as = (mark: string): string => FORMS.split(' ').map((n) => mark + n).join(' ');

export const SIZES: Record<string, [width: number, height: number]> = {
  ...all('bg-room bg-night bg-meadow bg-harbour bg-town bg-hill bg-title ' + as('z-'), [720, 1280]),
  'c-wisp': [260, 200], ...all('c-plain c-warm c-cold c-wet c-wild', [340, 260]), ...all(as('w-'), [420, 330]),
  'e-open': [44, 56], 'e-glad': [56, 36], 'e-sleep': [56, 32], 'e-cross': [56, 44], 'm-smile': [52, 28], 'm-open': [56, 48], 'm-oh': [32, 38], 'm-sad': [52, 28], 'm-wave': [60, 26], cheek: [64, 44],
  ...all('f-dew f-tea f-candle f-ice f-fizz f-camomile i-food i-walk i-music i-stroke i-alone i-book', [150, 150]),
  ...all('k-sun k-frost k-dew k-ember k-gust k-feather k-note', [90, 90]), ...all('s-kite s-peg s-button s-compass s-glass', [130, 130]),
  ...all('p-quill p-tam p-rook p-low p-soot', [300, 340]),
  'ui-paper': [360, 240], 'ui-button': [270, 100], 'ui-button-main': [270, 100],
};
/** How much of each edge stays as it is when a plate is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = { 'ui-paper': [50, 50, 50, 50], 'ui-button': [48, 44, 48, 44], 'ui-button-main': [48, 44, 48, 44] };
export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';
/** What the title does not need waits until somebody plays. */
export const LATER = Object.keys(SIZES).filter((n) => /^(bg-|z-|w-|f-|k-|s-|p-|i-)/.test(n) && n !== 'bg-title');
/** Everything the room needs; the places of the walks and the endings are fetched on their own. */
export const ROOM = LATER.filter((n) => !/^(bg-(meadow|harbour|town|hill)|z-|w-)/.test(n));

/** Where the face sits on each cloud: from the middle of the picture, and how big. */
export const FACE: Record<string, [x: number, y: number, size: number]> = {
  'c-wisp': [0, -14, 0.85], 'c-plain': [0, -14, 1], 'c-warm': [0, -14, 1], 'c-cold': [0, 0, 1], 'c-wet': [0, 8, 1], 'c-wild': [0, -6, 1],
  'w-fair': [0, 0, 1.1], 'w-rain': [0, 20, 1.1], 'w-thunder': [0, -48, 1.1], 'w-snow': [0, 0, 1.1], 'w-fog': [0, 0, 1.1], 'w-wind': [55, 0, 1.05],
  'w-glow': [0, 0, 1.1], 'w-hail': [0, 0, 1.1], 'w-frost': [0, 0, 1.1], 'w-storm': [0, 0, 1.05], 'w-rainbow': [0, -40, 1.1], 'w-stars': [0, -20, 1.1],
};

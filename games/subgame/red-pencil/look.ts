// The Red Pencil, the look: every picture with its size on screen. The files are two to three times larger.
// How each one was asked for: ../art-tool/manifests/red-pencil.json.

/** Pictures by name: width and height on screen. */
export const SIZES: Record<string, [width: number, height: number]> = {
  desk: [760, 1400], title: [760, 1400],
  paper: [360, 360], slip: [330, 110], 'btn-night': [270, 92], 'btn-red': [270, 92], 'btn-lit': [270, 92],
  pencil: [420, 60], lamp: [120, 170],
  stand: [200, 300], pot: [190, 170], pudding: [160, 120], chest: [190, 170], mittens: [150, 130], rubbing: [160, 130],
  stool: [170, 160], contract: [160, 130], hollow: [210, 120], rabbit: [220, 200], photo: [150, 150], bell: [220, 240],
  steps: [200, 200], lock: [110, 120], box: [170, 180], tag: [130, 140], log: [130, 120], busdoor: [180, 170], chores: [130, 150], oldphoto: [140, 130],
  edge: [190, 140], study: [130, 110], cold: [180, 170], ledger: [140, 120], wages: [130, 110], crew: [150, 120], bed: [200, 140], basket: [150, 130], newbook: [170, 120],
};
for (const room of ['hall', 'hearth', 'kitchen', 'library', 'upstairs', 'yard', 'store']) SIZES['bg-' + room] = [760, 760];
for (const who of ['tomi', 'genji', 'nao', 'ishimori', 'minase', 'dobashi', 'taichi']) SIZES[who] = SIZES[who + '-b'] = [420, 520];

/** How large people are in a room, and where they stand: alone, or two of them. Pixels from the middle of the picture. */
export const PERSON = 0.5;
export const SPOTS: Record<string, [alone: number, left: number, right: number]> = {
  hall: [-165, -170, 170], hearth: [0, -170, 170], kitchen: [0, -170, 170], library: [0, -170, 170], upstairs: [0, -170, 170], yard: [0, -170, 170], store: [0, -170, 170],
};

/** How much of each edge stays as it is when a picture is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  paper: [60, 60, 60, 60], slip: [28, 28, 28, 28], 'btn-night': [44, 42, 44, 42], 'btn-red': [44, 42, 44, 42], 'btn-lit': [44, 42, 44, 42],
};

/** Screen pixels per pixel of the file, where it is not one third. */
export const FINE: Record<string, number> = { paper: 0.2 };

/** Pictures that are drawn already. */
const DRAWN: string[] = [
  'basket', 'bed', 'bell', 'bg-hall', 'bg-hearth', 'bg-kitchen', 'bg-library', 'bg-store', 'bg-upstairs', 'bg-yard',
  'box', 'btn-lit', 'btn-night', 'btn-red', 'busdoor', 'chest', 'chores', 'cold', 'contract', 'crew',
  'desk', 'dobashi', 'dobashi-b', 'edge', 'genji', 'genji-b', 'hollow', 'ishimori', 'ishimori-b', 'ledger',
  'lock', 'log', 'minase', 'minase-b', 'mittens', 'nao', 'nao-b', 'newbook', 'oldphoto', 'paper',
  'pencil', 'photo', 'pot', 'pudding', 'rabbit', 'rubbing', 'stand', 'steps', 'stool', 'study',
  'tag', 'taichi', 'taichi-b', 'title', 'tomi', 'tomi-b', 'wages',
];

export const IMAGES: Record<string, string> = {};
for (const name of DRAWN) IMAGES[name] = name + '.png';
export const HAVE = new Set(DRAWN);
/** What the title needs; everything else is loaded while the player looks at it. */
const FIRST = ['title', 'desk', 'paper', 'btn-night', 'btn-red', 'btn-lit', 'pencil'];
export const LATER = DRAWN.filter((n) => !FIRST.includes(n));

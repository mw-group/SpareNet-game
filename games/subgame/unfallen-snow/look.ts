// The Unfallen Snow, the look: every picture with its width and height on screen at full size.
// How each one was asked for: ../art-tool/manifests/unfallen-snow.json.

export const SIZES: Record<string, [width: number, height: number]> = {
  // Places. The ones of a chapter are fetched when it is entered.
  'bg-title': [1280, 720], 'bg-house': [1440, 720], 'bg-village': [2160, 720], 'bg-slope': [2160, 720], 'bg-ferry': [2160, 720],
  // The company, without feet: the feet walk by themselves.
  'h-iori': [190, 300], 'h-doran': [230, 330], 'boot-iori': [54, 60], 'boot-doran': [66, 70],
  // People of the villages.
  'n-tove': [170, 250], 'n-kit': [120, 180], 'n-bettan': [170, 250], 'n-osk': [230, 270], 'n-clerk': [160, 260], 'n-hobb': [190, 270], 'n-marn': [170, 250],
  // Faces for the talks.
  'p-iori': [360, 420], 'p-iori-sad': [360, 420], 'p-iori-firm': [360, 420], 'p-doran': [360, 420], 'p-tove': [360, 420], 'p-saya': [360, 420],
  // Foes.
  'f-looseend': [130, 110], 'f-strawman': [220, 270], 'f-lantern': [130, 170], 'f-signpost': [190, 260], 'f-ferrybell': [330, 340],
  'h-piri': [180, 290], 'h-pell': [230, 330], 'boot-piri': [50, 58], 'boot-pell': [64, 66], 'p-piri': [360, 420], 'p-piri-sad': [360, 420], 'p-pell': [360, 420],
  // Chapter 2.
  'bg-threeford': [2160, 720], 'bg-ansel': [1440, 720], 'bg-loft': [1440, 720], 'bg-office': [2160, 720], 'n-queue': [170, 262], 'n-baker': [180, 256], 'n-couple': [260, 268], 'n-sister': [150, 240], 'n-ansel': [180, 262],
  'p-corvin': [360, 420], 'f-snippet': [140, 120], 'f-stamptoad': [180, 150], 'f-coatstand': [220, 280], 'f-shears': [380, 350],
  // Chapter 3.
  'bg-flat': [2160, 720], 'bg-station': [1440, 720], 'bg-wall': [1440, 720], 'n-marit': [190, 262], 'n-aldo': [180, 240],
  'f-milestone': [150, 150], 'f-kite': [170, 190], 'f-lateletters': [190, 170], 'f-snowman': [330, 340],
  // Chapter 4.
  'bg-capital': [2160, 720], 'bg-archive': [2160, 720], 'bg-lock': [2160, 720], 'n-corvin': [170, 276], 'n-porter': [180, 256],
  'f-umbrella': [170, 210], 'f-hourglass': [160, 220], 'f-gatelock': [360, 350],
  // Chapter 5.
  'bg-bank': [2160, 720], 'bg-workshop': [1440, 720], 'bg-bay': [2160, 720], 'bg-bridge': [2160, 720], 'bg-mountgate': [1440, 720],
  'n-lune': [180, 276], 'n-netta': [190, 256], 'n-joren': [180, 250], 'n-pim': [120, 180], 'n-boatman': [190, 264], 'p-lune': [360, 420],
  'f-seat': [170, 180], 'f-leakboat': [270, 180], 'f-oldbridge': [420, 340], 'f-halfword': [150, 130], 'f-drawer': [200, 210], 'f-oath': [420, 360],
  // Chapter 6 and the epilogue.
  'bg-stairs': [2160, 720], 'bg-corridor': [2160, 720], 'bg-hut': [1440, 720], 'bg-summit': [1440, 720], 'bg-white': [2160, 720], 'bg-attic': [1440, 720], 'bg-autumn': [2160, 720],
  'h-saya': [180, 296], 'boot-saya': [52, 58], 'n-winter': [200, 360], 'n-pellrest': [220, 300],
  'p-winter': [360, 420], 'p-winter-glad': [360, 420], 'p-corvin-sad': [360, 420], 'p-saya-glad': [360, 420],
  'f-sledge': [210, 150], 'f-shovel': [150, 240], 'f-strand': [180, 130], 'f-greatrope': [400, 360], 'x-snow': [1400, 460], 'x-newknot': [150, 150],
  // Things of the interface; the plates are cut in nine parts.
  'ui-paper': [360, 240], 'ui-button': [270, 92], 'ui-button-red': [270, 92], 'ui-bubble': [240, 140],
  'i-hit': [48, 48], 'i-shield': [48, 48], 'i-mend': [48, 48], 'i-word': [48, 48], 'i-snag': [48, 48], 'i-rest': [48, 48],
  knot: [56, 56], 'knot-empty': [56, 56], cord: [620, 40], wrist: [420, 420],
};
/** How much of each edge stays as it is when a plate is stretched: left, top, right, bottom. */
export const EDGES: Record<string, [number, number, number, number]> = {
  'ui-paper': [52, 46, 52, 46], 'ui-button': [44, 38, 44, 38], 'ui-button-red': [44, 38, 44, 38], 'ui-bubble': [36, 34, 36, 34],
};
export const IMAGES: Record<string, string> = {};
for (const name of Object.keys(SIZES)) IMAGES[name] = name + '.png';
/** What the title does not need waits until a place asks for it. */
export const LATER = Object.keys(SIZES).filter((n) => /^(bg-|n-|f-|p-|h-|x-|boot-|wrist)/.test(n) && n !== 'bg-title' && n !== 'h-iori' && n !== 'boot-iori');

/** Where the feet of a hero stand under the coat: distance from the middle, and how far the coat hangs over them. */
export const FEET: Record<string, { apart: number; over: number }> = {
  'h-iori': { apart: 26, over: 26 }, 'h-doran': { apart: 34, over: 30 }, 'h-piri': { apart: 24, over: 26 }, 'h-pell': { apart: 34, over: 30 }, 'h-saya': { apart: 22, over: 26 },
};

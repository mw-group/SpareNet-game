// The Lost-Property Tower: the monsters. Every one is a thing somebody lost and never came back for.
// The numbers are weighed by check-tower.mjs: run it after every change.

/** quick: strikes before the hero does. twice: every blow counts two times. sharp: only half of the shield helps. */
export type Trait = 'quick' | 'twice' | 'sharp';
export interface Beast {
  id: string; hp: number; atk: number; def: number; gold: number; light: number; trait?: Trait;
  /** The lord of a zone: larger on the board, and stronger or weaker with the chosen level. */
  lord?: true;
}

const B = (id: string, hp: number, atk: number, def: number, gold: number, light: number, more: Partial<Beast> = {}): Beast => ({ id, hp, atk, def, gold, light, ...more });
export const BEASTS: Record<string, Beast> = Object.fromEntries([
  // Zone 1, the cloakroom cellars.
  B('mitten', 24, 15, 2, 2, 1),
  B('brolly', 20, 18, 4, 3, 2, { trait: 'quick' }),
  B('scarf', 38, 21, 6, 4, 3),
  B('hat', 28, 31, 6, 5, 4),
  B('boot', 46, 26, 12, 6, 5),
  B('case', 64, 27, 14, 9, 7, { trait: 'twice' }),
  B('stand', 280, 45, 19, 40, 25, { lord: true }),
  // Zone 2, the toy loft.
  B('top', 60, 48, 20, 10, 3, { trait: 'quick' }),
  B('soldier', 90, 51, 23, 12, 4),
  B('jack', 80, 43, 25, 14, 5, { trait: 'twice' }),
  B('horse', 170, 55, 23, 16, 6),
  B('kite', 90, 52, 28, 18, 7, { trait: 'sharp' }),
  B('blocks', 130, 65, 37, 24, 9),
  B('bear', 520, 100, 40, 90, 45, { lord: true }),
  // Zone 3, the reading room.
  B('blot', 150, 116, 51, 22, 6),
  B('worm', 300, 104, 55, 26, 8),
  B('quill', 160, 102, 60, 28, 9, { trait: 'sharp' }),
  B('lamp', 170, 123, 62, 32, 11, { trait: 'quick' }),
  B('flap', 200, 107, 65, 36, 13, { trait: 'twice' }),
  B('globe', 260, 132, 79, 44, 16),
  B('index', 1050, 200, 84, 160, 80, { lord: true }),
  // Zone 4, the hall of clocks and fiddles.
  B('watch', 300, 182, 82, 42, 11),
  B('metronome', 300, 163, 87, 48, 14, { trait: 'twice' }),
  B('fiddle', 330, 195, 91, 54, 16, { trait: 'quick' }),
  B('horn', 320, 139, 96, 58, 18, { trait: 'sharp' }),
  B('cymbals', 380, 203, 113, 66, 21),
  B('drum', 700, 206, 104, 74, 25),
  B('clock', 1600, 300, 126, 280, 130, { lord: true }),
  // Zone 5, the king's collection.
  B('crab', 520, 270, 152, 80, 18),
  B('mask', 520, 280, 148, 88, 22, { trait: 'quick' }),
  B('chain', 560, 254, 157, 96, 25, { trait: 'twice' }),
  B('mirror', 560, 241, 162, 104, 28, { trait: 'sharp' }),
  B('armour', 900, 291, 174, 120, 32),
  B('queen', 700, 314, 172, 140, 38),
  B('gloam', 3300, 330, 188, 0, 0, { lord: true, trait: 'sharp' }),
].map((b) => [b.id, b]));

// Fifteen kitchens. Signs: '#' cupboard, '.' floor, '1'-'4' where the cooks begin, 'o' a barrel on the floor.
// Counters: '=' smooth (things slide when the ship leans), 'm' a mat (nothing slides), 'd' a mat where the helper
// puts plates together. Stations: B board, O pot, A pan, S sink, R plates, D dirty plates, H hatch, X bin.
// Crates: f fish, t tomato, p potato, l leek, r rice, e egg, w prawn, n noodles. Row 0 is the far side.
export interface Level {
  map: string[];
  /** Dishes (numbers into DISHES). The first guests order them in this order. */
  menu: number[];
  /** Seconds of the round, between two guests (for two cooks), and that a guest waits at least. */
  time: number; pace: number; patience: number;
  plates: number; wash?: boolean; burns?: boolean;
  /** The first dish is taught step by step, and clock and guests wait for it. 'calm': the sea waits too, and so does
   * the helper; later the helper leaves the serving to the player. 'sea': it moves, because the dish needs it. */
  lesson?: 'calm' | 'sea';
  /** Smooth counters have open ends: things fall off, unless somebody stands there with a free hand. */
  open?: boolean;
  /** When the ship leans: first time, how often, how long it stays, and along what. */
  sway: { first: number; every: number; hold: number; axis: 'x' | 'z' | 'both' };
  /** Points for one, two and three stars with two cooks. */
  goal: [number, number, number];
  /** Time of day, for the light. */
  sky: 'day' | 'gold' | 'night' | 'storm';
}
export const LEVELS: Level[] = [
  // 1 Out of the harbour: small, everything in reach. The first dish is taught step by step, then the sea begins.
  { map: [
    '#ftlX#RR#',
    'B.......d',
    'B.1.....d',
    '=.3.2.4.H',
    '#===m===#'], menu: [1, 0], time: 180, pace: 17, patience: 70, plates: 5, lesson: 'calm', sway: { first: 7, every: 19, hold: 4, axis: 'x' }, sky: 'gold', goal: [130, 280, 440] },
  // 2 One long counter: the way from the left room to the right one.
  { map: [
    '#ftlX##RRmH##',
    'B....##.....d',
    'B.1.3##.2.4.d',
    '#....##.....#',
    '#===========#'], menu: [0, 1], time: 180, pace: 18, patience: 75, plates: 5, lesson: 'sea', sway: { first: 8, every: 14, hold: 5, axis: 'x' }, sky: 'day', goal: [70, 150, 220] },
  // 3 Rice, and a counter in the middle whose ends are open.
  { map: [
    '#fr#OO#ltX###',
    'B...........R',
    'B.1.......2.R',
    '#...=====...d',
    '#.3.......4.d',
    '#...........H',
    '##mmm###mm###'], menu: [2, 0, 1], time: 180, pace: 19, patience: 80, plates: 5, open: true, sway: { first: 20, every: 18, hold: 5, axis: 'x' }, sky: 'gold', goal: [90, 190, 280] },
  // 4 Washing up. A line of mats between the two sides.
  { map: [
    '#ftl#Xm#OO###',
    'B.....m.....d',
    'B..1..m..2..d',
    'S.....m.....H',
    'S..3..=..4..D',
    '#r#===m##R###'], menu: [2, 0, 1], time: 200, pace: 21, patience: 85, plates: 4, wash: true, sway: { first: 20, every: 20, hold: 5, axis: 'x' }, sky: 'gold', goal: [100, 200, 300] },
  // 5 Fish and chips; the pan does not wait.
  { map: [
    '##fp#AA#AXt##',
    'B...........m',
    'B.1.......2.R',
    '====.===.=dd#',
    'm.3.......4.H',
    '=...........H',
    '##l##mm##m###'], menu: [4, 1, 0], time: 200, pace: 21, patience: 85, plates: 5, burns: true, open: true, sway: { first: 20, every: 17, hold: 5, axis: 'x' }, sky: 'day', goal: [120, 230, 330] },
  // 6 Barrels got loose.
  { map: [
    '#ft#OO#l#RR##',
    'B..o........d',
    'B.1.......2.d',
    '##.##===##.##',
    'r.3......o4.H',
    'S..o........D',
    '##mm##X##mm##'], menu: [2, 1, 0], time: 200, pace: 22, patience: 90, plates: 4, wash: true, burns: true, sway: { first: 14, every: 16, hold: 5, axis: 'x' }, sky: 'gold', goal: [80, 150, 220] },
  // 7 Bow and stern: now it goes fore and aft.
  { map: [
    '#ep#t#f##X#l#',
    '=...........B',
    '=.1...=...3.B',
    '=#####=#####=',
    '=.2...=...4.d',
    '=...........d',
    '##AA##H#RR#m#'], menu: [3, 4], time: 200, pace: 23, patience: 90, plates: 5, burns: true, sway: { first: 8, every: 14, hold: 5, axis: 'z' }, sky: 'gold', goal: [70, 150, 210] },
  // 8 Night crossing: a stew of three things.
  { map: [
    '##fpl###OOO##',
    'B.....=.....d',
    'B..1..=..2..d',
    '=.....m.....H',
    '=..3..m..4..D',
    '#XS#==m==#R##'], menu: [5, 0], time: 210, pace: 26, patience: 100, plates: 4, wash: true, burns: true, sway: { first: 18, every: 18, hold: 5, axis: 'x' }, sky: 'night', goal: [110, 210, 300] },
  // 9 The round gangway: counters in a ring, open at both ends.
  { map: [
    '##re##AO##t##',
    'm...........B',
    '=.1.=====.2.B',
    '=...m###d...X',
    '=.3.=====.4.=',
    'H...........R',
    '#H##==f==##R#'], menu: [6, 3, 2], time: 210, pace: 25, patience: 95, plates: 5, burns: true, open: true, sway: { first: 15, every: 16, hold: 5, axis: 'both' }, sky: 'day', goal: [120, 240, 350] },
  // 10 Noodles across two rooms: both long counters are the only way.
  { map: [
    '#t=========X#',
    'n....##.....O',
    'B.1..##..2..O',
    'B..3.##..4..d',
    'w....##.....d',
    'm....##.....H',
    '#l=========R#'], menu: [7, 1], time: 210, pace: 27, patience: 105, plates: 6, burns: true, sway: { first: 8, every: 14, hold: 5, axis: 'x' }, sky: 'night', goal: [80, 160, 240] },
  // 11 Barrels in the narrow aisle.
  { map: [
    '#wpt#AA##ffX#',
    'B.........o.m',
    'B.1.=.=.=.2.d',
    'm.o.=.=.=...d',
    'm.3.=.=.=.4.H',
    'S..o........D',
    '##l#mm##RR###'], menu: [8, 4, 1], time: 210, pace: 25, patience: 100, plates: 4, wash: true, burns: true, sway: { first: 14, every: 15, hold: 5, axis: 'both' }, sky: 'day', goal: [90, 180, 260] },
  // 12 Rough weather: it leans often.
  { map: [
    '##re#OO#AA###',
    'B...........R',
    'B.1.=====.2.d',
    '=...........d',
    '=.3.=====.4.H',
    'm...........S',
    '#tfX#mm##mD##'], menu: [6, 2, 3], time: 210, pace: 24, patience: 95, plates: 4, wash: true, burns: true, open: true, sway: { first: 10, every: 12, hold: 4.5, axis: 'both' }, sky: 'storm', goal: [130, 260, 380] },
  // 13 Three lanes fore and aft.
  { map: [
    '#np#w#l#f#X##',
    '=...........B',
    '=.1...=...3.B',
    '=.....=.....m',
    '=#####=#####=',
    '=.2...=...4.d',
    '=...........d',
    '##OO#RR#H#AA#'], menu: [7, 4, 5], time: 220, pace: 28, patience: 110, plates: 6, burns: true, sway: { first: 8, every: 13, hold: 5, axis: 'z' }, sky: 'storm', goal: [80, 150, 210] },
  // 14 Prawns and barrels at night.
  { map: [
    '#wnl#OO#AA###',
    'B..o........R',
    'B.1.==m==.2.d',
    '#...o.......d',
    'p.3.==m==.4.H',
    't........o..D',
    '##SS#mX##mm##'], menu: [8, 7], time: 220, pace: 27, patience: 110, plates: 4, wash: true, burns: true, open: true, sway: { first: 12, every: 14, hold: 5, axis: 'both' }, sky: 'night', goal: [80, 150, 220] },
  // 15 The captain's birthday.
  { map: [
    '#nwe#OO##AA##',
    'B.....=.....R',
    'B..1..m..2..d',
    'l.....=.....d',
    'l..3..m..4..H',
    'S.....=.....D',
    '#rtf##mX##m##'], menu: [9, 7, 6, 2], time: 240, pace: 29, patience: 120, plates: 4, wash: true, burns: true, sway: { first: 12, every: 14, hold: 5, axis: 'both' }, sky: 'gold', goal: [100, 200, 290] },
];

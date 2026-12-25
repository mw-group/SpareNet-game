// Toybox Golf, the 18 holes. Each one has its own idea, named in the line above it.
// The box reaches from -320 to 320 and from -430 to 490. check-holes.mjs proves every par.
// The platform keeps them (docs/内容迁移说明.md); they are not in the game's files.
import type { Hole } from '../rules';

const holes: Hole[] = [
  // Straight on.
  { ball: [0, -260], cup: [0, 200], par: 2, walls: [[-190, -30, 180, 60], [190, -30, 180, 60], [-120, 330, 60, 60], [120, 330, 60, 60]] },
  // Off the cushion: the direct way is shut.
  { ball: [-210, -330], cup: [-210, 330], par: 3, walls: [[-150, 30, 340, 50], [250, 420, 170, 50, -45]] },
  // Water: wet, the ball rolls three times as far.
  { ball: [240, -350], cup: [240, 420], par: 2, idea: 'water', walls: [[60, 40, 46, 700]], water: [[240, -200, 150, 100]] },
  // A belt runs towards the player; honey holds on to it.
  { ball: [0, -350], cup: [150, 340], par: 4, idea: 'honey', honey: [[-200, -210, 170, 100]], belts: [[0, 40, 250, 640, 270]] },
  // Magnet: pulled round the corner.
  { ball: [-230, -350], cup: [230, 180], par: 3, idea: 'tape', walls: [[-117, -85, 46, 690], [80, 100, 46, 300]], tape: [[-230, -190, 170, 70]], magnets: [[-60, 340]] },
  // Towel: honey lies across the whole box, so wipe the ball.
  { ball: [-200, -360], cup: [220, 420], par: 3, idea: 'towel', walls: [[60, 60, 46, 320]], honey: [[0, -180, 640, 90]], towel: [[-200, 0, 150, 90]] },
  // A bridge between two pits.
  { ball: [0, -350], cup: [0, 400], par: 3, pits: [[-190, 40, 260, 420], [190, 40, 260, 420]] },
  // Belts carry the ball round the box.
  { ball: [230, -370], cup: [-220, 250], par: 4, idea: 'belts', walls: [[130, -60, 40, 740], [-110, 90, 40, 800]], belts: [[235, 60, 520, 150, 90], [130, 400, 220, 130, 180], [10, 40, 480, 170, 270], [-110, -370, 260, 110, 180]] },
  // Drums throw the ball about.
  { ball: [0, -360], cup: [0, 420], par: 3, drums: [[-150, -60, 46], [150, -60, 46], [0, 110, 52], [-190, 260, 46], [190, 260, 46]], walls: [[-80, 350, 40, 90], [80, 350, 40, 90]] },
  // A door and its button.
  { ball: [-220, -340], cup: [0, 400], par: 4, idea: 'buttons', walls: [[-215, 140, 210, 46], [215, 140, 210, 46]], doors: [[0, 140, 220, 30]], buttons: [[230, -150, 0]] },
  // The train moves only while the ball rolls.
  { ball: [0, -350], cup: [0, 380], par: 3, walls: [[-210, 60, 220, 60], [210, 60, 220, 60]], trains: [{ box: [-60, 180, 190, 54], dx: 120, dy: 0, time: 2.4 }] },
  // A pipe under the wall.
  { ball: [-200, -340], cup: [220, 380], par: 3, idea: 'pipes', walls: [[0, 40, 640, 50]], pipes: [[220, -100, -230, 200, 35]] },
  // Three pits, one way between them.
  { ball: [-200, -360], cup: [220, 420], par: 6, pits: [[-120, -160, 400, 100], [120, 70, 400, 100], [-120, 290, 400, 90]] },
  // Two magnets pull two ways.
  { ball: [0, -360], cup: [0, 420], par: 3, walls: [[-200, 120, 240, 50], [200, 120, 240, 50]], tape: [[0, -230, 640, 70]], magnets: [[-170, -40], [150, 260]], pits: [[-150, 290, 180, 110]] },
  // Down the pipe with a wet ball.
  { ball: [0, -350], cup: [-240, 430], par: 3, idea: 'water', walls: [[0, -60, 640, 46], [-90, 300, 460, 46]], water: [[-220, -230, 150, 110]], pipes: [[230, -160, -250, 40, 0]] },
  // Two trains, one after the other.
  { ball: [0, -360], cup: [0, 430], par: 3, walls: [[-220, 20, 200, 46], [220, 20, 200, 46], [-220, 260, 200, 46], [220, 260, 200, 46]], trains: [{ box: [-170, -80, 180, 46], dx: 340, dy: 0, time: 3 }, { box: [170, 150, 200, 46], dx: -340, dy: 0, time: 3 }] },
  // A button that only a bent ball reaches.
  { ball: [-230, -350], cup: [70, 420], par: 6, walls: [[-90, -170, 46, 520], [-180, 270, 280, 46], [250, 270, 140, 46]], doors: [[70, 270, 220, 30]], buttons: [[200, -200, 0]], tape: [[-265, -120, 90, 70]], magnets: [[60, 60]] },
  // Everything in one box.
  { ball: [-250, -370], cup: [250, 430], par: 5, walls: [[-120, -200, 46, 360], [60, -60, 46, 360], [-60, 220, 480, 46]], water: [[-240, 60, 130, 90]], tape: [[-20, -340, 110, 90]], honey: [[250, 100, 110, 80]], drums: [[190, -330, 44]], belts: [[250, -130, 200, 110, 90]], trains: [{ box: [-160, 340, 130, 46], dx: 280, dy: 0, time: 3.2 }] },
];

export default holes;
/** What the list of holes shows. */
export const index = holes.map((h) => ({ par: h.par }));
// The most a hole can give: in with one stroke (pointsOf in rules.ts). A hole in one takes about two seconds.
export const limits = holes.map((h) => ({ score: 600 + (h.par - 1) * 100, seconds: 1, rank: 'sum' }));
export const batch = 3;

// One concept picture for each further land, in the same hand as concepts/ink-a.jpg, drawn by the installed Codex CLI with its built-in image tool
// (the owner's subscription, no API):
//   node games/subgame/soulwork/art/lands.mjs <field|pillar|street|foundry|lowpan|high|chain|mud|beam> [--again "what to do better"]
// Codex works only in art-tool/build/soulwork-concepts/<land>/ and leaves a.png and b.png there. The chosen one goes to concepts/ by hand.
import { spawn } from 'node:child_process';
import { copyFileSync, createWriteStream, existsSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2), at = args.indexOf('--again');
const again = at >= 0 ? args.splice(at, 2)[1] : undefined;
const [name] = args;

const LAND = {
  field: `THE DROPFIELDS, the waste under the high city. The city above must stay light, so every morning whatever has grown heavy is pushed over its rim. Things grow heavy
because somebody could not let go of them. First came the chairs, then the people who sat on them. It must NOT look like a rubbish heap: nothing here is junk, every
single thing was somebody's dearest one, and somebody has set it up again with care.
INK FOR THIS LAND: DRY AND EMPTY. More than half of the picture is bare paper: a wide, pale, windswept plain under a white sky. Dry, split brush strokes, all leaning the same
way with the wind; few things, far apart, each alone against the pale ground. Black only in a few small strong places. The gate of ink-a.jpg is wet and closed in, this is dry and open.
- Ground: pale trodden earth with long dry strokes, a few cracks, some flattened grass as paint. A faint path, one person wide, leads from the hero into the depth.
- Near, left: four or five wooden chairs of different homes, all standing with their backs to the wind and to us, all leaning a little backwards, all empty.
- Middle: a bedroom without walls: a made bed, a small table with a drawer, a standing mirror frame without glass, a door in its frame that stands all alone, with a door mat before it. In good order,
  as if someone comes home tonight.
- Far: one hill made of piled furniture (wardrobes, beds, tables, planks), dark and jagged, the only mass on the horizon; a few single doors stand on the plain before it.
- High above, very pale and enormous: the round UNDERSIDE of the high pan that carries the white city, cut off by the upper edge of the picture, seen from below through haze, its chains going up out of
  the picture; from its rim ONE rope, thick as a house, hangs down to the horizon far away. Along the rim a few tiny white houses. One understands: all this fell from there.
- One wardrobe has just come down: it is still in the air far away, small and dark, a round soft shadow on the ground under it. Nothing breaks, no dust cloud.
- No grave, no cross, no bones, no wreck, no car, nothing modern.
THE MONSTER, about 11 metres ahead, alone on bare pale ground so that its outline is clear: THE CATCHER. Once it stood below to catch its family when they fell, and it has looked up for centuries. Two and a half
metres tall, thin, in the remains of a long house coat; the neck has bent back for so long that the face looks straight up at the sky and one sees only throat and chin; the arms have grown so long that the
backs of its hands lie on the ground, both very large palms open and turned up, waiting. It stands still, a little bowed at the knees. Sad before it is frightening. No blood, no weapon, no long claws, no extra arms.`,
  pillar: `THE MIDDLE OF THE PILLAR. The pillar that carries the great balance is hollow, a round tower inside, seventy metres wide and a hundred high, with galleries and stairs running up along its inner wall. In
its middle hangs THE NEEDLE of the balance. One morning the needle was off by a hair. Nobody above wanted to hear it. So the people here first tried to push the needle straight with their shoulders; then
they chiselled out the zero mark and cut it anew a step farther on; at last they rebuilt the floors, the stairs and the door frames to match, until the crooked needle looked straight. Nobody tells the player.
He must be able to see it: THE HANGING THINGS ARE RIGHT AND THE BUILDING IS CROOKED.
INK FOR THIS LAND: TALL AND NARROW. Everything runs upwards. Bright above, black below: pale cold daylight comes from high windows into the upper half, washed out like mist; downwards the ink gets wetter and
darker until the bottom is nearly black, held open only by one lamp. Long vertical wet strokes on the walls. The picture stays landscape, but the masses in it stand upright.
- THE NEEDLE, what one remembers: one single plain rod of dark iron, as thick as a small room (three metres), coming down out of the bright mist far above, dead straight, tapering at the end to a blunt point that
  stops a hand above the stone floor of the foot. It leans by a hardly visible angle, about two degrees, the same way as the upper building. No ornament, no gears, no clock face.
- The round wall: old pale stone, on it four or five rings of timber and stone galleries one above another, with stairs between them. The lowest one is level. Each one higher is tilted a little more, all to the
  SAME side, the highest visible one by six degrees: floor, railing, door frames and steps together, calmly and solidly built that way, not collapsing, not broken, not bent.
- Beside those tilted door frames hang ropes and chains with small unlit lanterns and lead plumbs, every one of them EXACTLY VERTICAL. The eye must notice the angle between a plumb rope and the door frame next to
  it. This is the most important thing in the picture.
- On the wall a row of old marks going up: each a short upright cut with a small round hollow under it, each struck out by one diagonal cut, the next one a step beside it. No numbers, no letters.
- Some dozens of timber props stand slanting against ONE side of the needle; most have snapped in the middle.
- In the floor of the foot, near the lamp, a small round hollow, polished by use. The point of the needle stands one step beside it, not above it.
- No windows with laundry, no street, no market, no machines, no gold.
THE MONSTER: THE LEANER. Once one of those who pushed against the needle with the shoulder. Half a head taller than the hero, thin and sinewy, in rags of a work smock; the WHOLE body is slanted from heel to head
like a prop set against a wall; one shoulder is worn flat and smooth like a stone step; the head hangs down in front of that shoulder, the face hidden by hair and shadow, not an ordinary face; long arms hanging
with empty hands; the feet dug in behind. It leans against the needle and still pushes. No blood, no weapon, no armour, no horns. Its outline must be clear against a paler place.
THE TWO PICTURES stand in different places. a.png at the foot: the hero on the old level stone floor, the scale lamp near on the right, the point of the needle and the polished hollow in front of the hero, the
leaner pushing against the needle about nine metres ahead, the eye drawn up along the needle past the tilting galleries into the light. b.png on a gallery at a third of the height: the hero on its tilted planks
beside the railing, the needle huge and close, the leaner ahead where a timber bridge touches the needle, pushing; far down in the black the one small amber lamp with its circle of light; above the higher
galleries, more and more tilted. In b.png the scale lamp stands only down there, small.`,
  street: `MORNING SCALE STREET, where the common people live: a street of small houses hung on ropes round the outside of the gigantic stone pillar that carries the balance. Every morning each household is weighed
at its own door, and what is too much is taken away. So everybody hides a little of his own weight, sewn into hems, nailed under floors, saving up until there is enough to die properly. A house that hides much
sinks on its ropes; its owner adds one step after another down to the door. When there is enough, the owner sinks into the earth, the house springs up again, light, and the added steps hang from the sill in the air.
Nobody tells the player. At first he sees an ordinary old street; then he notices that no two doors are at the same height.
INK FOR THIS LAND: WET, SOFT, NEAR, INHABITED. Early morning fog. Roof edges one behind another: the nearest dark and full, the next paler, the farthest only one soft line on the paper. Wet strokes whose edges run out;
no hard black outlines, no dry brush. Window paper is bare paper with the glow of a room behind it. This is the one place in the game where people live, it must feel close and quietly alive, a place to breathe.
- Below: a level paved street, four metres wide, curving away to the left round the pillar; on its right the huge pale stone wall of the pillar going up into the fog, on its left the hung houses, behind them only fog.
- The houses: plain, narrow, timber and plaster, two storeys, eaves far out over the street, each hanging from TWO thick ropes that go straight up out of the picture. Every house is itself exactly LEVEL, none tilted.
  Their sills differ clearly: one door a metre above the street, one level with it, one a metre and a half below it with nine steps leading down, the lower steps newer and paler than the upper ones. The ropes of
  the low houses are tight as strings; the ropes of the highest house hang slack in a bow.
- THE ONE THING TO REMEMBER: near the middle, where nobody can miss it, the empty house: it hangs highest, its door is at breast height, FRESHLY PAINTED in a full, even dark ink while all other doors are worn and pale; four
  wooden steps are still fastened under its sill and end in the air, not reaching the ground. Its window is dark.
- At every door a small hand balance on a hook, all of them off by a hair towards the same side.
- In the other windows a soft pale glow, bare paper with a breath of ivory, far weaker than the amber lamp and never orange; on two of them a shadow behind the paper: a bowl, a bent head. NOT ONE inhabitant is seen outside, no
  faces, no figures in doors, no hands.
- High across the street one line with a few bed sheets, hanging still. In the distance over the roofs, pale, a large plain bell under a small roof and beside it one big horn of copper painted in grey ink.
- No shop signs, no lanterns on strings, no paper umbrellas, no market crowd, no tiles with ornaments, no temple roofs: a working people's street of no particular country.
THE MONSTER: THE MORNING WEIGHER, who came to every door each morning, carried on his own back whatever he took away and has never been able to hand it in. Very tall, three metres if he stood upright, but deeply bent; long
thin limbs in a long worn clerk's coat; on his back, from the neck to the hips, a row of stacked shallow scale pans like a second spine; one hand has grown into the iron hook of a hand balance from which one empty pan hangs on three
cords, held out low in front of him over the ground; the face hidden in a deep collar. Not hostile yet: he waits for somebody to step into the pan. No blood, no weapon, no horns. He never stands on the street itself:
he stands in a dark back lane.
THE TWO PICTURES stand in different places. a.png: the street as described; the hero stands where a narrow, darker back lane opens to the right between two houses, and about nine metres into that lane, before a pale patch of fog,
clear in outline, stands the weigher. b.png: the drying court a little higher up: four tall housefronts round a deep well of air, bed sheets on level lines from bottom to top, one patch of white sky; hung houses with their steps to the left
(also the empty one with its steps in the air); the weigher stands on a plank walk nine metres ahead in the pale light; on one line between the sheets hangs, held by wooden pegs, something as thin as a sheet with the
shadow of long fingers showing through.`,
  foundry: `THE COLD FOUNDRY. What the scales take from the living comes down here through a black chute and is cast into lead. There is NO fire: the lead is cold, white and still as milk. They want square bars, all alike. But as soon as the
weight sets, it turns back into the thing somebody could not let go of: a half open window, a dog lying down. So it is melted and cast again, and again, until it has forgotten. The farther down, the more is forgotten.
Nobody tells the player; he sees it on the shelves while he climbs down.
INK FOR THIS LAND: BLACK, HARD, STILL. The opposite of all others: a black picture in which light is left out. Two thirds are deep burnt black ink in large quiet shapes with hard edges, laid on in few broad strokes. THE LIGHT COMES
FROM BELOW: the cold lead is bare, untouched paper, and it lights the undersides of things: of the ladles, the beams, the hero's boots and hem, the monster's chin and arms. Upwards everything sinks into black. No fog, no mist, no grey
veil over the picture. No red and no orange anywhere: no fire, no embers, no glowing metal, no smoke, no steam, no chimney, no oven.
- The place: a deep well in the rock, one storey under another, each storey a wide stone ledge with heavy timber beams, open on one side. In the middle of the well five huge plain casting ladles hang one below another on
  heavy chains, each as big as a room, the nearest one level with the eye, its underside lit from the pool.
- The pools and a channel, three metres wide, full of the white lead, flat, without ripples, without reflections, simply bare paper with one thin wet edge. The channel crosses the hero's way; a narrow dry path leads round it.
- THE ONE THING TO REMEMBER: along the wall at eye height a long shelf of black stone with SIX things of dull grey lead, each alone in its place with room round it, lit from below, set out with care like something loved: a window frame half open, a dog
  lying down, a kettle, a closed umbrella, a chair, a short piece of road with a bend in it. On the shelf of the storey below, seen deeper in the well, the same six in the same order, but rounded and half forgotten; and on
  the lowest one, far down and small, six equal square blocks. The eye must be able to compare them.
- Small round dents punched in a row in the foot of each thing: few above, more below. No numbers, no letters.
- One dead straight black gap on the open side of a lower storey, where two deep grooves in the floor run out to a broken edge; behind it a piece of pale empty sky.
- NOT: heaps, piles of belongings, shoes, hair, clothes, suitcases, names or numbers on walls, rows of people, rails, wagons, cages. Things stand one by one on shelves.
THE MONSTER: THE LADLER, a caster who has cast the same piece again and again for centuries. A head taller than the hero, broad and stooped, in a stiff oilcloth apron and hood; both arms have grown together below the elbows into ONE long-handled ladle, as
long as he is tall, its bowl full of the white lead held low before him, the brightest thing on him; the head hangs so that he looks only into the bowl; the light of the lead shines up into the shadow under the hood and finds no ordinary
face there. Cold lead has set on his boots like white socks. No blood, no fire, no horns, no other tool.
THE TWO PICTURES stand in different places. a.png: on the ledge of the second storey: the shelf with the six clear things runs along the left wall into the depth, the channel of white lead crosses in the middle distance, the ladler stands behind it before the
white pool so that his black outline is clear, the well with the hanging ladles to the right, the deeper shelves visible in it. b.png: at the rim of the well, looking a little down: the five ladles on their chain in the middle, three storeys with
their shelves one under another on the far wall (clear things, half forgotten things, squares), the large white pool at the bottom as the source of all light, the ladler on the ledge ahead to the left against the lit wall.`,
  lowpan: `THE LOW PAN, the leaden city down in the pit, on the heavy side of the balance. Bar upon bar of lead has been stacked here; each time the stack rose, the street was buried and the people paved the roofs as a new street. This
is the fifth street, laid on the roofs of the fourth. Those who did not want to move stayed below, and their lamps still burn. From far away one sees a field of lights; only when one walks here one understands that all of them are UNDER ONE'S FEET.
INK FOR THIS LAND: LAID ON IN LAYERS, FLAT, THICK, LOW. One dry wash over another, broad horizontal strokes, dark warm-less greys piled up like slabs; everything lies, nothing rises. The sky is only one narrow pale strip along the upper edge.
No fog as in a street of mist, no black void: a dense, heavy, low picture with many readable layers of dark grey.
- LIGHT: this is the one land with a second warm light. Small panes of window glass are set flat into the lead paving and glow from below, a dull amber, clearly weaker than the scale lamp, each a small patch, about ten in the picture, a few of them dark.
  They light the undersides of nearby walls and the hero's boots a little. One single pane, near the hero, is polished quite clean and brighter than the others. No faces, no hands, no figures behind the glass.
- Ground: the street is paved with square lead slabs, dull and dented; it BENDS DOWN towards the middle of the picture like a bed on which somebody sits, and so do all the eaves and walls beside it, softly and evenly.
- Houses along the street are sunk: only the upper half of a door stands out of the paving, a blank sign board hangs at the height of a knee, a row of eaves serves as a step. Low, wide, heavy roofs of slate and lead.
- THE ONE THING TO REMEMBER: at one side the street is broken open and one looks into the cut edge: layer under layer, five streets one below another, each a flat band with its own paving, half buried doors and one or two lit windows, held up by
  short thick props; under the props slabs, under the slabs again props. The lowest band is barely seen. The slabs of the upper layers are perfect squares, those further down more and more irregular.
- Far off in the middle, where everything slopes to, the back of THE BEARER OF ALL: a seated, bent giant, still and small in the distance, on his back a mountain of square lead bars, wide and flat like a hill, darker than all around. At
  first one takes it for a hill. No bundles, no suitcases, no arms or hands in that mountain.
- NOT: heaps of rubbish or belongings, corpses, graves, a cave, machines, a harbour, ships, chimneys, tall towers, chains of lanterns.
THE MONSTER: THE TURN-TAKERS, two who once agreed to carry each other by turns: one bent, broad, grey figure with long arms and a sack-cloth hood walks heavily and carries on the back a second one, just as grown and just as grey, who hangs
over the shoulders with closed eyes and long loose arms, the chin on the other's head. Both in the same worn cloth with a wide padded shoulder strap round the two of them; one outline, broad and two-headed, taller than the hero. Sad and tired
before it is frightening. No blood, no weapon, no child, no ordinary healthy face.
THE TWO PICTURES stand in different places. a.png: on the fifth street, the hero from behind on the slabs, the bright clean pane near the feet, the broken edge with the layers to the left, the turn-takers nine metres ahead on a pale worn part
of the paving, and beyond them, down the slope, the giant's back. b.png: a little lower, under the eaves at the broken edge: the layers opposite and below in full width, five of them, the hero on a plank walk of the fourth street, half buried doors beside
the hero, the turn-takers ahead under the props, the narrow strip of sky above and the giant's back in the gap between two streets.`,
  high: `THE HIGH PAN, the white city above the clouds, on the light side of the balance. The people here had all their sorrow, debt and longing weighed off them, and life became easy. Then they became so light that they woke up lying against
the ceiling. By now they live up there. So somebody ties them down, one after another, with a rope round the waist to an iron ring in the floor. Nobody tells the player. He must be able to see it: THE FLOOR IS NEW AND THE CEILING IS WORN.
INK FOR THIS LAND: HARDLY PAINTED AT ALL. The emptiest and lightest land of the game: paper, a little pale grey on the sides turned from the light, thin brush lines, a very faint gold leaf line along the rim of the domes. BUT IT IS NOT A BLANK WHITE:
every wall and floor has a readable surface: pale stone blocks of uneven size with chipped edges and fine cracks, soft grey washes in the corners, clear joints between the floor slabs, a clear dark foot where wall meets floor. One always sees where the
ground is and how far away things are. Black only in the ropes, the iron and the hero.
- THE ONE THING TO REMEMBER: overhead, along the middle of the pale plank ceiling, runs a path worn dark and hollow by feet, with single bare footprints beside it; it bends and turns into the doors like a corridor floor. The handrail is fixed to the
  CEILING. The door frame has its threshold and its worn step at the TOP and its handle above the hero's head. Two plain chairs are fixed to the ceiling, upside down, seats towards the floor. The stone floor under all this is spotless: no print, no scratch.
- Iron rings are set in the floor, far apart. From each a rope rises EXACTLY STRAIGHT UP, taut, and leaves through a round hole in the ceiling. Always from the floor upwards; nothing and nobody hangs down from anywhere.
- On the wall a few paler rectangles where pictures used to hang. One round window or arch opens on bare paper sky; deep below through it, tiny, small and in darker ink, the plain with scattered furniture.
- Rounded forms: low domes, round arches, thick smooth curves of white stone, crowded and simple. No columns with ornament, no statues, no palace, no hospital, no beds with patients, no wings, no halo, no angels.
- NOT: people, faces, hanging bodies, nooses, ropes round necks, clouds as a floor, blossoms, gold ornament.
THE MONSTER: THE SWEEPER, the politest servant of the city, who every morning asks somebody to go down. Two and a half metres tall, narrow and upright, in a long, plain, pale grey-white apron coat with a high stiff collar. There is NO head: in the open collar hangs one
small dark iron bell. Both long arms grow together, without hands, into the shaft of one very wide flat wooden pushing board, as wide as a house door is high, that stands on the floor before it. Its outline must be clear: the coat has grey folds and a dark lower edge, it stands before
a darker arch. Calm, courteous, wrong. No blood, no face, no broom of twigs.
THE TWO PICTURES stand in different places. a.png: a wide vaulted passage inside: hero on the spotless slabs, the worn path, rail and chairs overhead, three taut ropes, the sweeper ten metres ahead in front of the darker arch, the round window to the left. b.png: the narrow
outer walk along the rim of the pan: low stone parapet on the left with ONE gap a stride wide, the slabs before the gap polished and scratched, a wide broom leaning beside it; far below in the gap, small and dark, the plain and, tiny, the customs gate with a speck of light; white
domes and walls on the right; high above two empty white gowns lie flat on the wind like kites, each on a rope that comes up from a ring in the ground and is tied round the waist; the sweeper ten metres ahead on the walk.`,
  chain: `THE CHAIN from which the low pan hangs. Every link is as large as a tower and people live inside the iron. Where two links bite into each other the metal grinds and cries at night, so every household pushes something soft into the joint under its own floor before going to
bed, so that others can sleep. By morning it is worn to powder. First rags, then coats, then quilts. Nobody has ever met the people above or below.
INK FOR THIS LAND: IRON AND EMPTY AIR. Dry, coarse, split brush strokes for the iron, rough as bark, with much bare paper showing in them; the only colour besides the lamp is a dull red-brown rust, laid on thinly, stronger towards the top. All around nothing but pale empty
sky with two faint hill lines far down. No mist: this land must make one feel the height.
- THE ONE THING TO REMEMBER: the chain itself, understood at once: gigantic oval links, each turned a quarter against the next (one seen broad, the next from its edge), going up and up, smaller and smaller, and going down in the same way under the hero's feet, until far below, small, lies a dark round city full of tiny
  dull amber lights. Small windows, a gallery with a railing and a stair are let into the sides of the links.
- THE JOINT: where the next link comes in through the roof and presses on this one, the gap is stuffed with cloth: the corner of a quilt, the sleeve of a coat, grey and worn thin. Around it the iron is polished bright, and there is fine red powder on the floor.
- The floor is of two kinds that one tells apart at one glance: bare IRON plates with rivets, pale worn, and a few pieces of thick dark felt and straw mat with curled edges. The felt lies like stepping stones.
- Poor, clean, swept: a bed of bare boards, a window sill with one flower pot, no curtain, no blanket. Nothing soft is left.
- NOT: hanging bodies, cages, prison, factory, gears, ship, anchor, fire, sparks, faces at the windows.
THE MONSTER: THE LISTENER. Somebody who lay with one ear on the iron night after night to hear whether it still cried, for fear that others might wake. The left half of the body has sunk into the iron wall and become rust and iron; the ear laid against the wall has grown as large as a basin, a plain ribbed
shell of skin and metal. No eyes, smooth skin where they were; the mouth closed, one long thin finger of the free hand raised before it, the other joints of that hand resting on the iron, ready to knock. Crouching, still taller than the hero. Sad and strange before it is frightening. No blood, no weapon.
THE TWO PICTURES stand in different places. a.png: on the outer gallery of a link: the hero from behind on iron plates with felt pieces ahead, the chain rising steeply in front and falling away on the left down to the small city of lights, the joint with the quilt overhead, the listener nine metres ahead,
half in the iron wall on the right. b.png: inside a link, in the living room in its lower curve: the curved iron ground with boards, felt and bare plates, the joint coming through the roof in the middle, bed of boards and flower pot, the great oval opening behind it with the next link seen from its edge
and the empty sky, the listener grown into the wall at the far end.`,
  mud: `THE MUD BED, far below everything, the place where the dead would have gone. Whoever is born has a shallow hollow here in the soft ground, just the shape in which that person would lie down; it grows a little deeper with every year of the life above. Then the city
took the weight away, and nobody sinks down here any more. The hollows wait; grass has grown in them and has laid itself down again. Nobody tells the player. He expects something terrible and comes to THE QUIETEST AND SOFTEST PIECE OF GROUND IN THE WORLD.
IT IS A MEADOW. Think of the beds that deer leave in long grass. NOT a burial ground: no graves, no mounds in rows, no crosses, no stones with signs, no bones, no pits, no bodies, no dead trees, no swamp, no skulls, nothing horrible, no gloom.
INK FOR THIS LAND: WET, RUN OUT, EDGES DISSOLVED. Mud brown and warm grey washes that bleed into one another; NO BLACK anywhere in the land, its darkest tone is only the colour of wet earth. Close, still, bright at a short distance: after thirty metres everything melts into the paper.
THE ONLY GREEN OF THE WHOLE GAME is here: a breath of soft green on nothing but the tips of the grass, a little stronger round the hollows; never a green lawn.
- Ground: wide, soft, gently rolling, damp brown earth and long pale grass lying in different directions; no straight line, no wall, no step, no path, no fence, no sign: the only land where nobody ever made a rule.
- THE ONE THING TO REMEMBER: the hollows, as in the grass where an animal slept: round, shallow, soft, ankle deep, lined with grass that lies in a circle. Only five or six in the whole picture, FAR APART, each of another size and turned another way, never in a line. One sees how somebody would lie in
  them: on the side, curled up, arms spread wide. Near the hero one very wide hollow and close beside it a tiny, hardly visible one.
- One hollow farther off is no longer empty: the earth has closed over it as a low round soft swelling, and one small fresh green shoot stands on it. It looks well and at rest.
- Beside the first hollow a small heap of dull lead scraps, half sunk already, grass growing out of its middle.
- Shallow still water in one place, pale as the paper, without reflections.
- OVERHEAD IS NO SKY BUT ROOTS: far above, very pale, the underside of the world, from which a few long thin roots hang down into the haze; and in the distance one immense root: the stone foot of the pillar, coming down out of the haze and standing in the mud, thick as a tower, hardly darker than the paper.
- The SCALE LAMP is the same as always, only grass has grown up round its foot and its stone.
THE MONSTER: THE UNSETTLED, somebody who dug the way down here to sleep a little and is too light to stay lying. As big as the hero, thin, grey-white, covered with dried mud that comes off in flakes; both hands broad and flat like shovels from digging; hair full of earth. It has just sat up in a hollow that is not its
own and is much too large for it, seen half from behind, the head turned a little to us but the face in shadow and hair. Tired, not wild. No blood, no wounds, no weapon, no rot, no open mouth.
THE TWO PICTURES stand in different places. a.png: the meadow as described: the wide hollow and the tiny one close to the hero, the unsettled sitting ten metres ahead, the swelling with the green shoot farther to the left, the foot of the pillar in the far haze. b.png: by the shallow water, looking the other way: the hero at its edge, two
hollows whose head ends touch with a narrow furrow between them, one deep, one shallow; a loose round of small hollows about an empty place, with one gap in the round; the unsettled farther off beyond the water; roots hanging from above.`,
  beam: `THE BEAM, the last place. One balance carries the world; now it has come level, and one can walk on its beam. Beneath the beam, at the top of the pillar, lies one room to which for hundreds of years the reports from below were pushed under the door: every day a sheet that says "as before". Nobody ever opened one. The room was
never made to be lived in. Nobody tells the player. So there are two pictures of TWO DIFFERENT PLACES, and they are opposites.
INK FOR a.png: ONE SINGLE STROKE. White paper, and straight across it one broad stroke of dense black ink: the beam. Nothing else is dark but the hero. It is the emptiest picture of the whole game and the calmest: no wind, no birds, no storm, no rays.
- The beam: old black iron bands over dark timber, four big steps wide, quite flat and level, its upper side worn a little paler, plain edges without any railing; it runs from under the hero's feet straight into the depth, growing thinner, until it ends as a fine line in the haze.
- In its middle, forty metres ahead, stands the axle's upper pan: one very large round shallow scale pan of iron, polished by age, empty, a low rim round it, resting level on the beam. On it, small, sits ONE GROWN-UP FIGURE OF PALE INK with its back to us, upright, still, the same size and outline as the hero, without a face and without a
  weapon, its edges running out into the paper like a wash. That is the only other being in this picture: no other monster, and it is not frightening.
- To the left, far away and very pale, the white city in its pan on thin ropes; to the right, just as far, exactly AS HIGH and as large, the leaden city in its pan on chains with a few tiny dull lights. The two are level with each other: this must be seen at a glance.
- Deep below through the pale haze, small, faint, each known again: a plain with scattered furniture, a street winding round the pillar, a small customs yard. No clouds as a floor.
- THERE IS NO SCALE LAMP in a.png: the beam carries nothing at all. The only colour is a hardly visible warm tone in the hero's cord. This overrides what is said above about the lamp.
INK FOR b.png: THE OPPOSITE: hundreds of pale horizontal layers, warm paper white to light grey, with thin quiet lines of shade between them.
- The paper room: a high plain square room of pale stone. Sheets of old paper lie on one another from the floor up to the ceiling along all its walls, in great uneven banks like layers of rock, bulging and leaning gently, only their EDGES are seen, none of them ever unfolded; a narrow way leads between them through the room. No table, no chair, no
  bed, no window, no shelf, no books: nobody ever meant to live here. No writing on any sheet, no letters, no seals.
- At the front lies the door sill: a stone slab with two smooth hollows, worn by the knees of those who came here every day; a thick wad of sheets is stuck fast under the open door.
- At the far end an opening to the axle house: the end of a huge plain round iron axle in its bearing, dark, and beyond it a bright gate of bare paper sky.
- The SCALE LAMP stands outside the door, at the right in front, as always.
THE MONSTER of b.png: THE COPYIST, who wrote every report once more before it went up. A head taller than the hero, deeply bent, in a long narrow grey coat stiff with dried ink; both forearms end in one long wet writing brush each instead of hands; in place of a head it carries a thick wad of blank sheets, bound at the neck with thread, the top
leaf just turning. It stands ten metres ahead on the narrow way between the banks of paper, one brush lowered, a few wet black strokes on the floor before it. Its outline is clear against the bright gate behind. Sad and dutiful. No blood, no face, no letters.
In a.png and b.png the hero is the darkest thing in the picture, with the beam.`,
};
if (!LAND[name]) { console.error('Usage: node lands.mjs <field|pillar|street|foundry|lowpan|high|chain|mud|beam> [--again "..."]'); process.exit(2); }

const here = dirname(fileURLToPath(import.meta.url)), dir = join(here, '../../art-tool/build/soulwork-concepts', name);
mkdirSync(dir, { recursive: true });
copyFileSync(join(here, 'concepts/ink-a.jpg'), join(dir, 'ink-a.jpg'));

const prompt = `You are the art director of a small studio that makes a dark, melancholy action adventure seen from behind the hero. Paint a concept picture for a new
land of it with the built-in image tool.

ONE HAND. ink-a.jpg is the picture the owner chose; the first land of the game is built after it. Give it to the image tool as a reference. The new picture must look as if the
same painter made it in the same week: same ink, same paper, same brush, same amount of detail, same hero, same lamp. Copy neither its layout nor its place.

IT IS A SCREENSHOT OF THE FINISHED GAME, not a poster, not a book cover, not film: the plain camera of a third person game, about 4 metres behind and a little above the hero, field of
view about 55 degrees, everything in focus, no lens effects, no title, no text, no letters, no interface, no border. Landscape 16:9, as large as the tool gives.

THE WORLD IN SHORT. The dead have weight. A city stole that weight, cast it into lead and piled it on the low side of a balance larger than a mountain; so its own side rose above the clouds. Now nobody
can sink into the earth and die. The hero weighs almost nothing.

ALWAYS THE SAME
- The hero of ink-a.jpg from behind, standing, full figure with feet on the ground, a bit left of the middle, about 38 percent of the picture's height: a lean young grown person, short dark hair, short mantle of
  patched cloth with a hood lying on the shoulders, one dented plate on the left shoulder, rope and two small stone weights at the belt, wrapped boots, a plain straight sword held low in the right hand, a
  round shield of wood and iron on the left arm.
- The place of rest at the right side near the front, exactly the one of ink-a.jpg: the SCALE LAMP, an iron post with a small balance beam, on one arm the amber lamp of thick glass, on the other a round stone weight;
  at its foot a flat stone to sit on, slips of paper tied to the post with red cord. Its amber light lies on the ground around it. It is the ONLY warm light and, with the cord, the only colour in the picture.
- One monster, clear at one glance.

THIS LAND
${LAND[name]}

IT MUST BE BUILDABLE for phones: about 100 000 triangles on screen, unlit painted textures that already contain light and shade, plain distance fog. So: big clear forms from a kit of repeating pieces, detail as
paint and not as geometry, far things as flat layers. No reflections, no light shafts, no clouds of particles, no crowds of tiny objects. Hero, monster and the walkable ground are readable at once, also on a phone.

ORIGINAL: nothing that recalls a known game, film or book; no known armour, emblem, monster or place. No temples, pagodas, torii, dragons, bamboo hats.

WORK
- Make two pictures of the scene, a.png and b.png, that differ in composition (where things stand, how much is seen of what is above or below), not in what is there.
- Open each one and check it strictly beside ink-a.jpg: same hand; hero's proportions and hands, feet on the ground, one sword, one shield; the monster exactly as described; the ink of this land as described; only one warm
  light; 16:9; no text; looks like a running game; buildable. If one fails, make it again (at most two more tries each) and overwrite it.
- notes.md: one line per picture, what is good and what is wrong with it.
- Use no network and no other folder, install nothing, start no other program than needed for copying and looking at pictures.
${again ? `\nThis folder already holds your earlier work. What must become better:\n${again}\n` : ''}`;

const own = join(homedir(), '.local/bin/codex'), env = { ...process.env };
for (const key of ['OPENAI_API_KEY', 'CODEX_API_KEY', 'ANTHROPIC_API_KEY']) delete env[key];
const child = spawn(existsSync(own) ? own : 'codex', ['exec', '--ephemeral', '--skip-git-repo-check', '--ignore-user-config', '--sandbox', 'workspace-write', '--cd', dir,
  '--enable', 'image_generation', '-c', 'approval_policy="never"', '-c', 'web_search="disabled"', '--effort', 'high', '-'], { env, stdio: ['pipe', 'pipe', 'pipe'] });
const log = createWriteStream(join(dir, 'run.log'));
child.stdout.pipe(log); child.stderr.pipe(log);
child.stdin.end(prompt);
child.on('error', (e) => { console.error(e.message); process.exitCode = 1; });
child.on('exit', (code) => { console.log(name, 'exit', code, ['a', 'b'].filter((p) => existsSync(join(dir, p + '.png'))).join(' ')); process.exitCode = code ?? 1; });

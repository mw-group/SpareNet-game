# Writes the briefs of the bodies of the last three areas: the Chain (listener, linked, linkedone, scraper), the Mud Bed (unsettled, planted), the Beam (copyist).
# Who they are: soulwork/docs/CHAIN.md, MUD.md, BEAM.md. Sizes here are 07's proposal: compare with 02's boxes (soulwork/foes/boxes.ts) before queueing, the blows come afterwards on the accepted rigs.
# python3 soulwork-late.py; do not queue before the area's grey boxes have been walked.
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
pillar = runpy.run_path(os.path.join(here, 'soulwork-pillar.py'))
brief, RIG, ONCE, DULL, note, HUMAN, BODY = (pillar[k] for k in ('brief', 'RIG', 'ONCE', 'DULL', '_note', 'HUMAN', 'BODY'))
SHEET = ', and below it: the figure from the front AND FROM BEHIND on a black, a middle grey and a PAPER WHITE ground at 3 and at 10 metres with a man of 1.8 m as a grey outline beside it; the bare black silhouettes; the hard poses; 10 moments of every motion'
CREATURE = """ NOBODY HERE IS A NORMAL HUMAN ANY MORE: what they did for centuries has grown into head, skin and hands. Judge the back view and the bare silhouette first of all; never symmetrical; no tidy hair, no boots, no belt with buckles. All are grown-ups. Strange and sad, never disgusting, never fierce: worn like an old tool; no wound, no blood, no bones, no teeth.
"""
CHAIN = ['soulwork/art/concepts/chain.jpg', 'soulwork/art/concepts/chain-2.jpg']
IRON = """
WHERE IT STANDS. Inside a chain whose links are as big as houses: curved walls of black forged iron, broad dry brush strokes, rust, grey light through the gaps. People lived in the links and listened day and night whether a joint would crack. THE GROUND BEHIND THE FIGURE IS NEARLY BLACK OR RUST-BROWN: so the figure is lighter than the iron, calm pale and middle greys, with a pale rim along the outline.""" + CREATURE
RUST = '\n- Black, grey and white of ink; the only colour is a dull red-brown of rust, at most a tenth of the surface, and only where it is named above.'
MUD = """
WHERE IT IS SEEN. A wide soft plain at the very bottom: wet brown earth, shallow water, grass, a mild pale light, no wall anywhere. Hollows in the grass where people lay down to sleep. NOT black, not gloomy, no graves: the quietest place of the whole game. The figure must stand out by its outline and its paler or darker value against brown earth and soft green-grey grass.""" + CREATURE
EARTH = '\n- Greys of ink with the dull brown of the earth, and where grass is named a grey green; no bright colour.'

brief('sw-listener', """THE LISTENER: somebody who sat up all night to hear whether the joint was cracking, afraid to wake the others. It never went away. HALF ITS BODY HAS MELTED INTO THE IRON WALL: the whole left side, shoulder, hip and leg, passes without a border into a flat, hammered IRON SLAB, 1.7 m wide, 2.1 m high, 0.16 m deep, with uneven edges, which belongs to the model and is set against the game's wall.
The sign of it: ONE EAR AS BIG AS A COPPER BASIN, 0.62 m across, thick rolled rim, deep bowl, pressed flat against the slab, so heavy that the head has sunk down to it sideways. The EYES ARE GROWN OVER, smooth skin with two shallow hollows; the mouth is a small closed line, the free hand's finger is often before it. The free RIGHT arm is long, thin, ends in a hand whose knuckles have become one hard round knob like a hammer's head. Grey, thin, crouching, 1.35 m to the top of the back; a worn blanket over the free shoulder, felt wrapped round the one free foot.""",
  'On the wall of a link, 2 to 12 metres away, mostly from the front and slanting; never from behind the wall.' + IRON, 2600,
  f"""- SKELETON: an armature of its own, 'sw-listener', {HUMAN}: root (on the floor where slab and floor meet, never moves; the slab's back lies in the plane z = 0, the figure looks along +z), hips, spine, chest, neck, head, 'ear' (child of head); right shoulder, arm, fore, hand, fingers; right leg, shin, foot; 'cloth'. The melted left side hangs firmly on root.
- MESH: 'body', one texture 1024 x 1024; the ear gets a generous share.""" + RUST + """
- """ + RIG + """
  'listens' 4.0 s loop: quite still, ear against the iron; only the breath and the finger that goes to the mouth and sinks again.
  'uneasy' 2.4 s loop: presses the ear closer, the neck sinks towards it by 15 mm, slowly, and comes back, the free hand spreads on the iron.
- The skin must survive this: the free arm drawn back from the wall as far as it will go, 0.8 s, then the knob struck against the slab beside its own ear; the head torn from the wall and turned to the front; sunk down along the wall, arm on the floor, palm up.""", SHEET, BODY + CHAIN)

brief('sw-linked', """THE HAND-OVER-HAND: one fell, one reached after him, and the one who reached needed somebody to hold him too. FOUR PEOPLE, ONE BELOW THE OTHER, ONE SINGLE LONG CREATURE of 7.5 m, each of the four adding about 1.9 m to it. THEY ARE JOINED, THEY DO NOT HANG LIKE THE HANGED: hands clasped round ankles and wrists, every arm working, every back bent in pulling. The topmost hooks BOTH FEET AND KNEES over a cross beam (a thin grey stand-in, not exported) and lets the body down head first; each next one is held by the ankles by the one above, head down like it, and holds the next. NO ROPE ANYWHERE, nothing round any neck.
Centuries of pulling have made them longer: arms like drawn-out dough, 1.1 m, hands and ankles grown together where they hold, no fingers to be told apart there. The three upper ones HAVE NO FACE, only the crown of a head or a smooth turned-away cheek under a cloth. ONLY THE LOWEST HAS A FACE, worn, kind, exhausted, and it cannot lift it; its two arms reach down free, the only open hands, broad, palms forward.
All four differ in width, clothing and pose; the outline is a crooked, knotted chain that swings slowly, broad and narrow by turns, not a rope of four equal beads.""",
  'Between the storeys of a link, seen from below and from the side, 1 to 12 metres away; the beam is 8.9 m above the floor, the lowest hands end 1.4 m above it.' + IRON, 3200,
  """- SKELETON: ONE armature 'sw-linked', at most 46 bones: root (AT THE CROSS BEAM, y = 0, never moves, THE FIGURE LIES BELOW IT, y < 0; the game sets it at the beam's height), 'swing' (child of root), then for each of the four, from the top a, b, c, d: hips, spine, chest, head, one bone for both legs together, per side arm, fore; for d also 'handR', 'handL', 'fingersR', 'fingersL'. b is a child of a's hands, c of b's, d of c's, so that the whole length bends.
- MESHES: 'upper' (a, the topmost, ALONE) and 'lower' (b, c and d), cut at a's hands and closed on both sides: the game hides 'lower' when the creature comes apart; the cut shows closed fists that let go, no wound. One texture 1024 x 1024.""" + RUST + """
- """ + RIG + """
  'hangs' 5.0 s loop: a very slow swing, 0.25 m to each side at the lowest hands, running down through the four one after the other; the lowest hands open and close.
  'reaches' 2.0 s loop: all four stretched, the lowest hands 0.4 m lower, taut as a rope and quite still; only once, slowly, they sink 40 mm further and are drawn back.
- The skin must survive this: gathered up like an accordion close under the beam, a bundle only 2.2 m high, the arms of the lowest one stretched UPWARD past the beam with something heavy between the hands; pulled down to 8.2 m; the swing 1.2 m forward along +z; 'lower' away and the topmost left alone with empty open hands.""", SHEET, BODY + CHAIN)

brief('sw-linkedone', """ONE OF THE HAND-OVER-HAND AFTER IT HAS COME APART: it lies on the floor and crawls towards you, one hand still closed as if somebody were in it. Used three times at once, therefore cheap. A grown-up's body drawn long and thin by pulling, 1.9 m from hands to heels, 0.45 m high in the crawl; arms like drawn-out dough, 1.1 m; ANKLES WITH A GROWN-ON RING OF FINGERS, the hands of the one who held it, smooth and grey like a cuff of clay. The head hangs, a cloth has slid over it, no face. The same faded clothes as the four of 'sw-linked', the back torn open in folds, nothing beneath but grey cloth.""",
  'Three at a time on an iron floor, 1 to 8 metres away, mostly from above.' + IRON, 1200,
  f"""- SKELETON: an armature of its own, 'sw-linkedone', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, leg, shin, foot.
- MESH: 'body', one texture 512 x 512.""" + RUST + """
- """ + RIG + """
  'lies' 3.0 s loop: on its belly, one hand closed, breath.
  'crawls' 1.1 s loop at 1.3 m/s: pulls itself along by the arms, legs drag behind; a planted hand travels backwards at exactly 1.3 m/s, slip under 15 mm.
- The skin must survive this: raised on both arms, one hand reaching ahead 1.2 m at the height of a shin; rolled onto its back; curled up on its side.""", SHEET, BODY + CHAIN)

brief('sw-scraper', """THE RUST-SCRAPER: afraid that the chain would rust through, it has scraped at it a whole life, and so made it thinner and thinner. SHORT, 1.35 m, BROAD, 0.95 m across, bow-legged, bent forward, neck and head sunk into the shoulders. The signs of it: IT HAS NO HANDS: each fore-arm runs out into a BROAD IRON BLADE like a scraper's, 0.34 m wide, 0.42 m long, straight worn edge, pale where it has been ground, one a good deal longer than the other. On its back A SACK AS BIG AS ITSELF, 0.8 m, dull red-brown, full of rust powder, patched, a thin stream leaking from its lower corner. ITS FACE IS ONE THICK CRUST OF RUST, cracked like dry earth, without eyes; ONLY ONE EAR IS SCRAPED CLEAN, pale, almost white, and it turns the head by that ear.
From behind: a red-brown sack on two short legs with two iron blades out at the sides. Not a miner, not a dwarf of the fairy tale: no beard, no cap.""",
  'On iron floors and landings, 1 to 10 metres away, quick, always close to you.' + IRON, 3000,
  f"""- SKELETON: an armature of its own, 'sw-scraper', {HUMAN}: root, hips, spine, chest, neck, head; 'sack', 'sack2' (child of chest, a little late in every motion, sack also by scale 0.35 to 1 when it runs empty); per side shoulder, arm, fore, 'blade' (child of fore), leg, shin, foot; 'leak' (child of sack: the game's powder begins here).
- MESHES: 'body', 'sack' (full, at most 500 triangles) and 'flat' (the SAME sack empty, slack, hanging down the back in long folds with a slit in it, at most 300 triangles, on the same bones; the game shows only one of the two: show both states in the sheet). One texture 1024 x 1024.
- Red-brown here is allowed on the sack and the crust; blades, body and ear are greys.""" + RUST + """
- """ + RIG + """
  'scrapes' 2.2 s loop: bent, one blade scrapes along the floor before it, short strokes; the ear turns.
  'stalks' 0.6 s loop at 3.3 m/s, two quick bow-legged steps, both feet off the floor for a moment between them, blades held low at both sides; planted feet travel backwards at exactly 3.3 m/s, slip under 20 mm.
  'steps' 1.2 s loop at 1.2 m/s, the same, watching; same rule for the feet.
- The skin must survive this: one blade drawn back behind the hip with the trunk turned by 60 degrees, then thrust out ahead 1.5 m at the height of a belly; both blades crossed before the breast and torn apart; a leap backwards with one blade flung through the leaking powder; fallen on its face, sack over the head.""", SHEET, BODY + CHAIN)

brief('sw-unsettled', """THE UNSETTLED: one of those who dug themselves all the way down here to be allowed to sleep, and cannot. It has become so light that it does not stay lying. Thin, grey-white, 1.75 m, ITS WHOLE BODY A SHELL OF DRIED MUD that comes off in palm-sized flakes; under it only paler, smooth, calm skin like washed clay. The sign of it: BOTH HANDS DUG BROAD AND FLAT LIKE SPADES, 0.30 m wide, 0.36 m long, fingers grown together, dark wet earth up to the elbows. Hair and cloth are one crust with the mud; the back is the side one sees: a long bent row of flakes like bark, with a few blades of dry grass in it. The face is quiet, lids closed and dried shut, mouth a little open like a sleeper's.""",
  'Lying in a hollow of grass, on its side, its back to you, 1 to 10 metres away; sitting up; close round the hero.' + MUD, 2800,
  f"""- SKELETON: an armature of its own, 'sw-unsettled', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, hand (the spade), leg, shin, foot; 'flakeA', 'flakeB' (loose flakes on back and shoulder, child of chest).
- MESH: 'body', one texture 1024 x 1024; the flakes are calm large shapes with a dark edge, never crumbs or noise.""" + EARTH + """
- """ + RIG + """
  'lies' 5.0 s loop: on its left side, knees drawn up, BACK TOWARDS +z, one spade hand under the cheek; a slow breath; now and then it rises by 3 cm off the ground, and sinks.
  'floats' 4.0 s loop: 0.5 m above the ground, stretched out on its side, limbs loose, a slow turning by 10 degrees, reaching once for the ground.
  'walks' 1.8 s loop at 0.8 m/s, on its toes, arms half open before it; planted feet travel backwards at exactly 0.8 m/s, slip under 15 mm.
- The skin must survive this: sitting up from its side; both arms closed round somebody of 1.8 m who stands before it, cheek on his breast, spade hands flat on his back; hanging on him with drawn-up legs; sinking down along him; lying flat on its back at last, hands open.""", SHEET, BODY + ['soulwork/art/concepts/field.jpg'])

brief('sw-planted', """THE PLANTED: it bound stones all over itself to sink into the earth, and stuck at the hips. ONLY THE UPPER HALF STANDS OUT OF THE GROUND, 1.15 m high, and at ten metres it must be taken for AN OLD TREE STUMP IN THE GRASS: trunk as broad as it is high at the foot, bark-like folds of wet mud-brown cloth and skin, running out below into a skirt of earth and grass tufts, 1.5 m across, which hides where body and ground meet. HAIR AND GRASS ARE ONE: long grey-green blades fall from the head over face and shoulders to the ground; of the face only a chin and a shadow. Five or six flat round STONES are bound to back and breast with broad bands of cloth, one shoulder pulled low by the largest.
The sign of it: TWO VERY LONG ARMS, 2.7 m each from the shoulder, like roots, thick, jointed twice, which lie along the ground in the grass in two wide bends; broad quiet hands with the palms up.
From behind: a stump with stones and grass and two roots. No rot, no worms, nothing of a grave; tired and patient.""",
  'Alone in the grass or in shallow water, 1 to 12 metres away, from all sides.' + MUD, 3000,
  """- SKELETON: an armature of its own, 'sw-planted': root (on the ground, never moves), 'trunk' (child of root: the game's sinking is this bone going down by up to 0.9 m), spine, chest, neck, head; 'grassA', 'grassB', 'grassC' (hair, child of head); per side shoulder, arm, 'mid', fore, hand, fingers. The skirt of earth hangs firmly on root.
- MESH: 'body', one texture 1024 x 1024; grass as a few broad blades with a clear outline, two-sided, never thin hair cards.""" + EARTH + """
- """ + RIG + """
  'stands' 5.0 s loop: quite still, a breath, wind in the hair of grass, one hand turns its palm up a little more.
  'aware' 3.0 s loop: head lifted by 15 degrees, both hands feel their way through the grass by a hand's breadth.
- The skin must survive this: the right arm drawn far back along the ground until it points behind the back, then swept flat, 0.25 m above the ground, in a half circle to the left at its full 2.7 m; the same with the left; both arms closed round a stone of 0.5 m before the breast, head laid on it; trunk 0.9 m lower with only head, stone and fore-arms above the ground.""", SHEET, BODY + ['soulwork/art/concepts/field.jpg'])

brief('sw-copyist', """THE COPYIST: it copies the papers that come up from below once more and sends them further up, and has done so for so long that nobody is left up there to read them. BENT, 1.7 m high as it stands, back like a question mark, narrow, a long hem of grey cloth stained dark at the bottom. The signs of it: IT HAS NO HEAD, BUT A THICK STACK OF PAPER LEAVES on its neck, 0.34 x 0.26 m, 0.30 m high, a little askew, bound at the back by one seam, so that THE WIND TURNS THE LEAVES at the front; on every leaf THE VERY SAME few grey strokes, no letters that can be read. BOTH HANDS ARE PENS: the fore-arms grow into long shafts that end in a broad brush of 0.5 m, wet, black, dripping ink; one is worn short and splayed, the other long.
From behind: the seam of the stack, a hump of rolled sheets tied across the back, the two brushes trailing on the floor. Paper-white parts carry 25 to 40 percent of grey in their shadows, or they vanish before the paper.""",
  'Between walls of stacked paper and in empty stone rooms, 1 to 10 metres away; one of them sits beside a heap and writes.' + """
WHERE IT STANDS. The top of the great pillar: narrow stone stairs, rooms filled with paper to the ceiling, pale, dusty, grey light. THE GROUND BEHIND IT IS PALE: it is drawn with a firm dark outline.""" + CREATURE, 2800,
  f"""- SKELETON: an armature of its own, 'sw-copyist', {HUMAN}: root, hips, spine, chest, neck, 'stack' (in place of the head), 'leafA', 'leafB' (single leaves that turn over from the front, child of stack); per side shoulder, arm, fore, 'pen', 'tip' (the brush, bends when dragged), leg, shin, foot; 'hemF', 'hemB'; 'sheet' (child of chest: the sheet it writes and dries, held at the short pen).
- MESHES: 'body' and 'sheet' (one leaf, 0.4 x 0.55 m, two-sided; the game shows it only while it writes and dries). One texture 1024 x 1024.
- Only black, grey and white of ink; no colour anywhere on it.
- """ + RIG + """
  'stands' 4.0 s loop: brushes on the floor, a leaf turns over, another; the stack tilts as if to compare two of them.
  'walks' 1.2 s loop at 1.5 m/s, small dragging steps, brush tips trail over the floor; planted feet travel backwards at exactly 1.5 m/s, slip under 15 mm.
  'writes' 3.2 s loop, SEATED ON THE FLOOR, legs folded, sheet on the knee, the long pen writes line after line, always the same line.
- The skin must survive this: the long brush drawn back over the shoulder, then swung flat over the floor in a half circle, 2.2 m out, tip bent by the drag; both brushes raised and struck down ahead; standing still with the sheet held up before the stack, bent to it, blowing it dry, the whole side open; sunk down on its knees, leaves falling forward one after the other.""", SHEET, BODY + ['soulwork/art/concepts/pillar.jpg', 'soulwork/art/concepts/pillar-2.jpg'])

for n in ('sw-listener', 'sw-linked', 'sw-linkedone', 'sw-scraper', 'sw-unsettled', 'sw-planted', 'sw-copyist'): note(n, ONCE, DULL)

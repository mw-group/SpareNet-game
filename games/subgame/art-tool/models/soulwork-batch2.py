# Writes the briefs of the bodies of the second batch of soulwork: the cold foundry, the street of the morning weighing, the low pan with its boss.
# Who they are: soulwork/docs/FOUNDRY.md, STREET.md, LOWPAN.md. Sizes and forms: soulwork/foes/boxes.ts. Moves: soulwork/content/foes.ts, docs/FOES.md.
# The blows come afterwards, on the accepted rigs. python3 soulwork-batch2.py; do not queue before the grey boxes have been walked.
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
pillar = runpy.run_path(os.path.join(here, 'soulwork-pillar.py'))
brief, RIG, ONCE, DULL, note, HUMAN = (pillar[k] for k in ('brief', 'RIG', 'ONCE', 'DULL', '_note', 'HUMAN'))
SHEET = ', and below it: the figure from the front on a black, a middle grey and a pale ground at 3 and at 10 metres with a man of 1.8 m as a grey outline beside it; the hard poses; 10 moments of every motion'
ART = 'soulwork/art/concepts/'
BODY = pillar['BODY']
SAD = ' They were careful, tired, ordinary people, never savages. All are grown-ups. Strange and sad, never disgusting: where a body has changed it is dry and worn like an old tool; no wound, no blood, no bones laid bare.'
HUES = '\n- Only black, grey and white of ink; no colour anywhere on it.'

FOUNDRY = """
WHERE IT STANDS. A foundry without fire, cut into a black cliff: hard, still, silent. The molten lead is COLD and white as milk, like paper nobody has drawn on, and the only light comes from it, FROM BELOW. The ground behind the figure is mostly pure black, sometimes the white pool: so its upper edges carry a thin pale rim, its under sides are the lighter ones, its core is dark. Here people melted the weight that had been taken from others and cast it, again and again,
because it would not become square and even: it always turned back into the thing somebody had loved.""" + SAD
STREET = """
WHERE IT STANDS. A street of small houses that hang on ropes, early morning, thick wet mist: soft edges, everything far away only a pale rim, the ground behind the figure is LIGHT GREY or paper white. So the figure is a dark shape with soft, washed edges, two or three calm tones, and has to be read as a silhouette at 15 metres. It is met only in back lanes, in yards full of washing and under the houses. In this street everybody hides a little of their own weight every morning, so that the scale does not find it.""" + SAD
LOWPAN = """
WHERE IT STANDS. The lower pan of a huge scale, which has been sinking for centuries; with every storey it sank they built a new street on the roofs of the last one. Thick ink laid over ink: low, flat, broad shapes, hardly any sky, small warm lights that come from windows IN THE GROUND, so from below. The ground behind the figure is dark to middle grey: a thin pale rim above, a little lighter from below. Everything here is held up by somebody who had said it was only for a moment.""" + SAD

# ───────── the cold foundry ─────────

brief('sw-striker', """The striker: one of the two who beat the same piece of lead, turn about, for centuries; the game puts TWO of the same model round the hero, one to each side. They never look at each other, only at the piece. 1.80 m, square, heavy forearms, thick neck, head sunk forward, face without expression, eyes fixed on one point on the floor 1.3 m ahead. Hair shorn, ears stopped with wool.
The sign of it: AN APRON OF LEAD, stiff as a board, from the breast to the shins, pale grey, dented by a thousand splashes, hung on two straps, and a LONG SLEDGE HAMMER, haft 1.40 m, with a big square lead head 0.34 x 0.30 x 0.60 m, its striking faces almost WHITE and polished. Dark work shirt with sleeves rolled up, bare forearms, trousers, wooden soles. The right arm has grown a third thicker than the left.""",
  'Two of them at right angles to each other, 1.5 to 3 metres from the hero, the hammer high over the head or on the floor.' + FOUNDRY, 2800,
  f"""- SKELETON: an armature of its own, 'sw-striker', {HUMAN}: root (on the floor, never moves), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, leg, shin, foot; gripR, gripL (as in refs/sw-body.glb); 'apron1' (child of chest), 'apron2' (child of hips): the apron does not bend, it swings as two boards. The hammer hangs on gripR, the left hand is led along the haft.
- MESHES: 'body' and 'hammer' (at most 260 triangles; grip 0.12 m above the haft's end), one texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  'stands' 2.6 s loop: hammer head on the floor before it, both hands on the haft; the head nods the beat, very slightly, at 0.65 and 1.95.
  'trudge' 1.2 s loop, two steps at 1.5 m/s, hammer over the right shoulder; planted feet travel backwards at exactly 1.5 m/s, slip under 15 mm.
  'work' 2.6 s loop: what it does while nobody comes: lifts the hammer over the head (0.7), lets it fall to the floor 1.5 m ahead (hits at exactly 1.0 s, a short stop, no bounce), leaves it there until 1.4, takes it back. The game starts the second figure 1.3 s later, so that they strike by turns.
- The skin must survive this: hammer straight up over the head with both arms and trunk bent back 20 degrees; both arms wide to the sides over the head; hammer head on the floor 2.2 m ahead with one long step; one knee on the floor; lying on the belly.""", SHEET, BODY + [ART + 'foundry.jpg'])

brief('sw-ladler', """The ladler: see it at the left of refs/foundry.jpg, that is it. A caster who pours the same piece again and again, bent, big loose hood, one looks into the black of it and sees only a pale chin; the face always looks into the ladle, never up. 1.80 m though bent, long dark smock and leather apron, feet in thick white crusts of lead that has set on them.
The sign of it: BOTH ARMS HAVE GROWN TOGETHER from the elbows on into ONE long handle, skin that becomes dark iron without a border, 1.65 m from the elbows to a round LADLE 0.46 m across, and in it the WHITE lead, the brightest thing. However the body stands, that white surface lies LEVEL.""",
  'One at the edge of a white pool, 1.5 to 8 metres away; from the front when it pours, from behind when it runs back to the pool with the empty ladle.' + FOUNDRY, 2800,
  f"""- SKELETON: an armature of its own, 'sw-ladler', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, leg, shin, foot; then ONE chain in the middle: 'handle1' (where the forearms meet), 'handle2', 'bowl'; 'lead' (child of bowl; turned in every motion so that the surface stays level; scale 0 = empty); 'smockF', 'smockB' (child of hips). The two elbows are led to the handle, its middle in front of the breast.
- MESHES: 'body' (with handle and bowl) and 'lead' (the white disc with a slightly curved rim, at most 40 triangles, skinned to 'lead'; the game hides it when the ladle is empty). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  'holds' 3.0 s loop, ladle FULL, held level before it at the height of the knee; the face follows the surface, a tremble goes through the handle and is corrected.
  'shuffle' 1.6 s loop, full, two small careful steps at 1.0 m/s, nothing may spill.
  'hollow' 2.0 s loop, EMPTY: the ladle upside down over the right shoulder, bowl behind the back, like a spade; it looks for the pool. The two states must be told apart as black shapes at 10 m.
  'hurries' 1.0 s loop, empty over the shoulder, two hasty bent steps at 2.4 m/s. Planted feet travel backwards at exactly the given speeds, slip under 15 mm.
- The skin must survive this: ladle far back beside and behind the right hip, trunk turned 45 degrees after it; ladle lying on the floor straight ahead, 2.3 m before the feet; ladle upside down high over the head; kneeling with the bowl 0.3 m below the floor's edge; lying on the belly, ladle ahead.""", SHEET, BODY + [ART + 'foundry.jpg'])

brief('sw-miscast', """The miscast: those pieces of lead that would not become square, not after the fifteenth time, and crept together. NOT a human being and nothing of one: no face, no hands, no child. A creature put together from cast things, all pale grey LEAD with darker hollows and rounded, half forgotten edges: its shoulders and trunk are a WINDOW FRAME, four bars and a cross bar broken in the middle, one looks right through it; its arms are the ribs of an UMBRELLA, thin, jointed, dark, with a few torn rags of
lead sheet between them; its back carries the SPOUT AND LID OF A KETTLE; its legs are the two turned legs of a chair, with little crossbars. On every piece at the foot a row of punched dots. In the middle of the frame, hanging in it like a clock's weight, a small smooth lump the size of a fist: 'seed', WHITE and bright: that is what it is about.
ONE BODY, THREE FORMS, and each must be known at once by its black shape: LOW: on all fours like a table, 1.0 m high, wide; TALL: on two stretched legs, thin, 2.8 m high, arms hanging; LONG: 1.5 m high, both ribs spread far out to the sides like an open umbrella, 3 m wide.""",
  'One, alone on a wide floor, 1.5 to 8 metres away.' + FOUNDRY, 3000,
  """- SKELETON: an armature of its own, 'sw-miscast': root (on the floor, never moves), 'core' (the frame's middle), 'barT', 'barB', 'barL', 'barR', 'cross' (children of core, each moves its bar by itself), 'seed' (child of core), 'spout' (child of core); per side 'arm', 'fore', 'tip' (child of core), 'leg', 'shin' (child of ROOT, so that the frame can rise and sink between them). Lead flows: arms, fores, legs and shins may be stretched along their length to 3.3 times and shortened to half by scale; build and weight them so
  that thickness stays the same and joints stay closed. Rest pose: the frame upright 1.0 m above the floor, limbs 30 degrees off.
- MESHES: 'body' and 'seed' (at most 80 triangles; material name ending in _glow), one texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  Low: 'crouches' 2.0 s loop, 'creeps' 0.8 s loop, 2.9 m/s, crosswise like a cat made of furniture. Tall: 'towers' 3.0 s loop, sways like a thing set up badly, 'stalks' 1.6 s loop, 1.5 m/s, on stilts. Long: 'spreads' 2.6 s loop, the ribs open and shut by a hand's breadth, 'sways' 1.2 s loop, 1.9 m/s. Feet slip under 20 mm at these speeds. With every step ONE bar shifts by 2 to 4 cm and clicks back: it never quite remembers its own shape.
  'melt01', 'melt12', 'melt20', 0.9 s, once: from the first pose of one form to the first pose of the next one (0 low, 1 tall, 2 long): it sinks together into itself and rises as the other.
- The skin must survive this: fallen APART: every bar, limb and the spout lying by itself round about within 0.9 m, the seed bright between them on the floor; lying at full length on the belly, 3.3 m long; one leg drawn up high; one arm stretched to 4.3 m straight ahead.""", SHEET, BODY + [ART + 'foundry.jpg'])

brief('sw-trimmer', """The trimmer: cut the burr off the ingots for centuries and cannot bear anything that sticks out. Small, quick, narrow, 1.30 m tall when it stands bent as always. It has trimmed itself too: a smooth oval head without hair, ears or nose, two small attentive slanting eyes and a thin line for a mouth, narrow shoulders, no fold, no button, no lace, no belt: a dark close fitting suit like a glove, everything ends exactly at an edge.
The sign of it: both HANDS ARE SHEARS, each two blades 0.60 m long that open at the wrist, dark iron with edges almost WHITE. Thin legs, flat shoes. The body is a grown up's who has been made small by cutting, NOT a child: long face, thin old neck, the proportions of an adult.""",
  'One to three, very quick, round the hero at 2 to 3 metres.' + FOUNDRY, 2400,
  f"""- SKELETON: an armature of its own, 'sw-trimmer', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, 'cut' and 'edge' (the two blades, both children of fore, each turns by up to 60 degrees), leg, shin, foot.
- MESH: 'body', one texture 512 x 512, the blades and the head get the larger share.""" + HUES + """
- """ + RIG + """
  'snips' 1.6 s loop: bent forward, both shears before the breast, points down; one snaps, then the other; the head turns in small jerks and measures.
  'scurries' 0.5 s loop, two steps at 3.6 m/s, low, blades folded back along the forearms; slip under 20 mm.
- The skin must survive this: both arms flung wide open at the height of the breast, all four blades spread; both arms straight ahead, shut; kneeling with the trunk bent 60 degrees and both points on the floor; lying curled up on the side.""", SHEET, BODY + [ART + 'foundry.jpg'])

# ───────── the street of the morning weighing ─────────

brief('sw-weigher', """The morning weigher: see the dark shape at the right of refs/street.jpg. He goes from house to house every morning, weighs everybody and takes what is over; he has carried all of it on himself for centuries and has never handed anything in. 2.5 m tall although deeply bent, thin legs like a wading bird's in dark stockings, a long narrow official's coat, washed out at the hem.
The signs of it: THE BACK IS A ROW OF BRONZE PANS, five or six, one above the other from the hips to the neck, overlapping like the plates of a spine, dark with pale rims; and over both shoulders, from front to back, lies a BEAM 3.5 m long, pale wood with notches: at its front end on three short chains a flat PAN 0.60 m wide, at its back end a lead WEIGHT as big as a head. The right hand has become an iron HOOK; the left is long, thin, polite. The face long, narrow, attentive, a grey moustache cut straight, small round spectacles without glass.""",
  'One, later two, in a narrow lane, 1.5 to 11 metres away; often he only bends, weighs, nods and walks on.' + STREET, 3200,
  f"""- SKELETON: an armature of its own, 'sw-weigher', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, hand (right: the hook), leg, shin, foot; 'pans1', 'pans2', 'pans3' (rows of the back, on spine and chest); 'coatF', 'coatB'; 'beam' (child of chest, turns up and down by 70 degrees about the shoulders), 'dish' and 'poise' (children of beam; in every motion turned so that they hang truly down, with a little swing).
- MESHES: 'body' and 'beam' (with pan, chains as thin rods and weight, at most 420 triangles). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  'waits' 4.0 s loop: stands bent, the beam plays by three degrees and he watches it; writes something down in the air with one finger of the left hand.
  'rounds' 1.5 s loop, two long slow steps at 2.0 m/s, the beam swings against the steps; planted feet travel backwards at exactly 2.0 m/s, slip under 15 mm.
- The skin must survive this: trunk bent forward 75 degrees, front pan on the floor 2.3 m ahead; front end high in the air, back weight on the floor 1.6 m behind him, and the other way round; a full turn with the beam level at 1.2 m; one leg kicked forward at hip height; one knee on the floor; lying on the belly under the beam.""", SHEET, BODY + [ART + 'street.jpg'])

brief('sw-underfloor', """The underfloor: somebody who nailed himself in under the boards of the house together with all he had saved, so that nobody should weigh him. Mostly one sees nothing but TEN FINGERS in the crack of a floor. Pulled out he is LONG AND FLAT, 2.1 m from crown to toes and nowhere thicker than 0.14 m, like something that lay under a carpet, broad flat ribs under a shirt that has taken on the stripes of the boards; a flat broad face with wide apart eyes that blink in the light.
The sign of it: two very large, bony, pale hands, almost WHITE, with nails that have become broad and hard like chisels, thin arms 1.0 m long. He holds a small flat bundle pressed under his shirt.""",
  'Under a wooden floor on which the hero walks, seen from above at 1 to 4 metres; twice in its life it lies on the boards.' + STREET, 2200,
  """- SKELETON: an armature of its own, 'sw-underfloor': root (on the TOP of the floor, y = 0, never moves), 'all' (child of root: carries the body up and down), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, 'fingA', 'fingB' (index and the rest, two joints each), thumb, leg, shin, foot; and three boards: 'board', 'left', 'right' (children of root).
- MESHES: 'body' and 'boards': three old floor planks, worn dark wood, 4 cm thick: middle 0.34 x 1.30 m, left 0.44 x 1.20, right 0.46 x 1.20, lying side by side with 1 cm gaps, tops at y = 0.02, scratched grooves round the cracks, nails. The game lays them into its own wooden floor: calm, grey, plain. One texture 1024 x 512.""" + HUES + """
- THE BODY STANDS UPRIGHT UNDER THE FLOOR in most motions, arms straight up; what is below y = 0 is not seen in the game.
- """ + RIG + """
  'listens' 4.0 s loop: all of it is 1.3 m below; only four finger tips feel along the crack between two boards, stop, listen.
  'drags' 1.2 s loop: nothing but the middle board lifts by 3 cm and falls back.
- The skin must survive this: hands through the lifted boards, grasping at an ankle 0.35 m above the floor; both hands flat on the boards; the whole body lying long and flat on its belly on the floor, arms ahead.""", SHEET, BODY + [ART + 'street.jpg'])

brief('sw-hungout', """The hung-out: weighed so often that nothing was left; the family pegged it to the washing line so that the wind should not take it. It hangs among sheets. A PERSON AS FLAT AS A SHIRT: 1.95 m from the shoulders to the toes, 0.62 m wide, 2 to 5 cm thick, long thin shirt sleeves in which the arms hang flat, trouser legs, flat long feet a hand's breadth above the floor. The skin is like washed linen, pale grey, with fold lines as from ironing. The face is flat too, seen from the front a gentle sleeping face, drawn with few strokes, from the side only a line.
The signs of it: TWO BIG WOODEN PEGS on the shoulders, and the shadow of ten FINGERS through the cloth. Beside a real sheet it must be nearly the same tone: one should walk past it once.""",
  'Hanging in a yard full of washing, 1 to 7 metres away, seen from the front, from the side and from below; at the end it lies on the ground like fallen washing.' + STREET, 1600,
  """- SKELETON: an armature of its own, 'sw-hungout': root (on the floor under it, never moves), 'all' (child of root, at the line, y = 2.30), 'pegL', 'pegR' (children of all), then a sheet of bones: 'chest', 'belly', 'thigh', 'low' one below the other, 'neck', 'head'; per side 'arm', 'fore', 'hand'; 'legL', 'legR', 'footL', 'footR'. It bends like cloth, softly, never at one line.
- MESH: 'body' (front and back side both modelled, no single sheet; at least 14 rows from shoulder to hem so that it can billow). One texture 512 x 512. The line itself is drawn by the game.""" + HUES + """
- """ + RIG + """
  'hangs' 5.0 s loop: hardly moves, while real sheets do: a slow breath goes down through it from the shoulders to the feet; once the fingers of one hand close.
- The skin must survive this: billowed up from below like a sail, belly at 1.9 m, arms spread wide; wrapped round a standing man of 0.5 m width; one arm thrown out straight; hanging from one peg only, slanting; lying flat and crumpled on the floor.""", SHEET, BODY + [ART + 'street.jpg'])

# ───────── the low pan ─────────

brief('sw-paving', """The paving: when the road sagged somebody lay down under it, only for a moment. He is still there: as long as nobody comes he is a PIECE OF THE ROAD. A broad, short, thickset man, 1.9 m when he stands bent, with thick thighs and a neck like a bull; back, neck and upper arms have grown together with a PAVING STONE, a real one: 1.24 x 1.24 m, 0.15 m thick, worn by feet, corners chipped, dark joints with dust at its rim. He holds it from below at the edges with both hands over his shoulders.
The sign of it, standing: a big square on two short legs, like a walking table top; the front, breast and belly, is soft, pale and unprotected, a simple shirt pressed smooth. The face is broad and patient, one cheek flattened, hair full of dust.""",
  'Lying in a paved street, only the stone visible, a finger higher than its neighbours; then standing before the hero at 1.5 to 4 metres.' + LOWPAN, 2800,
  f"""- SKELETON: an armature of its own, 'sw-paving', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, leg, shin, foot; 'slab' (child of chest; in one blow it is lifted off the back over the head with both hands).
- MESHES: 'body' and 'slab' (at most 160 triangles, skinned to 'slab'; under it the back is modelled, bare, with the print of the stone). One texture 1024 x 1024; the stone's upper side gets 400 x 400 of it: big calm grey paving like in refs/lowpan.jpg.""" + HUES + """
- """ + RIG + """
  'lies' 2.0 s loop: flat on the belly under the ground, the slab's top exactly level at y = 0.03, only four finger tips on each side over its rim; the stone rises and sinks by 4 mm with the breath. Everything but slab and finger tips is below y = 0.
  'stoops' 3.0 s loop: stands bent forward 30 degrees under the stone, shifts the weight from one leg to the other.
  'trudge' 1.6 s loop, two steps at 1.5 m/s; planted feet travel backwards at exactly 1.5 m/s, slip under 15 mm.
- The skin must survive this: from lying to standing in 0.3 s; the slab held up in both hands with straight arms over the head; the slab brought down flat on the floor 1.9 m ahead; trunk turned 60 degrees with the stone's edge leading; one knee on the floor.""", SHEET, BODY + [ART + 'lowpan.jpg'])

brief('sw-turntaker', """The turn-takers: two grown-ups who had agreed to carry each other by turns, each a stretch; see them in the middle of refs/lowpan.jpg. One walks deeply bent, the OTHER HANGS ON HIS BACK, arms over his shoulders, legs round his hips, cheek between his shoulder blades, EYES SHUT, peaceful. Together 2.2 m high. Later they change: the one who slept carries, the one who carried sleeps, so both must be good from all sides.
A, who carries first: broad, dark ragged coat and hood, bare feet, long hands that almost touch the ground, a face that looks at the road. B, who hangs first: slighter, taller, long PALE coat, hair to the shoulder, grey at the temples; bandaged feet. Dark one and pale one: so one sees at once who carries. A broad strap of leather goes round both.""",
  'One pair on a sloping street, 1.5 to 11 metres away.' + LOWPAN, 3200,
  """- SKELETON: one armature 'sw-turntaker': root (on the floor, never moves), and two complete simple people as children of root: 'a-' and 'b-' before every name: root, hips, spine, chest, neck, head; per side arm, fore, hand, leg, shin, foot; at most 46 bones. In every motion the hanging one is led by the back of the one who carries, hands and knees hold on.
- MESHES: 'a', 'b' (about 1500 triangles each) and 'strap' (at most 100, follows both chests). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  'carries' 3.0 s loop, A under B: breathes, hitches B up by a hand's breadth once; B's fingers close in sleep. 'carries2' 3.0 s loop, B under A: bent deeper, knees shake.
  'walks' 1.4 s loop, A under B, two steps at 2.1 m/s. 'walks2' 1.8 s loop, B under A, two heavy steps at 1.6 m/s. Planted feet travel backwards at exactly these speeds, slip under 15 mm.
- The skin must survive this: the legs of the one on top floating out straight behind while the lower one spins; A on both knees and B standing on the ground beside him; B taking A up; both falling over backwards; both lying side by side on their backs, hands still touching.""", SHEET, BODY + [ART + 'lowpan.jpg'])

brief('sw-sunk', """The sunk: one who did not move away when his street went under. TWO HANDS that come through the surface of the lead ground, sometimes HALF A FACE: forehead, two open eyes, the bridge of the nose, not the mouth. Hands and arms up to the elbows are covered with a skin of dull grey lead, the finger tips almost WHITE; they do not grasp like claws, they ask: open palms, spread fingers. Drawn out altogether he is a thin man in a shirt and braces, 1.75 m, everything grey with lead, surprised by the air.""",
  'In a flat field of dull lead between paving stones, seen from above, 0.5 to 7 metres away.' + LOWPAN, 2000,
  f"""- SKELETON: an armature of its own, 'sw-sunk', {HUMAN}: root (on the lead's surface, y = 0, never moves), 'all' (child of root: carries the body up and down), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, 'fingers' (two joints), thumb, leg, shin, foot; 'wave' and 'wake' (children of root).
- MESHES: 'body', 'wave' (a flat round swelling of the lead's surface, 0.8 m wide, 7 cm high, its rim running out to y = 0 without an edge, dull grey with one paler ring) and 'wake' (a flatter one behind it). One texture 512 x 512.""" + HUES + """
- """ + RIG + """
  'still' 3.0 s loop: everything 1.4 m below; the wave rises to 3 cm and sinks. 'ripples' 0.9 s loop, 2.5 m/s, moves forward under the surface: wave and wake pulse; nothing else is seen.
- The skin must survive this: arms straight up out of the lead, hands grasping an ankle; both hands flat on the surface, half the face between them; lying on the belly on the surface, arms ahead.""", SHEET, BODY + [ART + 'lowpan.jpg'])

brief('sw-allbearer', """THE BEARER OF ALL, the boss of the low pan. He is the one who never said "only for a moment"; he said: "Put it here with me." So everybody did, and nobody came back for it. See the hill with a head at the top of refs/lowpan.jpg. An immense, gentle, tired man, 3.6 m high ALTHOUGH he is bent by 48 degrees; upright, which he has not been for centuries, he would be 4.4 m. Broad as a gate, long heavy arms that reach the ground, enormous open hands, calves like pillars, bare feet. His face always looks at the ground: broad, plain, bearded, kind, with heavy eyelids. A sleeveless coat of
thick dark cloth, patched, a wide girdle of rope, felt pads on both shoulders.
The sign of him: ON HIS BACK A HILL OF LEAD as big as himself, about 1.9 m wide, 1.8 m high, 2.0 m deep, everything lead, no bundles, no chests, no hands or faces in it. At the top and outside it is SQUARE INGOTS, pale and clean; further in the pieces get rounder and less certain; NEAREST TO HIS SKIN one still sees what they were: an UMBRELLA, a WINDOW, a KETTLE. They lie as if somebody had put each of them down with care.
Under the hill his back has a deep smooth HOLLOW the shape of its foot, pale and polished; it is seen only at the end.""",
  'One of him, 1.5 to 14 metres away, seen from below by a hero of 1.8 m, on a round floor in the middle of the pan; at the start from far away as a hill that breathes.' + LOWPAN, 6500,
  f"""- SKELETON: an armature of its own, 'sw-allbearer', {HUMAN}: root (on the floor, never moves), hips, spine, chest, neck, head, jaw; per side shoulder, arm, fore, hand, 'fingers' (two joints), thumb, leg, shin, foot; 'coatF', 'coatB'; 'hill' (CHILD OF ROOT, led by the chest in every motion, so that it can slide off behind him at the end), 'hillA' (top row of ingots, child of hill), 'hillB' (middle), 'hillC' (umbrella, window, kettle).
  REST POSE STANDING UPRIGHT with the back free and the hill standing on the floor 1.6 m behind him: so the hollow is modelled and painted properly.
- MESHES: 'body' (at most 4300 triangles, head, hands and the hollow get a generous share), 'hill' (at most 1900) and 'lump' (ONE single pale ingot, 0.8 m wide, half square, at most 60; the game lets it fall on the hero's place: skinned to root only and standing at the origin, hidden by the game until then). One texture 1024 x 1024.""" + HUES + """
- """ + RIG + """
  Part 1, standing bent: 'stoops' 4.0 s loop: breathes, the whole hill rises and sinks by 6 cm; 'treads' 2.2 s loop, two steps at 1.9 m/s. Part 2, one hand on the ground: 'leans' 4.0 s, 'treads2' 2.6 s, 1.6 m/s. Part 3, both hands on the ground, knees almost too: 'crawls' 4.0 s, 'treads3' 2.8 s, 1.1 m/s, no higher than 2.4 m. Planted feet AND hands travel backwards at exactly these speeds, slip under 25 mm; every step ends with the hill settling 0.1 s late.
- The skin must survive this: one shoulder low as the hip and all of him behind it; one knee on the floor, both fists on the ground 2 m ahead; both arms high over the head and down; one hand stretched out open, 3 m ahead of his feet, palm up, at the height of a man's breast; sitting on the ground, legs ahead; crawling at full length; and once STANDING TRULY UPRIGHT with free back, looking at the sky.""",
  ', and below it: from the front on a black, a middle grey and a pale ground with a man of 1.8 m as a grey outline beside him, in all three parts and upright with the hill behind him; the face large, the open hand large, the hollow large; the hard poses; 10 moments of every motion', BODY + [ART + 'lowpan.jpg'])

for n in ('sw-striker', 'sw-ladler', 'sw-miscast', 'sw-trimmer', 'sw-weigher', 'sw-underfloor', 'sw-hungout', 'sw-paving', 'sw-turntaker', 'sw-sunk', 'sw-allbearer'): note(n, ONCE, DULL)

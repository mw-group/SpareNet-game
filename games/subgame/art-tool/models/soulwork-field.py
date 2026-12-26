# Writes the briefs of the second area of soulwork, the Dropfields: three foes, the Household in both its shapes, five new things to hold or throw.
# What they are follows soulwork/docs/FIELD.md. Do NOT queue them before 05 has walked the grey box once: sizes and moves may still change.
# The blows come later, on the accepted rigs, in a file of their own (names agreed with 02, times: soulwork/content/foes.ts):
#   shutin    gulp slam fall tip whirl
#   catcher   listen catch crush missed sweep
#   rummager  throw run swing swing2 scatter heavy
#   household lurch kick kick2 grab catch sit collapse, limp1 limp2 limp3 (one, two, three legs gone: standing and walking)
#   kin       ring ringback close fling relink count2, each for 6, 5, 4 and 3 people
#             count2: one after the other stamps a foot on the boards, six times, the first at 0.35 s, 0.35 s apart, then a rest of 0.9 s, at 3.0 s all reach out together
#   all       notice hurt open killed rise die
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
second = runpy.run_path(os.path.join(here, 'soulwork-second.py'))
base, brief, BODY, RIG, FAMILY, STYLE = (second[k] for k in ('base', 'brief', 'BODY', 'RIG', 'FAMILY', 'STYLE'))

PLACE = """
WHERE IT STANDS. The Dropfields: a wide empty plain under a pale sky, dry brush, much bare paper, wind from the left. Everything the city above became too fond of was pushed over its edge and fell here: chairs, doors, clocks, and then the people who had sat in the chairs. Nobody
dies of the fall. Nothing here is rubbish: every piece was somebody's favourite, so furniture is well made, much used, and painted with love, never as junk. The ground is PALE, so the figure needs its large dark and middle patches there, and the pale rim for the black heap of furniture behind it.
Everyone here is a grown-up; there are no children in this game. Sad and strange, never disgusting: where people and things have grown together it is dry and quiet like a tree grown round a fence, no wound, no flesh laid bare."""
SHEET = ', and below it: the figure from the front on a black, a middle grey and a pale ground at 3 and at 10 metres; the hard poses; 10 moments of every motion'
PARTS = """- Name the parts that the game hides or shows as separate meshes, exactly as written; where a part is taken away no hole may be left in what remains.
"""

brief('sw-shutin', """The shut-in: someone who would not leave their wardrobe, was thrown down together with it, and has grown into one thing with it. As long as it waits one sees A WARDROBE and nothing else: 1.10 m wide, 0.60 m deep, 2.10 m high, dark varnished wood with a simple moulded top, two doors, small paper
flowers painted on the panels and half rubbed off. The handles are missing on the outside, only their four holes are there; they are screwed on INSIDE. It leans among real wardrobes of the same size and make. The one sign: one door stands open BY THREE FINGERS, behind the gap it is black, with a hint of a pale eye and four pale finger tips that hold the door from inside.
When it rises it stands on two short thick legs in darned striped stockings and house shoes, which come out where the plinth was, and two long thin pale arms reach out of the gap. The doors are its jaws and its shield. When they open wide one sees inside: hanging dark clothes, and between them, half cloth, half person, someone tall and old, pale as paper, folded together
to fit, knees at the chin, a mild shy face, hair flat from the lid. The inside is the LIGHTEST thing on it: open doors must be read from 12 metres as a tall pale figure in a black frame. The back is one bare board with a chalk number.""",
  'One of it, 1.5 to 12 metres away; first as furniture, then from the front, once from behind. Closed: a wardrobe. Open: strike there.' + PLACE, 2800,
  """- SKELETON: an armature of its own, 'sw-shutin': root (on the floor, never moves), hips (carries the case), case, doorL, doorR (child of case, hinges exactly at the outer front edges, open to 130 degrees), spine, chest, neck, head (the person inside, child of case), per side arm, fore, hand (child of chest), leg, shin, foot (child of hips), 'clothes' (child of case).
  Rest pose: standing up on its legs, doors closed, arms folded inside.
- In 'wait' the legs are drawn up into the case and the plinth stands on the floor (origin in the middle under it); no foot, no arm shows. The case is a real hollow box with thickness; person and arms fit into it with closed doors.
- MESHES: 'body' (person, arms, legs) and 'case' (box and doors), one texture 1024 x 1024.
- """ + RIG + """
  'wait' 5.0 s loop: furniture. Only once in it the gap closes by one finger's breadth and opens again, slowly, as with a breath.
  'idle' 3.0 s loop: stands on its legs, a little bent under the case, doors closed to the gap, one hand holds the door from inside.
  'walk' 1.3 s loop, two steps at 1.2 m/s: waddles, the case rocks from side to side; planted feet travel backwards at exactly 1.2 m/s, slip under 15 mm.
- The skin must survive this: doors wide open and the person leaning out to the hips, both arms stretched 1.2 m ahead; the case lying flat on its front, doors under it, legs and arms searching for hold; the case lying on its back; one knee on the floor.""",
  SHEET + '; closed between two plain wardrobes of the same size, at 8 metres', BODY)

brief('sw-catcher', """The catcher: one of those who stood below and waited to catch someone of their own. For centuries they looked up. 1.95 m to the highest point, which is the CHIN: the neck is bent right back, the face lies level under the sky, eyes wide, pale, blind from the light, mouth a little open, long hair hanging straight down behind.
It cannot see what is in front of it. The arms are so long that the backs of the hands trail on the ground; hands like shallow baskets, 0.45 m, palms always open and forward, their inner sides worn smooth and almost WHITE, the forearms bandaged with strips of sheet. Broad patient back, thin strong legs set wide apart, knees a little bent, ready to spring.
A dark work smock down to the calf, sleeves torn off, a wide middle grey apron tied up like a cloth to catch something in, empty. From the front one sees: a throat, a chin, two big pale palms.""",
  'One alone, later three round a pile of mattresses, 1.5 to 14 metres away, also seen from 6 metres ABOVE from the top of a heap: from there face and palms look straight at the player.' + PLACE, 3000,
  """- SKELETON: an armature of its own, 'sw-catcher', with the bone names of refs/sw-body.glb where they fit: root, hips, spine, chest, neck1, neck2, head, jaw; per side shoulder, arm, fore, hand, thumb, fingers, leg, shin, foot, toe; 'hair1', 'hair2' (child of head), 'apron', 'skirtB' (child of hips). Rest pose standing as described, arms hanging clear of the body. The neck must be able to come forward by 100 degrees until it looks at its own hands.
- MESH: 'body', one texture 1024 x 1024; the face and the palms get a generous share.
- """ + RIG + """
  'idle' 4.0 s loop: looks up; the weight goes from one foot to the other as if something up there were moving; the palms correct their place under it by a hand's breadth.
  'walk' 1.0 s loop, two steps at 2.0 m/s: quick steps of someone who runs under a falling thing, face to the sky, arms half raised ahead; planted feet travel backwards at exactly 2.0 m/s, slip under 15 mm.
- The skin must survive this: both arms straight up; both arms closed in a hug before the breast until each hand lies on the other shoulder; the trunk level in a leap with arms ahead; the head bent forward to look into the hands; lying on the belly.""",
  SHEET + '; the same from 6 metres above', BODY)

brief('sw-rummager', """The rummager: someone who looks for the one thing of theirs and has forgotten what it was. Small and bent, 1.15 m high, quick; comes in packs of three to five. Bony, long fingered, barefoot, an old grown face with a sharp nose and two pale short sighted eyes close to the ground, a cloth tied over the hair. A dark shapeless coat with many pockets, all turned inside out (small pale flaps: the sign of its front).
On the back, nearly as big as itself, a BUNDLE: a pale bedsheet tied over the chest, bulging with the things it has gathered, 0.85 m across; corners, a chair leg, a handle, a ladle stand out under the cloth. The bundle is the largest and lightest patch of it: pale ball, small dark person below.""",
  'Three to five of them at once in half darkness under a heap of furniture, 2 to 10 metres away, mostly from behind, since they do not look at anybody.' + PLACE, 1500,
  """- SKELETON: an armature of its own, 'sw-rummager', with the bone names of refs/sw-body.glb where they fit: root, hips, spine, chest, neck, head; per side arm, fore, hand, leg, shin, foot; 'bundle1' (child of chest), 'bundle2' (child of bundle1, the ball itself, may be scaled between 0.6 and 1.3). As few bones as possible: five of them move at the same time.
""" + PARTS + """- MESHES: 'body', 'bundle' (hidden when it has burst; the coat under it must be complete), 'rags' (the empty torn sheet, shown only then, over the shoulders), 'lead' (a rough black lump of lead with a white broken edge, 0.35 m, tied on top of the bundle; shown only when it has carried off the player's weight). One texture 512 x 512.
- """ + RIG + """
  'idle' 2.4 s loop: squats, turns the head in jerks, sniffs, scratches one foot with the other.
  'rummage' 2.0 s loop: digs with both hands in something in front of it, like a dog, lifts something to its eyes, no, throws it over the shoulder without looking (hand empty; the game makes the thing; the moment of release is 1.30 s).
  'walk' 0.62 s loop, two steps at 3.5 m/s: scurries, bent deep, the bundle sways and nearly topples it; planted feet travel backwards at exactly 3.5 m/s, slip under 15 mm.
- The skin must survive this: the bundle swung over the head with both hands down to the floor in front; sitting on the floor with legs apart; lying on the back on the bundle.""",
  SHEET, BODY)

brief('sw-household', """The Household: many who fell, and none of them ever met anyone of their own here. So they put a home together and became one family. In its first shape it is A HOUSE THAT WALKS. 6.0 m wide, 5.0 m deep, 5.2 m to the ridge, the door sill 1.30 m above the floor. Everything in it is furniture: walls of wardrobe doors, room doors, table tops and headboards,
set side by side as carefully as a quilt, each of another wood (dark, middle, light: the only pattern it has, large calm fields), a steep roof of shutters and cupboard backs like shingles, a crooked stove pipe, one skylight as big as a person open in the front slope of the roof. In the middle of the front a real house door, wide enough for two (1.4 x 2.1 m), pale, the only truly light field,
with a row of names on it (strokes, not readable) and a door mat nailed below. Left and right one window with a lamp behind drawn curtains: a very faint warm amber glow, THE ONLY COLOUR.
Under it dozens of bed legs, table legs, chair legs, bundled into SIX strong legs, three on each side, each a sheaf of turned wood tied with sheets, ending in many small feet with castors and claws. It sits crooked like a hen on a nest, and is at home: friendly from afar, and only near does one see that it breathes, and that behind the windows somebody passes from left to right again and again.""",
  'One of it, seen by a hero of 1.8 m from 2 to 20 metres, from the front and a little from below; from 60 metres it is a landmark. He can jump onto its roof and break in through the sill.' + PLACE, 7000,
  """- SKELETON: an armature of its own, 'sw-household': root (on the floor, never moves), house (carries everything), wallF, wallB, wallL, wallR (hinged at their lower edges), roofL, roofR (hinged at the ridge), door (hinged on its left), pipe, curtainL, curtainR; six legs legF1 legF2 legM1 legM2 legB1 legB2 (F front, M middle, B back; 1 on its right, 2 on its left), each of three bones, legF1a, legF1b, legF1c and so on;
  'hands' with 'hand1' to 'hand4' (inside the door: four pale long arms that reach out). Rest pose standing level, legs bent, front to -Y in Blender like every figure.
""" + PARTS + """- MESHES: 'house', 'sill' (the sill and the first two floor boards behind it), 'door', 'roof', 'hands', the hind legs 'legsB' (they stay), and each of the four legs that can be cut: 'legF1', 'legF2', 'legM1', 'legM2'; for each of these also its splintered stump, shown after the cut: 'stubF1', 'stubF2', 'stubM1', 'stubM2'. At most three are cut before the house comes down. One texture 1024 x 1024.
- INSIDE there is a room of 4.6 x 3.8 m, 2.4 m high, seen through door, windows and skylight: floor boards, dark walls, the edge of a round laid table. Few triangles, nearly black, so that arms and curtains stand out.
- """ + RIG + """
  'count' 6.0 s loop, before the fight: sits on the floor, legs folded under it, door closed; six knocks on a table inside, 0.6 s apart, the first at 0.5 s; with each the house gives a finger's breadth; then it stops, waits for a seventh that does not come, sinks a little.
  'idle' 4.0 s loop: stands, breathes, shingles settle after it, one foot shifts.
  'walk' 1.6 s loop at 1.9 m/s: at least three legs on the floor at any time, the house stays level like a tray that is carried carefully; planted feet travel backwards at exactly 1.9 m/s, slip under 25 mm.
- The rig must survive this: tilted 20 degrees to the front, left and right with the legs of that side given way; front legs folded and the sill down ON THE FLOOR, the door towards the player (this is its helpless pose); one leg lifted high to stamp; the whole house reared up on the hind legs; sitting on the floor; walls folded outwards flat on the floor and the roof slid off behind (this is how it ends).""",
  ', and below it: the house from the front on a black, a middle grey and a pale ground with a man of 1.8 m as a grey outline beside it; from behind; the house without legF1, then without legF1, legF2 and legM1; the hard poses; the walls folded down; 10 moments of the walk', BODY)

brief('sw-kin', """The Household in its second shape, when the roof is gone and the walls have fallen outwards: the family itself, a RING of grown people round a laid table, hand in hand, for so long that the hands have grown together. They stand with their backs to the table and their faces outwards, step sideways round it, and swing the whole ring at whoever comes near. When a hand is broken off, they at once
take the hand of the next one, and the ring gets smaller and faster.
THIS FILE HOLDS ONE PERSON; the game sets six of them (at the end three) on a circle, 1.5 m from one to the next. So all of them share body, clothes and motions, and what makes them different is put on in parts: see MESHES. One person: 1.75 m, thin, long in the arms, in their Sunday best that has been mended for a hundred years: dark jacket, pale collar, wide trousers to the shin, house shoes. Skin like paper,
faces gentle, tired, eager, alike as if by long living together. The hands are the sign: from the wrist on, both arms run into a pale smooth KNOT as big as a head, half of it each neighbour's, like roots that have joined.""",
  'Six at a time, close together, 1.5 to 8 metres away, mostly from the front; the player is always outside the ring. From afar: a dark ring with white knots.' + PLACE, 900,
  """- THE RING IN NUMBERS: n people stand on a circle of radius 0.75 / sin(180/n degrees): 1.50 m for six, 1.28 m for five, 1.06 m for four, 0.87 m for three. Everyone's origin is on that circle, facing straight outwards. The middle of a knot lies halfway to the neighbour: 0.75 m from the person, turned back by 180/n degrees from straight sideways, 1.00 m above the floor at rest.
  Every motion of the ring exists once for each n, with the number in front of its name: '6-', '5-', '4-', '3-'. Write the script so that n is a parameter; in every frame the right knot of one person and the left knot of the next, set up as described, meet within 10 mm. Prove it with n copies.
- SKELETON: an armature of its own, 'sw-kin', with the bone names of refs/sw-body.glb where they fit: root, hips, spine, chest, neck, head; per side arm, fore, knot (child of fore), leg, shin, foot; 'skirt'. As few bones as possible.
""" + PARTS + """- MESHES: 'body' (all but the head, at most 550 triangles), 'headA', 'headB', 'headC' (an old man with side whiskers, a woman with a tight bun, a round faced man with a cap; at most 170 each, one shown), 'skirt' (worn over the trousers, shown on some), 'knotR', 'knotL', and 'stumpR', 'stumpL': the closed ends that are shown instead of a knot. One texture 512 x 512, also for the table.
- """ + RIG + """
  'n-idle' 2.4 s loop for each n: swaying together, a wave runs once round the ring (person k plays the same clip k/n of its length later, and the knots still meet), heads turn outwards to the enemy.
  'n-walk' 0.8 s loop for each n: steps sideways to their own left round the circle at 2.7 m/s, feet follow the arc, slip under 20 mm.
- The skin must survive this: both arms stretched level sideways; both knots high above the head; one arm torn far ahead while the other stays; hanging outwards by the hands, leaning back 40 degrees; fallen on the knees.""",
  ', and below it: rings of 6, 5, 4 and 3 people set together with changing heads round the table, from the front, from above and from behind the hero, on a black, a middle grey and a pale ground; the knots large; the hard poses', BODY)
p = os.path.join(here, 'sw-kin.json'); d = json.load(open(p)); d['models'] = [
  {'name': 'sw-kin', 'triangles': 1450, 'what': 'One person of the ring with all the parts that can be exchanged; what is shown at one time stays under 900 triangles.'},
  {'name': 'sw-table', 'triangles': 700, 'what': "No skeleton. Mesh 'table': the round laid table in the middle, 1.0 m across, 0.74 m high, white cloth almost to the floor, plates, cups, no bowls. Mesh 'chair': one plain chair, drawn out a little from the table: the empty place."}]
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

base('sw-field-arms', """Four things to hold in a slow, melancholy sword game, and one to throw, for a hero of 1.80 m. None was made as a weapon: each was somebody's favourite thing at home.""" + '\n' + FAMILY.replace('The new one', 'The new ones').replace('head, shoulders, arms, hips and shins', 'every long edge').replace('the whole figure', 'the whole thing'),
  'Seen in the hands of the hero from 4 to 6 metres, and alone and large in the menu.', 700,
  """- Each is a file of its own, no skeleton, meshes named as written, a texture of its own of 512 x 512. The sentences above about the origin on the floor, one common texture and the outer size of an old file do not count here.
- FOR THE RIGHT HAND (pendulum, coat stand): ORIGIN IN THE MIDDLE OF THE FIST'S GRIP, the thing points up along +Y of the glb (Blender's +Z), its broad side to +Z of the glb (Blender's -Y), exactly like refs/sw-maul.glb and refs/sw-pole.glb: the hero carries them, walks and runs in the motions made for those two, so the lengths above and below the fist count. Round and 3.4 to 4.2 cm thick where the hand is.
- FOR THE LEFT HAND (umbrella, casement): origin and directions exactly like refs/sw-lid.glb, the hero's shield.
- Dark handle, light end: what strikes or stops must be seen at any distance on black and on pale ground.""",
  ', each beside the sword of refs/sw-sword.glb in the same scale and in the fist of refs/sw-hero.glb (pendulum in the first pose of maul-ready, coat stand of pole-ready, umbrella and casement of maul-guard), on a black, a middle grey and a pale ground',
  STYLE + ['art-tool/build/sw-third/sw-hero.glb', 'art-tool/models/sw-hero/out/sw-sword.glb', 'art-tool/models/sw-hero/out/sw-lid.glb', 'art-tool/models/sw-arms/out/sw-maul.glb', 'art-tool/models/sw-arms/out/sw-pole.glb'])
p = os.path.join(here, 'sw-field-arms.json'); d = json.load(open(p)); d['models'] = [
  {'name': 'sw-pendulum', 'triangles': 600, 'what': """The pendulum of a tall clock that ran slow. From 0.25 m below the origin to 1.45 m above it: a flat dark wooden rod with a thin pale metal strip down its middle, wrapped with cloth where the hand is, a small bent hook at the lower end by which it once hung (it is held upside down, so the disc is on top), and at the upper end the DISC: a heavy lens of polished metal, 0.40 m across, 0.09 m thick in the middle,
sharp at the edge, paper white with one curved dark reflection and a ring of fine scratches; below it the small nut with which one set the time. The EDGE of the disc looks forward and strikes."""},
  {'name': 'sw-coatstand', 'triangles': 700, 'what': """A coat stand used as a long weapon. From 0.60 m below the origin to 1.70 m above it: a turned pole of dark wood, 4 cm, with two rounder rings; at the lower end the broken stumps of three feet; at the top FIVE bent wooden hooks in a crown, 0.42 m across, curved outwards and up like a flower, and one short iron knob in the middle. On four of the hooks the varnish is worn off and the wood almost white, the fifth is
dark like new, above it a small pale painted name (strokes, not readable). It must look as if it could catch a blade between the hooks and turn it."""},
  {'name': 'sw-umbrella', 'triangles': 650, 'what': """An old black umbrella with a bent wooden handle, never once wet. TWO MESHES in the same place, only one of them shown: 'closed', rolled up, 0.92 m long, tied with its strap, carried along the forearm, tip forward and down; 'open', the canopy as a shallow eight sided dome 1.05 m across, held before the forearm like a shield, top forwards, ribs and stick seen from behind. Cloth ink black with pale worn folds
along the eight ribs and two neat darns, the tip pale metal, worn short from walks."""},
  {'name': 'sw-casement', 'triangles': 450, 'what': """One wing of a window, held like a shield by the bar across its middle. 0.62 m wide, 0.90 m high, 5 cm thick: a frame of pale painted wood with a cross bar, hinges on one side, a small latch on the other. THREE MESHES: 'frame'; 'glass': the panes as one thin piece, a mist of pale dry strokes on EMPTY ground (alpha that is either there or not, no half values), so that one looks through it, with one clear round spot at the height of a forehead;
'shards': the few pointed remains in the frame, shown instead of 'glass' once it has broken."""},
  {'name': 'sw-pillow', 'triangles': 160, 'what': """A feather pillow, to be thrown. 0.55 x 0.38 x 0.16 m, ORIGIN IN ITS MIDDLE, lying flat. Soft, pressed in the middle by a head, pale, washed thin, the embroidered flowers only to be guessed as raised strokes in one corner, one little feather coming out of a seam."""}]
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

# A wardrobe that is nothing but a wardrobe, for the crowd in which the shut-in hides. It shares the texture of sw-shutin.glb.
shut = 'art-tool/models/sw-shutin/'
json.dump({**json.load(open(os.path.join(here, 'sw-shutin.json'))), 'triangles': 300, 'what': """A WARDROBE, A STILL THING, made from the case of refs/sw-shutin.glb: the same box, moulding, plinth and doors, standing on the floor as in the first frame of its motion 'wait', but BOTH DOORS TIGHTLY SHUT, no gap, nobody in it. It stands in a crowd round the shut-in; the player may find the living one only by its open gap, so everything else must be the same.
No concept picture, no new painting, no new modelling: take the mesh 'case' apart, close the doors, throw away the inside, the inner handles and the backs of the doors, keep the four holes and the flowers. The back stays closed.""",
  'keep': """- One mesh 'wardrobe', NO skeleton, no motions, origin in the middle under it, floor at y = 0, front to the same side as sw-shutin.glb, transforms applied, at most 300 triangles.
- THE TEXTURE IS THE SAME IMAGE as in refs/sw-shutin.glb, byte for byte, with the same image and material name, so that the game needs it only once.
- Outer size equal to the case in 'wait' within 3 mm; prove it by laying both over each other.""",
  'sheet': ', and below it: five of them in a row with the shut-in in the first frame of wait as the third, from the front at 8 metres', 'refs': [shut + 'out/sw-shutin.glb'] + (sorted(shut + f for f in os.listdir(os.path.join(here, 'sw-shutin')) if f.endswith('.py')) if os.path.isdir(os.path.join(here, 'sw-shutin')) else [])},
  open(os.path.join(here, 'sw-wardrobe.json'), 'w'), ensure_ascii=False, indent=2)

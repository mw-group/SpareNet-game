# Writes the briefs of the third area of soulwork, the middle of the pillar: three foes and the Straightener.
# What they are follows soulwork/docs/PILLAR.md, sizes and moves soulwork/foes/boxes.ts and content/foes.ts. The blows come later, on the accepted rigs:
#   leaner        lean press turn slump
#   recarver      chisel cross drop peck
#   caller        call
#   straightener  rule rule2 rule3 level level2 plumb brace brace2 stand look1 look2 look3 (after 'stand' everything upright instead of slanting)
#   all           notice hurt open killed rise die
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
second = runpy.run_path(os.path.join(here, 'soulwork-second.py'))
brief, BODY, RIG = (second[k] for k in ('brief', 'BODY', 'RIG'))

PLACE = """
WHERE IT STANDS. Inside a hollow stone pillar, high as a tower: tall narrow pictures, bright mist from above, black below. Down its middle hangs the huge needle of a scale. One day the needle was a hair's breadth off, and nobody was allowed to say so; so they pushed it, moved the nought, and in the end built the whole house aslant, until the needle looked right again. Everyone in here did their duty until they grew
crooked by it. They were careful, clean, silent people of an office, not savages: work clothes with a small round badge, a dial without a hand. All are grown-ups. Sad and strange, never disgusting; where a body has changed it is dry and worn like an old tool, no wound. Behind the figure is either pale mist or black depth: the dark patches carry it on the one, the pale rim on the other."""
SHEET = ', and below it: the figure from the front on a black, a middle grey and a pale ground at 3 and at 10 metres; the hard poses; 10 moments of every motion'
HUMAN = "with the bone names of refs/sw-body.glb where they fit"

brief('sw-leaner', """The leaner: one of the many who set their shoulder against the needle, for years, and then for longer. It cannot stop pushing. 1.80 m, broad, heavy, thick neck, strong legs with calves like rope, bare feet with wide spread toes. The whole body stands ASLANT, 12 degrees over to its left and as much forward, as if there were a wall in front of it, and yet does not fall. That slant is the sign of it.
The RIGHT shoulder and upper arm have been worn FLAT by pushing, smooth like a doorstep, almost WHITE, polished; the left shoulder has grown into a dark hump. The head sits askew between them, pressed to the left, forehead ahead, eyes shut with effort, jaw set. A dark leather yoke on the flat side, worn through in the middle, a sleeveless work shirt, trousers tied below the knee.""",
  'One or two of them on stairs and galleries, 1.5 to 10 metres away, mostly from the front, once it has run past, from behind.' + PLACE, 3000,
  f"""- SKELETON: an armature of its own, 'sw-leaner', {HUMAN}: root (on the floor, never moves), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, fingers, leg, shin, foot, toe; 'shirt' (child of hips). REST POSE STANDING UPRIGHT, arms free of the body; the slant belongs to the motions.
- MESH: 'body', one texture 1024 x 1024.
- """ + RIG + """
  'idle' 3.0 s loop: stands aslant, forehead ahead, toes claw the floor; now and then the shoulder presses forward by a hand's breadth against nothing and gives again.
  'walk' 1.2 s loop, two steps at 1.3 m/s: trudges as if it were pushing a cart, every step begins from the back foot; planted feet travel backwards at exactly 1.3 m/s, slip under 15 mm.
- The skin must survive this: running bent forward 45 degrees with the flat shoulder ahead and one leg far back; sitting on the floor, back against a wall, legs straight; both arms flung wide; lying on the belly.""", SHEET, BODY)

brief('sw-recarver', """The recarver: a stonemason who chisels out the old nought and cuts a new one a little further on, again and again. It hangs on a rope before the wall. Small and dry, 1.70 m, long sinewy arms, knees drawn up, bent back; a bald head bound with a cloth, over the eyes round goggles white with dust, mouth and nose behind a dust cloth.
Everything on it is covered with STONE DUST from the hands upwards: hands and forearms almost WHITE, body dark: that is the sign of it. A dark apron with a row of pegs, straps of the hanging seat round hips and thighs. In the RIGHT hand a chisel as long as a spear: 1.5 m, dark iron, its edge bright; in the LEFT a short heavy mallet with a pale head. From the back of the belt the rope goes up.""",
  'One, later two, hanging 1.5 m above the floor before a stone wall, 2 to 8 metres away; after it has fallen, on the floor.' + PLACE, 2800,
  f"""- SKELETON: an armature of its own, 'sw-recarver', {HUMAN}: root, hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, leg, shin, foot; gripR, gripL (as in refs/sw-body.glb); 'apron' (child of hips); 'rope1' (child of hips, always turned so that the rope goes straight up), 'rope2'.
- MESHES: 'body', 'chisel' (skinned to gripR, 1.5 m: 0.25 m behind the fist, 1.25 m before it), 'mallet' (skinned to gripL), 'rope' (from the belt 6 m straight up, 4 cm thick, two or three twists painted, few triangles; the game hides it once it is cut) and 'end' (the torn 0.4 m that hang from the belt, shown then). One texture 1024 x 1024.
- THE HEIGHT: when it hangs, the file holds it as if the floor were just under its feet (lowest toe at y = 0.02); the game lifts it by 1.5 m.
- """ + RIG + """
  'idle' 3.4 s loop, HANGING: swings very slowly like a plumb line, toes feel for the wall, chisel point down, the mallet turns in the hand; once it blows dust from its fingers.
  'idle2' 2.4 s loop, ON THE FLOOR, rope torn: stands bent, chisel held low before it with the point near the floor, breathes hard, does not trust the ground.
  'walk2' 1.1 s loop on the floor, two steps at 2.0 m/s: limps, the right leg short, chisel as a stick; planted feet travel backwards at exactly 2.0 m/s, slip under 15 mm.
- The skin must survive this: mallet lifted as high as it goes behind the head while the chisel points down ahead; bent forward until the chisel's point is on the floor 1.5 m before and BELOW the feet by 1.4 m; lying on the belly with arms ahead; one knee on the floor.""", SHEET, BODY)

brief('sw-caller', """The caller: one of those who passed the word on from floor to floor, always the same two words. It SITS and never gets up. Very thin, narrow, upright, in a long buttoned clerk's coat, dark, too wide by now, knees together, pale hands on them. The neck has grown long and thin from calling upwards, 0.5 m, and the MOUTH HAS GROWN INTO A HORN: from the lower half of the face, smooth like a shell or a brass horn,
0.40 m long, opening to a bell 0.34 m across, dark outside, inside nearly WHITE. That is the sign of it: a pale round mouth on a thin stalk. Above it two mild, wide open, tired eyes and thin combed hair. Sitting it is 1.5 m high to the crown. It sits on a low stool that has grown short on one side and is made level with a wedge.""",
  'One on every floor beside the stairs, sitting, 1.5 to 14 metres away, seen from in front, from the side and, when one creeps up on it, from behind.' + PLACE, 2200,
  f"""- SKELETON: an armature of its own, 'sw-caller', {HUMAN}: root, hips, spine, chest (scaled up to 1.5 when it draws breath), neck1, neck2, neck3, head, horn, bell (child of horn, scaled up to 1.6); per side arm, fore, hand, leg, shin, foot; 'coat' (child of hips). Origin on the floor under the middle of the stool.
- MESHES: 'body' and 'stool' (skinned to root only), one texture 512 x 512.
- """ + RIG + """
  'idle' 4.0 s loop: sits, the horn hangs a little down; lifts it slightly, listens upwards, turns it by 15 degrees, lets it sink; a finger taps the time on the knee.
- The skin must survive this: horn straight up to the sky, neck stretched, bell and chest at their largest; bent over forwards until the bell lies on the knees; fallen sideways off the stool, lying.""", SHEET, BODY)

brief('sw-straightener', """THE STRAIGHTENER, the boss of the pillar: the one who first saw that the needle was off by a hair. He reported it, was told to look again, and in the end wrote: "Exactly in the middle." To make that sentence true he has spent centuries bending everything until it was like himself. A creature 4.4 m tall, extremely slender, with NOT ONE CURVE in him: limbs like rulers, long flat planes, square shoulders,
straight folds, elbows and knees like the joints of a folding rule. His backbone has come out of the back as a measuring staff of pale stone with notches, from the hips to above the crown, 2.9 m long, 0.24 m wide. A long severe coat of an overseer, ink black, closed to the chin, with a row of small pale buttons that runs exactly straight; from the waist down it falls in flat panels. The face is long, narrow, calm, pale as paper, one half
lit, a thin mouth, one eye closed as if taking aim: he always looks along something. Very long white hands. Round the neck on a string a small PLUMB BOB, which hangs truly straight, always, whatever he does.
HE BELIEVES THAT HE STANDS UPRIGHT, BUT HE STANDS ASLANT, 9 degrees to his left, like the whole house. The plumb bob before his breast shows it. That is the picture of him: a black slanting stroke, and beside it a thin white one that hangs straight.
In the right hand THE LONG RULE: 6.4 m long, 0.24 m wide, 6 cm thick, lead grey, one edge almost white, with notches along BOTH edges that do not agree with each other. He holds it like a staff, upright, its end on the floor.""",
  'One of him, seen by a hero of 1.8 m from 2 to 14 metres, mostly from the front and from below, on a round floor in the bright mist at the top of the pillar.' + PLACE, 6500,
  f"""- SKELETON: an armature of its own, 'sw-straightener', {HUMAN}: root (on the floor, never moves), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, thumb, fingers, leg, shin, foot; coatF, coatB, coatL, coatR, each with a second bone below it (child of hips); 'staff' (the backbone, child of chest); 'bob1', 'bob2' (the string and the plumb bob, child of chest, in every motion turned so that it hangs straight down, with a little swing);
  'ruler': CHILD OF ROOT, not of the hand; in every motion it is carried by the right hand (constraint to a grip in the hand, then baked), its rest place is upright before his right foot. So it can stay where it stands when he falls.
  REST POSE STANDING UPRIGHT, arms 20 degrees off the body; the slant belongs to the motions.
- MESHES: 'body' (at most 5600 triangles) and 'ruler' (at most 500), one texture 1024 x 1024; the face gets a generous share.
- """ + RIG + """
  'idle' 4.0 s loop, slanting 9 degrees to his left, ruler as a staff: stands motionless as only something very old does; the head turns by a few degrees and compares the needle with himself; the bob comes to rest.
  'idle2' 4.0 s loop: the same standing TRULY UPRIGHT, a little taller, less certain; the hand opens and closes on the ruler.
  'walk' 1.8 s loop, two steps at 1.7 m/s, slanting: long, stiff, exact steps, compasses walking over a map; the ruler is set down with every second step; planted feet and the ruler's end travel backwards at exactly 1.7 m/s, slip under 20 mm.
  'walk2' the same upright at 2.0 m/s in 1.7 s.
- The skin must survive this: the ruler lifted straight up over the head with both arms and brought down level before him; the trunk turned 100 degrees to each side with the ruler level at the height of a man's breast; the whole body bent over to its left side by 30 degrees; one knee on the floor, trunk forward 45 degrees; lying on the belly.""",
  ', and below it: from the front on a black, a middle grey and a pale ground with a man of 1.8 m as a grey outline beside him, slanting and upright; the face large; the hard poses; 10 moments of the walk', BODY)

# The machine: every start of Blender uses up something of the graphics system that only a restart gives back.
ONCE = """
BLENDER IS SCARCE HERE: start it as seldom as you can, at most about ten times in the whole run. Put the building, all checks, all film strips, all angles and the export of one round into ONE start; look at many poses joined in one picture; never start it for a single view or a single number. Read finished .glb files with plain python or node instead. If Blender crashes at its start, try once more after a minute, then stop and say so."""
DULL = """
CLOTH IS DULL. The last figures came out with long, hard, white, speckled streaks down backs, sleeves, trousers and boots, as if they were wet leather or metal. Not so: old, dry, matt cloth in broad calm strokes, big quiet dark and middle patches; the pale rim is thin (1.5 to 3 cm), broken, and lies ONLY along the outer upper edges, never down the middle of a surface, never on both sides of a seam. Look at it from 45, 90, 135 and 180 degrees as well: the sides and the back get the same care as the front."""
def _note(name, *texts):
  p = os.path.join(here, name + '.json')
  if not os.path.exists(p): return
  d = json.load(open(p))
  for t in texts:
    if t not in d['keep']: d['keep'] += t
  json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)
for n in ('sw-leaner', 'sw-recarver', 'sw-caller', 'sw-straightener'): _note(n, ONCE, DULL)

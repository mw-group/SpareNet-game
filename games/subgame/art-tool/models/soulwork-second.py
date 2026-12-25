# Writes the briefs of the second set of soulwork: two more foes of the first area, its four people, two weapons. Same look as the first three
# (soulwork-figures.py, whose accepted sheets are style-sw-*.jpg). Order by P02-Game-00, 12-26 07:54.
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
first = runpy.run_path(os.path.join(here, 'soulwork-figures.py'))
base, BODY = first['brief'], first['BODY']

FAMILY = """
ONE FAMILY. refs/style-sw-hero.jpg, style-sw-leadback.jpg and style-sw-swallower.jpg show the three figures of this game that are finished and loved: same brush, same values, same amount of detail,
same kind of faces. The new one must stand beside them as if the same hand had made it in the same week.
IT ALSO STANDS IN FRONT OF BLACK. The world has large patches of deep wet ink close by. So the broken paper white rim along head, shoulders, arms, hips and shins is not decoration: on a black ground
the whole figure must be recognised by it alone, on a pale ground by its dark patches. Prove both in the sheet."""
STYLE = ['art-tool/models/style-sw-%s.jpg' % n for n in ('hero', 'leadback', 'swallower')]
def brief(name, what, size, triangles, keep, sheet, refs): base(name, what + '\n' + FAMILY, size, triangles, keep, sheet, STYLE + refs)

RIG = """At most 4 weights per corner. MOTIONS: 30 frames per second, linear keys, separate actions with exactly these names, keys for every bone, the bone root never moves. Use a control rig
  with inverse kinematics; refs/rig.py and moves.py show how this was done for the hero. Uneven key times, every part of a chain begins 1 to 4 frames after the one before it, overshoot, settle, then bake. Loops close in place and speed."""

brief('sw-tethered', """The tethered one, the first and smallest foe. A grown person who has sold all of their weight, bit by bit, until the needle did not move any more. Then the office gave them a stone and a cord, so that they do not float away.
Now they hang in the air above the stone like a kite in a weak wind. Sad and eerie, not cruel: they reach for anyone who comes, because once a hand let go of them.
Long and thin as a drawn out brush stroke: 2.0 m from crown to toe, narrow shoulders, thin long arms and large open hands with spread fingers, both stretched a little forward as if somebody were still holding them. The skin and the thin
torn shift are nearly paper white, light grey in the folds; the shift has long ragged tails that float upwards and back. Hair pale and long, drifting upwards like in water. A quiet, almost empty adult face: closed eyes, mouth a little open.
Round both ankles the cord is tied with a careful knot; the cord is thick (4 cm), middle grey with pale twists, 1.1 m long, and runs down to the STONE: a rough round boulder 0.50 m across, ink black, by far the darkest and heaviest thing, with a groove
in which the cord lies, a few white scratches like a worn number, and a broken white edge. White thread above, black weight below: that is the sign by which one knows it across the whole yard.""",
  'One or two of them, 1.5 to 14 metres away. One must see at once: a pale thing that floats, a black thing that holds it.', 3200,
  """- SKELETON: an armature of its own, 'sw-kite', with the bone names of refs/sw-body.glb where they fit: root (on the floor, never moves), hips, spine, chest, neck, head; per side shoulder, arm, fore, hand, fingers, leg, shin, foot; 'hair1', 'hair2' (child of head),
  'shift1', 'shift2' (tails of the shift, child of hips), 'cord1' to 'cord5' (one after the other, from the ankles to the stone, first a child of hips) and 'stone' (child of root). The cord must reach from the ankles to the stone in every frame, never longer than 1.25 m, never torn off, never through the body.
- The floor is y = 0. THE FILE HOLDS THE REAL HEIGHTS: at rest the stone lies on the floor under the figure, the feet hang 0.75 m above the floor, the body leans forward about 25 degrees, the crown is at about 2.4 m, the breast at about 1.7 m.
- MESHES: 'body' (person, shift, hair) and 'stone' (stone and cord), one texture 1024 x 1024.
- """ + RIG + """
  'idle' 3.2 s loop: hangs and sways like a kite on a short string, hands open and close slowly; the cord tightens and slackens, the stone rocks a finger's breadth.
  'walk' 1.6 s loop at 2.4 m/s forward: the body drifts ahead, stretched and leaning, arms towards the one it wants to reach; the stone is towed 0.6 m behind, scrapes, hops 10 cm high once, comes down.
- The skin must survive this: arms straight over the head; body bent back like a bow; stretched out level face down; legs pulled straight by the stone; rolled up. The rig script stays clean: the blows are made with it in the next step.""",
  ', and below it: the figure from the front on a black, a middle grey and a pale ground at 3 and at 10 metres; the five hard poses; 10 moments of each motion', BODY)

brief('sw-hookarm', """The hook arm, a foe who stands behind the others and fetches one of us to them. Once an inspector of the weighing gate. Rule four of the office: "Those you cannot reach must be weighed too." So the right arm was drawn out longer and longer.
2.0 m tall, thin, stiffly upright like an official behind his desk, small steps, chin up. A long heavy leather apron from the breast to the shins, ink black, with a row of loops across the chest in which weights from large to small hang; the smallest loop is empty. Under it a pale worn shirt. The head
long and narrow under a tight leather cap with a stiff eye shade that hides the eyes; below it only a long pale nose and a thin closed mouth. The LEFT arm is that of an ordinary clerk, pale hand, a pointing finger.
The RIGHT arm is the sign of him: it hangs down to the floor, upper arm 0.75 m, forearm 0.85 m, in a leather sleeve that was lengthened three times, each piece of a clearly different value (dark, pale, middle), with coarse seams. Instead of the hand a great iron
cargo hook, 0.42 m high, 5 cm thick, pointed, forged, nearly WHITE at its edge and point, dark in the inside of the curve. From the mouth of the sleeve the arm itself can shoot out, drawn into a thin cord of dark twisted leather and sinew.""",
  'One of him, 2 to 15 metres away, mostly from the front, often half behind another foe. One must know him by the one endless arm and the white hook.', 4000,
  """- SKELETON: an armature of its own, 'sw-weigher', with the bone names of refs/sw-body.glb where they fit: root (on the floor, never moves), hips, spine, chest, neck, head; per side shoulder, arm, fore, leg, shin, foot, toe; handL, fingerL (the pointing one), fingersL; at the end of foreR, both children of foreR: 'cord' and 'hook';
  'apron1', 'apron2' (child of hips), 'weights' (child of chest). Rest pose standing, both arms hanging free, the hook just above the floor.
- THE FLYING HOOK: the piece 'cord' sits hidden in the sleeve's mouth, 0.10 m long, and is only stretched along its own length by the scale of the bone cord, up to 60 times; the bone hook moves away along the same line, so that the cord always ends in the hook's eye. The cord has 8 sides and is painted so that stretching is not seen (plain dark, long strokes along it).
- MESHES: 'body', 'arm' (sleeve, cord and hook), one texture 1024 x 1024.
- """ + RIG + """
  'idle' 3.0 s loop: stands straight, the long arm bent, hook hanging before the shins and swinging slowly like a scale coming to rest; the left thumb counts along the fingers; once the head tilts.
  'walk' 1.1 s loop, two steps at 2.9 m/s: quick, short, stiff steps of somebody who is late but does not run, upper body almost still, the hook carried up before the chest; planted feet travel backwards at exactly 2.9 m/s, slip under 15 mm.
- The skin must survive this: the long arm straight up beside the head, straight out to each side, straight ahead; the trunk turned 70 degrees; one knee on the floor with the arm stretched along it. The rig script stays clean: the blows are made with it in the next step.""",
  ', and below it: the figure from the front on a black, a middle grey and a pale ground at 3 and at 10 metres; the hard poses; the hook flown out to 7 metres; 10 moments of the walk', BODY)

SKEL = """- SKELETON: exactly the armature 'sw-human' of refs/sw-hero.glb with all its bones, names, parents and rest pose, cape1, cape2, skirtF and skirtB included, so that the motions of that file also play on this figure. (The figure may be shorter or bent through its motions, not through other bones.) Loose cloth hangs on the four cloth bones.
"""
CALM = """ These are the quiet people of a sad place: small, true gestures with rests between them, nothing for show, no nodding in time. Feet and seat stand still, slip under 5 mm, hands touch what they hold and pass through nothing.
"""
MAN = ['art-tool/models/sw-hero/out/sw-hero.glb', 'art-tool/models/sw-moves/sw-moves.glb'] + ['art-tool/models/sw-body/' + r for r in ('model.py', 'rig.py', 'moves.py', 'publish.py', 'quality.py')]
SHEET = ', and below it: the figure as the player meets it (from the front, from eye height, at 2.5 m) on a black, a middle grey and a pale ground; the face large; 8 moments of every motion'

brief('sw-bowls', """The woman who sets the bowls, at the first lamp. About sixty, small and sturdy, 1.58 m. Every day she cooks and sets out seven bowls, no matter how many come. She says nothing about it; one more bowl missing says it.
Broad calm face, strong cheekbones, grey hair tied up in a cloth, looks first at one's hands, then at one's face. Sleeves always rolled up above the elbow, strong forearms, a few old burn marks on the backs of the hands (pale patches). A dark quilted jacket, a pale apron with stains, thick skirt over trousers, straw shoes.
She KNEELS behind her table, sitting on her heels. The table belongs to the figure: one thick worn plank, 1.5 m long, 0.45 m deep, 0.36 m high, on two flat stones, and on it SEVEN plain bowls, 14 cm wide, pale outside, dark inside, in a row, one of them set a little apart at the end, and a black iron pot at the other end.""",
  'The player stands 1.5 to 3 metres in front of her and talks, and sees her from afar at the lamp. Hands, face and the seven bowls must be clear.', 5000,
  SKEL + """- She sits: the origin is under her knees on the floor; the middle of the table is 0.62 m in front of it.
- MESHES: 'body' and 'table' (plank, stones, seven bowls, pot; skinned to root only), one texture 1024 x 1024.
- """ + RIG + CALM + """  'stay' 6.0 s loop: wipes the rim of one bowl with a corner of her apron, puts it back into the row, straightens it by a finger's breadth, looks along the row, rests with her hands on her thighs.
  'talk' 4.0 s loop: hands on her thighs, looks up at the one who stands there; once a hand turns palm up towards the bowls and goes back.
  'give' 2.4 s, from and to the first pose of talk: takes the bowl next to her with both hands and holds it out over the table for a moment, sets it down.
  'flinch' 1.2 s, from and to the first pose of talk: she was struck; one shoulder gives, she steadies the table with both hands and looks up, more astonished than afraid.""", SHEET, MAN)

brief('sw-keeper', """The keeper of the cupboard: an old man who minds what others have left with him; nobody ever came back for it. Seventy-five, thin, very upright, 1.72 m. Extremely neat among all the ruin: a dark buttoned coat down to the knee, brushed, a high pale collar, cuffs.
To every button a small paper slip is tied with thread, his own collar button too, on that one the writing has worn away: a row of small WHITE slips down the dark coat is the sign of him. Thin white hair combed flat, narrow clean shaven face, round small spectacles, polite closed mouth, hands in thin pale gloves. A cloth over the left forearm, a pencil behind the ear.""",
  'The player talks to him across a counter 1.1 m high that stands 2 m in front of him; one sees him from the hips upwards, at 2.5 to 5 metres. The rest of him only from afar.', 3800,
  SKEL + """- He stands. MESHES: 'body' and 'parcel' (a small tied up box with a slip, 0.22 m wide, that he holds in both hands; skinned to handL and handR so that it stays in the hands, or only to handL), one texture 1024 x 1024.
- """ + RIG + CALM + """  'stay' 6.0 s loop: holds the small parcel in the left hand and wipes the dust off it with the cloth in the right, turns it, looks at the slip, begins again.
  'talk' 4.0 s loop: holds the parcel before the belt with both hands, bows from the hips by a few degrees, upright again, the head turned politely a little aside, waits.
  'bow' 1.8 s, from and to the first pose of talk: a slow correct bow of 30 degrees.
  'flinch' 1.2 s, from and to the first pose of talk: struck; he staggers half a step, but what he protects is the parcel; then he straightens a slip on his coat.""", SHEET, MAN)

brief('sw-scribe', """The letter writer, at the end of the cliff path. A woman of about thirty-five, slender, 1.66 m. She writes down what those who can no longer speak clearly are trying to say. Three fingers of her right hand are BLACK with ink up to the second joint; that and her tilted head are the sign of her: she always listens with one
ear, the head turned a little aside, eyes lowered or closed. Fine tired face, dark hair in a loose knot with a brush stuck through it, some strands at the temple, one ear free. A long middle grey robe with wide sleeves tied back with a pale band crossed over the back, a pale scarf, bare feet in sandals.
She SITS on a low wooden box (0.34 m high) and holds a writing board with paper on her knees; a small ink stone hangs from her belt; some written slips lie round her feet and are tucked into her belt (only strokes, no readable writing).""",
  'The player stands 1.5 to 3 metres in front of her and talks. Behind her is a pale misty abyss.', 4500,
  SKEL + """- She sits: the origin is on the floor under the middle of the box. MESHES: 'body', 'desk' (box and slips on the floor, skinned to root only; the board with paper to hips) and 'brush' (skinned to handR), one texture 1024 x 1024.
- """ + RIG + CALM + """  'stay' 6.0 s loop: listens, head tilted, brush raised; writes one short line of a few strokes; stops, listens again, does not find the next word.
  'talk' 4.0 s loop: brush lowered to the edge of the board, face turned to the one who stands there, but the ear still to the abyss; once the inky hand lifts a finger: hush, listen.
  'read' 2.6 s, from and to the first pose of talk: takes a sheet that is handed to her with the left hand, brings it near to her face, follows a line with the black finger, lowers it.
  'flinch' 1.2 s, from and to the first pose of talk: struck; she bends over the board to cover the paper, then looks up.""", SHEET, MAN)

brief('sw-ahead', """The one who is always a step ahead: like the hero he wakes again after every death, only he has done so far too often. Each time he loses something and does not know it. A man of about forty-five, lean, 1.82 m, with a courteous, friendly, very tired face, stubble, grey at the temples, eyes that smile a moment too late.
He wears the SAME things as the hero in refs/sw-hero.glb and style-sw-hero.jpg (short mantle with hood, plate on the left shoulder, tunic, rope belt, bandages, wrapped boots), but decades older: mended so often that there are more patches than cloth. Patches of many values, pale, middle, dark, sewn on with coarse white stitches: from afar he is
dappled like an old quilt, where the hero is one dark shape. That is the sign of him. The plate is dented nearly flat, the mantle longer and frayed, the rope belt knotted together from many pieces. A straight sword like the hero's, notched, its grip wrapped anew many times.""",
  'He sits on the ground before the city gate; the player stands 1.5 to 3 metres in front of him and talks. Later in the game he fights at the side of the hero, so he must also look right from behind and in the motions of refs/sw-moves.glb.', 5000,
  SKEL + """- MESHES: 'body' and 'sword' (skinned to gripR exactly like the hero's), one texture 1024 x 1024. Test the skin with roll, light3, heavy, run and rest of refs/sw-moves.glb and repair what collapses; these motions do not go into the file.
- """ + RIG + CALM + """  All of these sitting on the floor (origin under the seat), one leg drawn up, the other stretched out, the sword laid flat across the thigh or upright against the right shoulder, never through the body.
  'stay' 6.0 s loop: looks at a patch on his sleeve, pulls a thread tight with two fingers, forgets what he was doing, looks at the gate, at the sleeve again.
  'talk' 4.0 s loop: looks up, friendly, a small explaining gesture of the left hand to HIS left, lets it sink on the knee.
  'stand' 2.0 s: from the first pose of talk up into the first pose of 'ready' of refs/sw-moves.glb.
  'flinch' 1.2 s, from and to the first pose of talk: struck; hardly moves, looks at the place, nods as if it were raining.""", SHEET, MAN)

base('sw-arms', """Two weapons of a slow, melancholy sword game, held by a hero of 1.80 m. Both were made from the tools of an old weighing gate.""" + '\n' + FAMILY.replace('The new one', 'The new ones').replace('head, shoulders, arms, hips and shins', 'every long edge').replace('the whole figure', 'the whole weapon'),
  'Seen in the hands of the hero from 4 to 6 metres, and alone and large in the menu.', 700,
  """- Each weapon is a file of its own, one mesh with the name of the file, no skeleton. ORIGIN IN THE MIDDLE OF THE RIGHT HAND'S GRIP, the weapon points up along +Y of the glb (Blender's +Z), its broad side or striking face to +Z of the glb (Blender's -Y); refs/sw-sword.glb is the hero's sword and shows exactly this.
  (The sentences above about the origin on the floor and the outer size of an old file do not count here.) Where a hand holds it, it is round and 3.4 to 4.2 cm thick. A texture of its own of 512 x 512 for each.
- Dark handle, light head: the part that strikes must be seen at any distance on black and on pale ground.""",
  ', each beside the sword of refs/sw-sword.glb in the same scale and in the fist of refs/sw-hero.glb in its ready pose, on a black, a middle grey and a pale ground', STYLE + ['art-tool/models/sw-hero/out/sw-hero.glb', 'art-tool/models/sw-hero/out/sw-sword.glb'])
import json
p = os.path.join(here, 'sw-arms.json'); d = json.load(open(p)); d['models'] = [
  {'name': 'sw-maul', 'triangles': 700, 'what': """The weight maul: a big scale weight lashed to a wooden handle. The bearers beat other people's lead flat with it. The handle 1.35 m long, dark, hand worn wood, from 0.25 m below the origin to 1.10 m above it; on top crosswise-heavy a cast weight like a bell with a flat worn striking face and a thick ring on top, 0.42 m high, 0.30 m thick, lead with paper white broken edges,
its underside and face polished pale by use, hammer dents; held on by many turns of thick rope that run crosswise over it. It must look as if it could hardly be lifted."""},
  {'name': 'sw-pole', 'triangles': 700, 'what': """The steelyard beam: the iron beam of a large hand scale used as a spear. 2.30 m long, from 0.60 m below the origin to 1.70 m above it, slender (4 cm in the middle, 2.5 cm near the ends), dark iron with a row of small pale notches of the scale along its whole length; the upper end was ground later to a long flat point, 0.40 m, nearly white; 0.35 m below the point a
cross pin 0.30 m wide on which the pan used to hang, with one short torn piece of chain; near the lower end the ring and a short loop of cord by which it was held, tied visibly a finger's breadth beside the old wear mark."""}]
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

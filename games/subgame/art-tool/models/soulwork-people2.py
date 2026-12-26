# Writes the briefs of the two people who are new in the second and third area of soulwork, and of the second look of the one who is always a step ahead.
# Who they are follows soulwork/docs/PEOPLE.md, sections 2, 3, 6, 8 and 11.
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
second = runpy.run_path(os.path.join(here, 'soulwork-second.py'))
brief, SKEL, RIG, CALM, MAN, SHEET = (second[k] for k in ('brief', 'SKEL', 'RIG', 'CALM', 'MAN', 'SHEET'))

brief('sw-measurer', """The measurer: a woman who draws a map of this world by laying a rope along its roads. The map never closes: it always lacks a few steps; she thinks the rope got damp. About forty-five, wiry, 1.64 m, weathered narrow face, one eye a little screwed up as if she were taking a sight, grey-dark hair cut short by herself.
A knee long work coat of oiled cloth, middle grey, sleeves rolled, many small flat pockets with folded papers sticking out, dark trousers, and round hips and shoulder A HUGE COIL OF KNOTTED ROPE, pale, as thick as her thigh, a knot at every span: that is the sign of her, a dark small person inside a pale ring. ONE SHOE SOLE IS THICKER THAN THE OTHER (3 cm, the left), so even crouching her shoulders are a little aslant.
She CROUCHES, right knee on the floor, left foot flat ahead, left hand pressed on a rope that lies on the ground, face turned up to the one who comes.""",
  'The player stands 1.5 to 3 metres in front of her and talks, and sees her from afar at a lamp. Hands, rope and face must be clear.', 3400,
  SKEL + """- She crouches: the origin is on the floor under her hips. MESHES: 'body', 'coil' (the coil at hip and shoulder, skinned to hips and chest) and 'line' (the piece of rope under her hand: it lies on the floor from her left hand 0.6 m to her front, ends exactly at (0, 0.02, 0.9) in glb space and points along +Z there, so that the game can go on with it; skinned to root only), one texture 1024 x 1024.
- A SECOND FILE 'sw-rope': one piece of the same rope, 2.0 m long, lying along Z from z = 0 to z = 2, cut clean at both ends so that pieces fit together without a seam, one knot in the middle, at most 120 triangles, same painting, no skeleton.
- """ + RIG + CALM + """  'stay' 6.0 s loop: feels along the rope to the next knot, presses it between finger and thumb, lips move as if counting, goes on to the one after it, stops, goes back by one.
  'talk' 4.0 s loop: the hand stays on the rope; she looks up at the one who stands there, one eye screwed up; once she looks along the rope as if it might have moved meanwhile.
  'pull' 2.2 s, from and to the first pose of talk: pulls the rope tight with both hands, holds it before her eyes, sights along it, lays it down in exactly the same place.
  'flinch' 1.2 s, from and to the first pose of talk: struck; the hand does not leave the rope; she looks first whether it lies as before, then up.""", SHEET, MAN)
import json
p = os.path.join(here, 'sw-measurer.json'); d = json.load(open(p)); d['models'] = [{'name': 'sw-measurer', 'triangles': 3400, 'what': 'The woman with coil and line.'}, {'name': 'sw-rope', 'triangles': 120, 'what': 'The piece of rope described below.'}]
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

brief('sw-boaster', """The one who has been everywhere: a thin man who tells of far places and always points the wrong way. He never cheats anybody and never begs; he only wants somebody to believe him once. About fifty, lanky, 1.84 m, long nose, big ears, lively eyebrows, a wide crooked smile that comes easily and tired eyes that do not smile with it, sparse curly hair.
A thin light coat too short in the sleeves, a waistcoat, trousers with bare ankles, two different shoes; and all over him, on strings, pins and buttonholes, SMALL THINGS FROM EVERYWHERE, none belonging to another: a cup without a saucer, half a key, a door knob, a chess piece, a thimble, a spoon, a little bell, a drawer label (strokes, not readable). Some paper white, some black: from afar he glitters like a magpie's nest. That is the sign of him.
He SITS on a plain wooden kitchen chair that leans BACK, its back legs sunk into the earth, 20 degrees; he lies in it more than he sits, legs stretched out and crossed, head back, looking up at the sky where he fell from.""",
  'The player stands 1.5 to 3 metres in front of him and talks, and sees him from afar among many empty chairs that lean just like his.', 3500,
  SKEL + """- He sits: the origin is on the floor under the middle of the seat. MESHES: 'body' (with all the small things; the loose ones swing with the cloth bones or a little with the chest) and 'chair' (skinned to root only, its back legs go 6 cm into the floor), one texture 1024 x 1024.
- """ + RIG + CALM + """  'stay' 6.0 s loop: looks up, one foot rocks; takes one of the small things between two fingers, looks at it as if it were new to him, lets it go.
  'talk' 4.0 s loop: lifts the head from the chair's back, eyebrows go up, the right hand draws a small thing in the air, big, no, bigger; sinks back, laughs without a sound.
  'point' 2.6 s, from and to the first pose of talk: he POINTS TO HIS LEFT WITH HIS LEFT ARM. THIS MAY NOT BE MIRRORED, the game depends on it: the arm at the bones armL, foreL, handL, stretched out to the side of these bones, level, one finger out, quite sure of himself, eyes not on it but on the player; held from 0.7 to 1.9. Write into notes.md on which side of the x axis of the glb his finger tip is.
  'flinch' 1.2 s, from and to the first pose of talk: struck; the chair creaks, both hands go over the small things on his breast, then he laughs it off.""", SHEET, MAN)

old = 'art-tool/models/sw-ahead/'
brief('sw-ahead2', """THE ACCEPTED FIGURE refs/sw-ahead.glb, THE SAME MAN SOME DEATHS LATER. Take over mesh, bones, skin, texture layout and face exactly; do not model him anew. What has changed:
(1) five or six MORE PATCHES, large ones, sewn over the old ones with coarse white stitches, one across the breast, one on the right knee, one over the hood; the old cloth between them paler and thinner. (2) His LUGGAGE lies beside him: a small worn wooden case with a rope round it, 0.50 x 0.34 x 0.18 m, and on its lid,
turned to the one who comes, TALLY MARKS cut with a knife: groups of FOUR UPRIGHT STROKES CROSSED BY A FIFTH, SLANTING FROM LOWER LEFT TO UPPER RIGHT, in three crooked rows, pale fresh cuts in dark wood. One must read them as counting at 3 metres. The player finds the same marks on a board near by and may understand that it was he who counted.""",
  'He sits on top of a great heap of furniture in the wind; the player stands 1.5 to 3 metres in front of him and talks.', 3500,
  SKEL + """- MESHES: 'body', 'sword' as before, and 'case' (skinned to root only, on the floor at his left side, 0.55 m from the origin, at most 150 triangles; spare the rest from places nobody sees). One texture 1024 x 1024.
- """ + RIG + CALM + """  Take 'stay', 'talk', 'stand' and 'flinch' of the old file over unchanged, and add
  'count' 3.0 s, from and to the first pose of talk: his hand goes over the marks on the case, one finger along two of them; he looks at them as at somebody else's writing, shrugs, friendly.""", SHEET,
  [old + 'out/sw-ahead.glb'] + sorted(old + f for f in os.listdir(os.path.join(here, 'sw-ahead')) if f.endswith('.py')))

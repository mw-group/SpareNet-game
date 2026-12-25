# Writes the briefs of the figures of soulwork in the chosen look (ink, soulwork/art/concepts/ink-a.jpg): hero, lead carrier, first boss.
import json, os
here = os.path.dirname(os.path.abspath(__file__))

LOOK = """
THE LOOK. refs/ink-a.jpg is the chosen picture of this game and binding: a dark, melancholy world painted with brush and ink on old paper, and yet a
real 3D world. (Where the general text below says bright and friendly, this picture counts instead.) Broad wet and dry brush strokes that follow the form,
deep ink black in the folds, warm greys, paper white where light falls from above left, edges that break up into dry brush. NO colour except where it is
named here. No clean gradients, no cartoon outline round everything, no plastic. The strokes must be large enough to be read at 5 metres on a phone;
fine hatching turns into noise there.
READABLE IN GREY: walls, floor and mist of the world are grey too, so the figure must stand out at one glance. (1) A clear silhouette of its own. (2) Along
the upper and outer edges (head, shoulders, back, forearms, thighs) a broken rim of paper white, 1.5 to 3 cm wide, as if light came from behind and above, painted into the texture.
(3) The hand or weapon that strikes is much darker or much lighter than the body. (4) Large calm patches of three values: dark, middle, light;
squint at your render on a middle grey ground, on a dark ground and on a pale one: it must read on all three.
Real bodies and real proportions, not chibi, no large heads or hands where it is not said. The design is original: no known creature or hero of another game or film. No blood, no gore."""

SKEL = """- SKELETON: refs/sw-body.glb holds the armature 'sw-human' with the motions ready, run, roll, light, heavy, hurt (refs/rig.py, moves.py, publish.py made it). Keep names,
  parents and rest pose of its bones EXACTLY; the same skeleton is used by other files. Add four cloth bones, no roll, places in Blender's world at rest: cape1 (child of
  chest) from (0, 0.13, 1.42) to (0, 0.16, 1.05); cape2 (child of cape1) on to (0, 0.18, 0.62); skirtF (child of hips) from (0, -0.11, 0.98) to (0, -0.13, 0.55);
  skirtB (child of hips) from (0, 0.12, 0.98) to (0, 0.15, 0.55). (The figure faces -Y; if the scripts use another front inside, turn these with it.) The mantle's back hangs on cape1 and cape2, the tunic's hem on skirtF and skirtB, blended with the thighs."""

def brief(name, what, size, triangles, keep, sheet, refs):
  json.dump({'game': 'soulwork', 'what': what + '\n' + LOOK, 'size': size, 'thin': '12 mm', 'gap': '6 mm', 'triangles': triangles, 'keep': keep, 'sheet': sheet,
    'refs': ['soulwork/art/concepts/ink-a.jpg'] + refs}, open(os.path.join(here, name + '.json'), 'w'), ensure_ascii=False, indent=2)

BODY = ['art-tool/models/sw-body/' + r for r in ('out/sw-body.glb', 'model.py', 'rig.py', 'moves.py', 'publish.py', 'quality.py')]

brief('sw-hero', """The hero, exactly the person who stands in the picture with the back to us: young, grown, lean, 1.80 m tall, seven and a half heads. Cropped tousled black hair, a thin,
quiet, serious face (we see it in the menu): straight brows, dark eyes, neither clearly man nor woman. A short mantle of heavy cloth with torn hem and a plain hood lying on the shoulders, almost ink black, with three or
four clearly lighter patches; high between the shoulder blades it is tied with one careful knot of pale cloth, where the wearer could not reach. One dented plate on the left
shoulder, the lightest thing on him. A dark tunic with ragged hem to the middle of the thigh, a belt of rope with a coil of rope and two small stone weights at the left
hip, loose trousers, pale bandages round the forearms and shins, low wrapped boots. He weighs almost nothing: slender ankles and wrists, cloth that hangs a little as if in water.
In the right hand a plain straight sword (0.85 m blade, worn steel, almost paper white with one dark groove, plain cross guard), on the left forearm a small round shield, the lid of a cask:
dark boards, a pale iron rim and boss, 0.56 m wide.""",
  'The player sees him from behind and above at 4 to 6 metres for hours: the back view matters most, then the front in the menu at 2 metres.', 7000,
  SKEL + """
- MESHES, each skinned to that skeleton, with these exact names, all on one texture: 'head' (head, neck, hair), 'body' (trunk, mantle, hood, plate, belt, arms down to
  5 cm above the elbow), 'hands' (from there over forearms and bandages to the fists), 'legs' (from the waist down, under the tunic's hem), 'sword' (all on gripR), 'shield'
  (all on foreL, its outer face away from the body, its middle in front of the wrist). They are exchanged in the game for other clothes, so each seam lies there: the root of the neck, 5 cm above
  the elbow, the waist. At each seam the upper piece overlaps the lower one by 3 cm and stands at least 1 cm away from it, so that no hole shows in any pose and nothing lies in the same place.
  Budget: body 2600, head 1300, hands 900, legs 1200, sword 250, shield 400.
- At most 4 weights per corner. Shoulders, elbows, hips and knees keep their volume in the tight ball of the roll, in the two handed blow and in the run: look at the worst
  frame of every motion from four sides and repair what collapses, or where cloth cuts into the body.
- MOTIONS: take the six motions of the file over unchanged and give the four cloth bones their part: heavy cloth that trails 2 to 4 frames behind and never goes through legs or back.
- One texture 1024 x 1024: the face, the hood and the back of the mantle get a generous share.""",
  ', and below it: the figure from behind at the distance of the game on a dark, a middle grey and a pale ground; the face large; six moments of the motions; the four pieces head, body, hands, legs side by side', BODY + ['art-tool/models/sw-moves/sw-moves.glb'])

brief('sw-leadback', """The lead carrier, the big bent figure in the middle of the picture: one of those who had to carry other people's weight for centuries and has grown together with it.
A foe, but a sad one, no longer a man: a broad creature bent forward until the trunk lies almost level, highest point of the body 1.6 m, top of the load about 2.1 m, 1.5 m wide at the shoulders. Short bowed thick legs with broad feet. Enormously
long, heavy arms hanging to the floor. The head hangs low before the chest behind a curtain of long pale hair; one sees only a hint of a tired face. Skin like old clay, middle grey, folds
and sinews in broad strokes. On the back a stack of rough lead slabs, the darkest thing after the fists, with paper white broken edges, partly sunk into the flesh, tied on with one thick pale rope across the chest. Both
fists are cast into rough blocks of lead, 0.42 m thick, almost black with one white scratched edge: with these he strikes. Rags round the hips.""",
  'Two or three of them at once, from 3 to 12 metres, mostly from the front. One must see from afar that the back is a wall of lead and that the fists are heavy.', 4000,
  """- SKELETON: an armature of its own, 'sw-carrier', with the bone names of refs/sw-body.glb where they fit: root (on the floor, never moves), hips, spine, chest, neck, head, jaw; per side shoulder, arm, fore,
  hand, leg, shin, foot, toe (armL, armR ...); 'lead' (child of chest, moves the whole stack a little against the back), 'hair1' and 'hair2' (child of head), 'rags' (child of hips).
  Rest pose standing and bent as he is, arms hanging free of the body, knees bent. Feet flat on the floor at y = 0.
- MESHES: 'body' (one surface with fists, hair and rags) and 'lead' (the stack with the rope), one texture. At most 4 weights per corner. The skin must survive this: both fists lifted over the head and back over the shoulder; bent down till the fists lie on the floor; lying flat on the belly; lying on the back on the stack; one knee on the floor.
- MOTIONS, 30 frames per second, separate actions, root never moves, all begin and end in the first pose of idle: 'idle' 3.0 s loop (stands swaying under the load, heavy breath, one fist drags half a
  hand's breadth and comes back) and 'walk' 1.5 s loop, two steps at 1.5 m/s (drags himself forward, every step catches a fall, the load rocks a frame or two later, a fist brushes the floor; planted feet travel backwards at exactly 1.5 m/s, slip under
  15 mm). Use a control rig with inverse kinematics; refs/rig.py and moves.py show how this was done for the hero. Keep the rig script clean: his blows are made with it in the next step.""",
  ', and below it: the figure from the front on a dark, a middle grey and a pale ground at the distance of the game; the five hard poses named above; a strip of 10 moments of the walk', BODY)

brief('sw-swallower', """The first boss: THE SWALLOWER OF WEIGHTS, the old keeper of the weighing gate. For centuries he secretly kept back other people's weight and hid it where nobody would look: he swallowed it. A mountain of flesh, 4.2 m
tall, yet with the small, round, kind face of a very old doorkeeper: mild half closed eyes under white brows, a soft mouth, a few white hairs. The face stays kind in everything he does; that is what is sad and uncanny
about him. He is a creature, not a fat man: the belly is a hanging sack that reaches almost to the floor, and hundreds of weights have pushed into it from inside, so that square corners, rings and rounded lead weights stand out under the stretched skin like
furniture under a sheet; between them deep dark folds. Narrow old shoulders far up, long thick arms with very large hands, blackened with lead up to the elbow: ink black, the darkest thing on him. Short pillars of legs with broad feet. The remains of a keeper's
leather apron with a ring of keys and a few paper slips at the side, a small bare scale on a cord round the neck. Skin the colour of paper, pale against the dark gate.
HE HAS TWO SHAPES on the same skeleton. HEAVY: as described. LIGHT, after everything has come up again: the same old man with the same face, but empty: the belly is a slack bag of thin folds that hangs and flaps like wet cloth, ribs and shoulder
blades show, arms and legs are long and thin, the black hands look even larger; the empty skin at the arms and flanks hangs in lobes almost like a torn sail. He floats.""",
  'One of him, 4.2 m tall, seen by a hero of 1.8 m from 2 to 14 metres, mostly from the front and a little from below. Face, hands and belly must be read at any distance.', 13000,
  """- SKELETON: an armature of its own, 'sw-glutton', used by both shapes: root (on the floor, never moves), hips, spine, chest, neck, head, jaw; belly1, belly2, belly3 (from the hips forward and down, one behind the other, each may be scaled between 0.35 and 1.25);
  per side shoulder, arm, fore, hand, thumb, fingers1, fingers2, leg, shin, foot; skirts for the slack skin of the light shape: flapL, flapR (child of arm), tail1, tail2 (child of hips); apron. Rest pose: standing upright, arms hanging free of the belly, 25 degrees out. Feet flat on the floor.
- MESHES: 'heavy' (at most 7000 triangles) and 'light' (at most 6000), only one of them is shown at a time, so they may stand in the same place; both on the same bones, face the same in both. One texture 1024 x 1024 for both; the head uses the same part of the texture twice.
  At most 4 weights per corner. When belly1 to belly3 of the heavy shape shrink to 0.4 the outline must come close to the light shape: the game changes from one to the other at that moment.
- The skin must survive this: both hands straight up and the body leaning back; the belly on the floor with stretched arms; an arm swung out level to each side as far as it goes; one leg lifted; for the light shape: stretched out level in the air, and rolled up as thin as a rope.
- MOTIONS, 30 frames per second, separate actions, root never moves: 'idle' 4.0 s loop for the heavy shape (the belly breathes and settles after the body, fingers count something), 'walk' 1.8 s loop, two steps at 1.7 m/s (each step rolls the belly to one side, planted feet travel
  backwards at exactly 1.7 m/s, slip under 25 mm), 'float' 3.6 s loop for the light shape (hangs with toes just off the floor, arms open a little, skin and hands sway behind the body like in water). Use a control rig with inverse kinematics; refs/rig.py and moves.py show how this was done for the hero. Keep the
  rig script clean: his blows are made with it in the next step.""",
  ', both shapes, and below it: both from the front on a dark, a middle grey and a pale ground with a man of 1.8 m as a grey outline beside them; the face large; the hard poses named above; the heavy shape with the belly at 1.0, 0.7 and 0.4', BODY)

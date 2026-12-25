# Writes the briefs of the foes' motions for soulwork, made on the accepted rigs of sw-leadback and sw-swallower, and the hero's later motions.
# Times and steps follow soulwork/content/foes.ts; what must be seen follows soulwork/docs/FOES.md.
import json, os
here = os.path.dirname(os.path.abspath(__file__))

def brief(name, who, src, first, moves, size, weight):
  json.dump({'game': 'soulwork', 'size': size, 'thin': '10 mm', 'gap': '4 mm', 'triangles': 14000,
    'what': f"""MOTIONS ONLY for {who}. The model, its texture, skeleton, control rig and first motions already exist and are accepted: refs/{src}.glb and its scripts refs/rig.py, refs/moves.py, refs/publish.py,
refs/verify.py. Keep meshes, texture, bones and rest pose EXACTLY as they are and make new motions with the same rig; only the new motions go into the new file. No concept picture, no painting, no modelling.
The game is a slow, weighty sword game in which the player reads every blow from its pose: what comes must be understood from the silhouette alone. {weight}""",
    'keep': f"""- 30 frames per second, extra keys where the pose changes fast, linear keys, every action has keys for every bone, exact names and lengths. {first}
- THE GAME MOVES THE FIGURE, the file never does: the bone root stays at zero. A motion with a STEP is moved by the game at an even speed between the two moments given. So a foot that stands on the floor during that time must
  travel backwards in the file at exactly that speed, and stand still in the file at all other times. In the check add the game's travel: a planted foot then slips less than 20 mm.
- EVERY BLOW HAS THREE CLEAR PARTS. The warning: a big, simple pose, reached early and then HELD almost still (a slow creep of a few degrees) until just before HIT. The blow: only 3 to 5 frames, the
  striking part passes through the place in front exactly during HIT and is fastest there. The recovery: visibly helpless, long, the body catches its own weight, so that everyone sees: now one may strike. Do not make warnings faster or shorter than written.
- THE MOTIONS:
{moves}
- HOW TO ANIMATE: control rig with inverse kinematics; key poses at uneven times, broken curves, every part of the chain begins 1 to 4 frames after the one before it (hips, trunk, shoulder, elbow, hand; belly, hair, cloth and load last and longest), arcs, overshoot, settle, then bake.
- CHECK WITH NUMBERS over all frames, results into notes.md: slip as above; nothing more than 15 mm below the floor, except where soft flesh is pressed flat; joints never the wrong way; loops close in place and speed; no limb passes through the trunk; the moment of the greatest speed of the striking part of every blow.
- CHECK WITH YOUR EYES: film strips of 12 even moments from the front, the side and from above behind the hero (he stands 2.5 m in front and is 1.8 m tall), large enough to judge. Look at the silhouette of every held warning in black: each must differ clearly from all others. Redo the weakest first. At least three rounds.""",
    'sheet': ' small in a corner, and for EACH motion a strip of 12 even moments with its name, and one row with the black silhouettes of all held warnings',
    'refs': [f'art-tool/build/codex-model/{src}/' + r for r in (f'out/{src}.glb', 'rig.py', 'moves.py', 'publish.py', 'verify.py')]}, open(os.path.join(here, name + '.json'), 'w'), ensure_ascii=False, indent=2)

brief('sw-moves-leadback', 'the lead carrier', 'sw-leadback', "All motions begin and end in the first pose of 'idle' unless another beginning or end is given.", """  1 haul, 2.10 s, HIT 1.10-1.28, STEP 1.3 m forward from 0.80 to 1.15: both lead fists are heaved up over one shoulder and high over the head, held there from 0.55 to 1.0 while he sways under them; then everything comes down before him, the fists strike the floor 1.6 m in front, the load jolts; he drags himself up.
  2 heave, 2.60 s, HIT 1.60-1.78, STEP 1.6 m from 1.30 to 1.65: the same blow, but the warning is different: he sinks deep into the knees, both fists drawn back LOW beside one hip, one long breath until 1.5, then they swing up and over in one movement and come down.
  3 topple, 3.00 s, STEP 0.6 m from 0 to 0.40: begins in the pose haul has at 1.30 s. The blow met nothing: the load goes on, pulls him over his fists, at 0.45 he lies flat on his belly under the slabs, struggles, arms press twice in vain, at 2.3 he gets a knee under himself, up at 3.0.
  4 backfall, 2.50 s, HIT 0.80-0.95: he feels somebody behind him: bends far FORWARD until the head almost touches the floor (held 0.35-0.65), then throws himself up and backwards, the slabs crash flat on the floor behind him, legs in the air; rocks once, rolls over the side back onto feet and fists.
  5 shove, 1.35 s, HIT 0.60-0.72: turns one shoulder back and away (held), then rams it forward with a short stamp of the front foot.
  6 hurt, 0.50 s: a blow that he hardly feels: head and hair jerk aside, the load slips a hand's breadth and is caught again.
  7 open, 2.20 s, loose end: he has lost his balance: sits back on one knee, both fists hang, the head sways, chest open to the front, breathing hard; stays so. Ends in that pose, not in idle.
  8 killed, 1.60 s, from the pose of open: struck by a sword from the front at 0.60 (the hero stands 1.1 m before him): the chest gives, the body rises a little on the blade, holds until 1.05, then is pushed off and sinks forward onto the fists. Ends lying on fists and knees.
  9 rise, 1.00 s, from the last pose of killed up into idle.
  10 die, 2.40 s: the knees give way, he sets down one fist after the other as carefully as a man who may at last put down his load, leans the head on them and lies still under the slabs. Does not end in idle.
  11 notice, 0.90 s: the head turns up out of the hair towards the enemy, one fist scrapes round, he shifts the load higher with a jerk.""",
  'Two or three at once, 2 to 10 metres away, mostly from the front.', "He is the heaviest thing on two legs: nothing starts quickly, nothing stops quickly; the load on his back always moves a moment after him and drags him along. He is sad, not wild.")

brief('sw-moves-swallower', 'the first boss, the Swallower of Weights, in his HEAVY shape', 'sw-swallower', "All motions begin and end in the first pose of 'idle' unless another beginning or end is given. Judge everything on the mesh 'heavy'.", """  1 weigh, 4.0 s, loop: before the fight, his back to whoever comes: he stands bent, holds the small empty scale from his neck between two huge fingers before his face and watches its needle; once he taps it gently.
  2 notice, 2.4 s: from weigh: he lets the little scale sink onto his chest, turns the head over the shoulder, then with three heavy steps on the spot turns to the front, spreads the arms like a doorkeeper who lets nobody pass. Ends in idle. (The game turns him meanwhile; root stays.)
  3 bellyfall, 3.50 s, HIT 1.35-1.50, STEP 2.4 m forward from 1.05 to 1.40: stretches up on his toes, both arms straight up, leans far back, belly lifted (held 0.7-1.05), then lets himself fall forward: the belly hits the floor, flattens, wobbles; he lies on it with paddling arms until 2.6, pushes himself up.
  4 armsweep, 1.90 s, HIT 0.95-1.20: right arm stretched out level behind him, trunk wound up to the right (held 0.45-0.85), then the flat hand mows from right to left at the height of a man's chest through the whole half circle in front.
  5 armback, 2.10 s, HIT 0.80-1.05: begins in the pose armsweep has at 1.25 s: the same arm comes back from left to right, a little lower. Ends in idle.
  6 stamp, 2.00 s, HIT 1.00-1.12: leans the whole trunk to one side until one leg comes up knee high (held 0.5-0.9), then stamps it down; belly and floor seem to jump.
  7 spew, 2.90 s, HIT 1.35-1.75: hands on the belly, the belly swells (belly bones to 1.2), head far back, cheeks full (held 0.8-1.25), then the head shoots forward, jaw wide open, a stream (made by the game) goes out from the mouth from 1.35 to 1.75; he wipes his mouth, a little ashamed.
  8 gulp, 2.70 s, HIT 1.20-1.35, STEP 1.0 m from 0.90 to 1.25: bends down, both open hands low and wide on both sides, palms forward, like one who wants to catch a hen, but gently (held 0.5-1.0), claps them together before him at the height of 1 m, straightens up, holds what he has caught carefully before the chest until 1.9, sets it down to one side.
  9 hurt, 0.60 s: only the skin of the belly and the head answer the blow.
  10 shed, 1.10 s: hit hard: a cramp, one hand on the belly, jaw open downwards: something heavy falls out before his feet; belly bones shrink by 6 percent and come back.
  11 eat, 2.0 s, loop: bent down, one hand after the other brings something from the floor to the mouth, he swallows, the belly takes it.
  12 open, 2.20 s, loose end: out of balance: sits down backwards on the floor, belly between the legs, hands beside him, dazed kind face, low enough for a man to reach. Ends sitting.
  13 killed, 1.60 s: from the last pose of open: a man thrusts into the belly from the front at 0.60, holds until 1.05, draws back; the belly quakes. Ends sitting.
  14 rise, 1.20 s: from the last pose of open up into idle.
  15 retch, 4.00 s: bends over deeper and deeper, hands on the knees, three heaves at 0.7, 1.4, 2.1, each time the belly shrinks (belly bones 1.0, 0.8, 0.6, at 2.6 0.4), at 2.6 everything is out and he is almost thin: THERE the game changes to the light shape; from 2.6 to 4.0 the heels leave the floor, he looks astonished at his own feet, rises and ends exactly in the first pose of 'float'. Judge the part after 2.6 on the mesh 'light'.""",
  'One of him, 4.2 m tall, 2 to 10 metres away, from the front and a little from below.', "He is a mountain that has to be set in motion: hips first, then the trunk, then arms and head; the belly swings a third of a second after everything. All he does is meant kindly: he wants to send the hero back, not to kill him. No rage, no roaring.")

brief('sw-moves-swallower2', 'the first boss, the Swallower of Weights, in his LIGHT shape', 'sw-swallower', "All motions begin and end in the first pose of 'float' unless another beginning or end is given. Judge everything on the mesh 'light'. The game lifts him 1.1 m higher than in the file, except where it is said that he is on the floor.", """  1 fly, 1.6 s, loop at 4.2 m/s forward: leans forward, arms trail behind, skin flutters, long slow strokes with the legs as if wading.
  2 swoop, 2.20 s, HIT 0.85-1.15, STEP 8 m forward from 0.70 to 1.20: draws back and up like a kite in a gust, arms spread wide (held 0.35-0.65), then shoots forward stretched out level, both black hands before him; tumbles once at the end, finds up and down again.
  3 drop, 3.90 s, HIT 1.75-1.88, STEP 5 m from 0.50 to 1.45: gathers himself small, shoots up (the game lifts him; in the file only the pose: arms along the body, looking down), hangs with drawn up knees from 0.6 to 1.6, then falls flat with spread arms: at 1.75 he lies on the floor (in this clip from 1.75 on height zero is the floor), limp like wet cloth until 3.2, then lifts again.
  4 slap, 1.05 s, HIT 0.55-0.70: the right hand far out to the side and back (held), then a flat slap from right to left.
  5 slap2, 1.00 s, HIT 0.50-0.65, STEP 0.8 m from 0.15 to 0.45: begins in the pose slap has at 0.72 s: the left hand comes from the left side.
  6 slap3, 2.30 s, HIT 0.85-1.00, STEP 1.2 m from 0.50 to 0.85: begins in the pose slap2 has at 0.67 s: both hands go up over the head and HANG there a moment longer than one expects (held 0.35-0.75), then clap down before him; he folds over them and needs long to unfold.
  7 billow, 2.20 s, HIT 0.90-1.15: twists himself round his long axis until he is thin as a rope, arms round the body (held 0.45-0.85), then unwinds in one turn, arms and skin fly out level all round; swings out.
  8 hurt, 0.50 s: blown back by the blow like a curtain, swings forward again.
  9 open, 2.20 s, loose end: sinks down to the floor (height zero), sits crumpled with hanging arms, the face looks up, kind and tired. Ends sitting.
  10 killed, 1.60 s: from the last pose of open: a man thrusts from the front at 0.60, holds until 1.05, draws back. Ends sitting.
  11 rise, 1.20 s: from the last pose of open up into float.
  12 die, 5.00 s: he comes down to the floor softly, on his knees; sits back on his heels, looks at the hero; one black hand is stretched out slowly, palm down, as if he patted the head of a child who stands there, at the height of 1.1 m; the hand sinks, the head bows, he lies down on his side and draws up the knees. Very slow and quiet. Ends lying (the game lets him sink into the ground).""",
  'One of him, 4.2 m tall, 2 to 12 metres away, mostly from the front and from below.', "He weighs nothing now, like a sheet on a line: he drifts, every start blows him forward, every stop lets skin, arms and belly run on; but the blows are quick. The same kind face. No rage.")

# The hero's later motions, on the mannequin.
spec = json.load(open(os.path.join(here, 'sw-moves-act.json')))
a, b = spec['keep'].index('  1 roll-light'), spec['keep'].index('- HOW TO ANIMATE')
spec['keep'] = spec['keep'][:a] + """  1 toss, 0.72 s: throws a small lump of lead with the right hand, though the sword stays in it: the lump lies between thumb and guard; short swing back beside the ear, the hand lets go at 0.30 s in front of the shoulder, high, forwards. Ends in ready.
  2 climb, 0.90 s, loop, up a ladder: two rungs of 0.36 m in one loop, so the game lifts him at 0.80 m/s evenly; hands and feet that hold a rung travel down in the file at exactly that speed; rungs lie 0.32 m in front of the root, the body leans to them; right hand and left foot, then left hand and right foot. The right hand holds sword and rung together, the blade points outwards to the right and back.
  3 climb-off, 0.80 s: from climb's first pose over the upper edge: hands press down on the edge, one knee up, stands up into ready. The game lifts him 0.9 m from 0 to 0.5 and moves him 0.6 m forward from 0.3 to 0.7, both evenly.
  4 clang, 0.58 s: his blow struck a wall: the arm stings, sword thrown out to the right, shoulders up, back to ready. Begins in the middle of a blow, sword arm stretched forward.
  5 caught, 1.20 s: held by something much bigger: lifted under the arms, legs kick slowly, arms pressed to the body. First and last pose the same, hanging, feet 0.4 m above the floor.
  6 dragged, 0.80 s: hooked at the chest from the front and pulled: body bent forward round the hook, heels plough, arms fly forward; falls on one knee, up into ready. STEP 1.6 m forward from 0.05 to 0.35.
  7 take, 0.90 s: bends one knee, the left hand picks something from the floor in front, puts it to the belt. Ends in ready.
  8 push, 1.80 s: both hands against a heavy door leaf in front (hands 1.25 m high, 0.55 m before the root; the sword stays in the right hand, blade up), pushes with the whole weight, one step. STEP 0.7 m forward from 0.5 to 1.4. Ends in ready.
  9 sit-down, 1.40 s: from idle's calm stance onto one knee, sword set upright before him: ends exactly like a man who rests on one knee with both hands on the pommel and bowed head.
  10 wake, 2.60 s: lies on his back 0.5 m above the floor with hanging head and limbs, sinks down slowly, a breath like after long diving, turns to the side, onto the knees, up into ready.
""" + spec['keep'][b:]
json.dump(spec, open(os.path.join(here, 'sw-moves-more.json'), 'w'), ensure_ascii=False, indent=2)

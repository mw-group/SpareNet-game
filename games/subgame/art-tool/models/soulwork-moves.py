# Writes the briefs of the hero's motions for soulwork (sw-moves-*.json). The mannequin sw-body carries them until the real figures
# exist; every human figure shares its skeleton. Times and steps follow soulwork/content/blows.ts and docs/FIGURES.md.
import json, os
here = os.path.dirname(os.path.abspath(__file__))

COMMON = """MOTIONS ONLY. The mannequin, its sword, its skeleton and its control rig already exist and were accepted: refs/sw-body.glb,
refs/model.py, refs/rig.py, refs/moves.py, refs/publish.py, refs/quality.py, refs/validate.py. Keep the body, the sword, the texture, the bones and
the rest pose exactly as they are; build the file from these scripts and write new motions with the same rig. No concept picture, no
painting, no new modelling. The old motions stay out of the new file, except that 'ready' (its first pose) is what every single motion
of the armed man begins and ends with, to the last bone. The six accepted motions show the quality that is wanted; look at them first.
The motions are for a slow, weighty sword game in which the player reads every blow from its pose. They must look like a trained human
body with weight, never like a puppet whose limbs swing about. The hero is an unusually light person: he lands softly on the ball of the
foot, and after a stop the body settles half a beat late."""

KEEP = """- FOUR NEW BONES for cloth, the same in every file of this game, no roll, nothing is skinned to them yet. Places in Blender's world at
  rest: cape1 (child of chest) from (0, 0.13, 1.42) to (0, 0.16, 1.05); cape2 (child of cape1) on to (0, 0.18, 0.62); skirtF (child of
  hips) from (0, -0.11, 0.98) to (0, -0.13, 0.55); skirtB (child of hips) from (0, 0.12, 0.98) to (0, 0.15, 0.55). (The figure faces -Y;
  if the scripts use another front inside, turn these with it.) Animate them as heavy cloth: they hang down, trail behind the motion by 2 to 4 frames, never pass through
  the legs or the back.
- THE GAME MOVES THE FIGURE, the file never does: the bone root stays at zero. A motion with a STEP is moved by the game at an even speed
  between the two moments given. So a foot that stands on the floor during that time must travel backwards in the file at exactly that
  speed (step divided by its time), and stand still in the file at all other times. In the check, add the game's travel to the file's
  positions: a planted foot then slips less than 15 mm. During a step at least one foot steps or pushes off, as in fencing.
- 30 frames per second, extra keys where the pose changes fast; separate actions with these exact names and lengths. Linear keys, every
  action has keys for every bone.
- THE MOTIONS (HIT is the time in which the blade touches: it must sweep through the target in front exactly then, and be fastest then):
{moves}
- HOW TO ANIMATE: with the control rig (feet and hands by inverse kinematics with pole targets, hips free, spine and chest as turns). Key
  poses at uneven times as an animator does (anticipation, extreme, contact, overshoot, settle), broken curves, every part of the chain
  begins 1 to 3 frames after the one before it, arcs, held extremes, then bake. Fists stay closed on the grip; the blade never passes through the body.
- CHECK WITH NUMBERS over all frames, results into notes.md: slip as above; no part of body or sword more than 10 mm below the floor;
  knees and elbows never the wrong way and never more than 150 degrees; apart from rolls and blows no bone turns more than 60 degrees
  in one frame; loops close in place and speed; the first and last pose of the single motions equal the first pose of 'ready'.
- CHECK WITH YOUR EYES: film strips of 12 even moments from the side, the front and three quarters behind, large enough to judge hands and
  feet, and the path of the sword's tip. Compare with how real people do it. Redo the weakest motion first. At least three such rounds."""

SETS = {
  'sw-moves-walk': """  1 ready, 3.0 s, loop: exactly the accepted one, plus the cloth bones.
  2 idle, 4.0 s, loop: standing at rest, sword hanging down beside the right leg, weight mostly on one leg, slow breath, once a small look to the side.
  3 walk, 1.0 s, loop, two steps at 1.6 m/s: calm, watchful, sword low at the right. Heel, roll over the foot, push off.
  4 jog, 0.68 s, loop, two steps at 4.4 m/s: the usual way to move. Short time in the air, body quiet, sword low behind the right hip.
  5 run, 0.60 s, loop, two steps at 6.6 m/s: flat out, trunk 18 degrees forward, long strides, a clear time in the air.
  6 strafeL, 0.80 s, loop at 2.2 m/s to his own left: facing the enemy in the stance, the feet pass or close without crossing badly, hips low and level, the sword always towards the enemy.
  7 strafeR, 0.80 s, loop at 2.2 m/s to his own right: the same to the other side, not a mirror picture: the sword stays in the right hand.
  8 back, 0.84 s, loop at 2.0 m/s backwards, facing the enemy, ball of the foot first.
  9 guard, 3.0 s, loop: the stance with a shield on the left forearm: left fist in front of the chest at the height of the chin, elbow down, the body turned behind it, sword drawn back at the right hip. No shield mesh.
  10 guard-walk, 0.92 s, loop at 2.2 m/s forward: the upper body exactly like guard, the legs stalk forward.""",
  'sw-moves-act': """  1 roll-light, 0.55 s, STEP 4.2 m over the whole time, fast at first: roll like the accepted 'roll', but flatter and longer: he floats a moment with the hands out before he touches, one quick turn, up without effort.
  2 roll, 0.62 s, STEP 3.6 m: the accepted roll at this length. Repair only this: the thighs must not press into the pelvis in the tight ball, and the head tucks in earlier so that the back of the shoulders touches first, not the skull.
  3 roll-heavy, 0.78 s, STEP 2.6 m: a man with a load on his back: drops onto one knee and forearm, tumbles over like a sack, lies flat for two frames, pushes himself up with the hand.
  4 backstep, 0.46 s, STEP 1.7 m backwards, first 0.30 s: a quick hop back from the front foot, lands on the back foot, knees soft.
  5 hurt, 0.50 s: like the accepted one, without a foot that slides.
  6 hurt-big, 0.90 s: struck so hard that he is turned halfway round to the left and catches himself with two stumbling steps, a hand almost on the floor, then up.
  7 down, 1.10 s: from ready, thrown onto his back: feet leave the floor, hip and back hit the floor at 0.40 s, a small rebound, he lies. Does NOT end in ready but lying.
  8 rise, 0.80 s: from exactly the last pose of down: rolls onto the side, foot under him, up into ready.
  9 guard-hit, 0.35 s: begins and ends in the first pose of a shield guard (left fist in front of the chest at chin height, elbow down, body behind it, sword back at the right hip): the arm is driven to the chest, the body gives in the knees.
  10 guard-broken, 1.60 s: from that guard: the shield arm is torn open to the left, chest open, he staggers and stands wide open with hanging head until 1.1 s, ends in ready.
  11 parry, 0.62 s: the left forearm is swung from the inside to the outside like a slap with a small shield, widest at 0.10 to 0.19 s, short, then back to ready.
  12 bounce, 0.62 s: his own blow springs back from something hard: the sword arm is thrown up and back, the body follows, he catches himself, ready.
  13 drink, 1.10 s: the left hand takes a small bottle from the belt at the left, to the mouth at 0.62 s, head back a little, puts it away. The sword hangs low meanwhile. No bottle mesh.
  14 die, 2.60 s: the body gives way at the knees, the sword hand opens a little, but instead of falling he loses his weight: chest and arms lift, the heels leave the floor, he rises slowly 0.5 m on his back with hanging head, arms and legs, like one who lies in still water. Does NOT end in ready.""",
  'sw-moves-sword': """  1 light1, 0.86 s, HIT 0.28-0.38, STEP 0.6 m forward from 0.12 to 0.32: level cut from right to left through the height of the chest, 75 degrees right to 65 degrees left, born from the turn of the hips, short step of the front foot. The body is back in control at 0.50.
  2 light2, 0.84 s, HIT 0.24-0.34, STEP 0.6 m from 0.08 to 0.28: begins in the pose that light1 has at 0.50 s, NOT in ready; the cut goes back from left to right, slightly rising, the back foot steps past or closes up. Ends in ready.
  3 light3, 1.08 s, HIT 0.40-0.50, STEP 0.9 m from 0.20 to 0.44: begins in the pose that light2 has at 0.50 s; the sword goes over the head, then a cut straight from above with a full step, knees deep. Ends in ready.
  4 heavy, 1.30 s, HIT 0.60-0.72, STEP 1.1 m BACKWARDS from 0.04 to 0.26, then 1.9 m FORWARD from 0.42 to 0.66: he springs back, coils with the sword drawn back beside the right hip, point at the enemy, holds for three frames, then a long lunge with a thrust at the height of the breastbone, arm and back leg one line; he needs until 0.98 to pull himself up.
  5 run-hit, 0.98 s, HIT 0.30-0.42, STEP 1.7 m from 0 to 0.36: out of the run (first pose: a runner in the push off, sword low behind the right hip), a wide cut from right to left with the whole running weight, slides to a stop on the front foot. Ends in ready.
  6 roll-hit, 0.78 s, HIT 0.20-0.30, STEP 0.8 m from 0 to 0.24: begins low, on one knee as at the end of a roll, thrusts upwards from there. Ends in ready.
  7 fall-hit, 0.90 s, HIT 0.02-0.10: he lands from a height with both hands on the sword, point first into what is under him: first pose in the air directly above the floor (feet 5 cm up), knees go deep at 0.10, he kneels until 0.5, then up into ready.
  8 fall, 0.60 s, loop: falling, arms a little out, knees drawn up unevenly, cloth and hands float up.
  9 land, 0.70 s: hard landing from a height: feet at 0.0 on the floor, knees and hips fold deep, one hand touches the floor, up into ready.
  10 kill, 1.60 s, HIT 0.60: execution of an enemy who has lost his balance and stands bent 1.1 m in front of him: he takes hold of him with the left hand at the shoulder at 0.3, thrusts the sword upwards into the body at 0.60, holds still for 0.25 s, pushes him off with the left hand and draws the blade out at 1.1. Ends in ready.
  11 backstab, 1.50 s, HIT 0.55: the same from behind the enemy: left forearm around, level thrust at 0.55, holds, pushes him forward off the blade with the foot or hand at 1.0. Ends in ready.
  12 rest, 4.0 s, loop: sits on one knee before a low lamp, sword set upright before him, both hands on the pommel, head bowed, breathes. Not from ready.""",
}
refs = ['out/sw-body.glb', 'model.py', 'rig.py', 'moves.py', 'publish.py', 'quality.py', 'validate.py']
for name, moves in SETS.items():
  json.dump({'game': 'soulwork', 'what': COMMON, 'size': 'The player sees the figure from behind at 4 to 6 metres and judges it by its motion alone.',
    'thin': '10 mm', 'gap': '4 mm', 'triangles': 5000, 'keep': KEEP.replace('{moves}', moves),
    'sheet': ' of the standing figure small in a corner, and for EACH motion a strip of 12 even moments from the side with its name',
    'refs': ['art-tool/models/sw-body/' + r for r in refs]}, open(os.path.join(here, name + '.json'), 'w'), ensure_ascii=False, indent=2)

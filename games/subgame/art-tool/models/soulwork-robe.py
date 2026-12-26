# Writes the brief of the first clothes the hero can change into: the needle reader's robe, in four pieces that take the place of the meshes of sw-hero.glb.
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
second = runpy.run_path(os.path.join(here, 'soulwork-second.py')); brief, SKEL = second['brief'], second['SKEL']
hero = 'art-tool/models/sw-hero/'
brief('sw-robe', """CLOTHES FOR THE HERO of refs/sw-hero.glb, in four pieces: the things of one who sat day and night below a great needle, read it, and wrote down what he was told to. The person who wears them is THE SAME HERO: same body, same height, same face, same hair.
'robe-head': a soft plain cowl over the head, falling on the shoulders, dark, sewn A LITTLE CROOKED: its middle seam runs 8 degrees aslant over the crown; inside it the hero's face and a few strands of his hair, unchanged.
'robe-body': a long light robe, warm middle grey, clearly LIGHTER than the hero's old mantle, high closed collar, straight folds, a flat pale sash; down to the middle of the shin, slit at both sides so that one can run in it. The BACK is what one sees all the time: between shoulder blades and seat it is rubbed shiny and WHITE with the chalk of a wall, a large pale patch with the soft print of a leaning back, two dark folds running through it. That is the sign of it.
'robe-arms': long narrow cuffs over the forearms, buttoned; the RIGHT one is black with ink from the wrist to the elbow, the left one clean and pale; bare hands.
'robe-legs': plain dark trousers, narrow, and low cloth shoes; under the LEFT heel a sole built up of thin layers of cork, 3 cm, light, each layer visible from behind (paint and shape only: the foot bones stay where they are, the shoe reaches no deeper than y = 0).""",
  'The player sees him from behind and above at 4 to 6 metres for hours: the back view matters most, then the front in the menu at 2 metres.', 5800,
  SKEL + """- ONLY THESE FOUR MESHES, with exactly these names, skinned to that skeleton: 'robe-head' (1300 triangles), 'robe-body' (2600, trunk and arms down to 5 cm above the elbow), 'robe-arms' (900, from there to the fists), 'robe-legs' (1000, from the waist down). They stand in for 'head', 'body', 'hands', 'legs' of refs/sw-hero.glb ONE BY ONE: every one of them must also fit together with the old neighbours, so the seams lie in the same places with the same overlap (upper piece 3 cm over the lower, at least 1 cm away from it).
  No hole and no skin poking through in any mixture of old and new pieces. Start from the hero's own meshes and scripts. The fists are his, in the same shape, so that weapons fit.
- The robe hangs on cape1, cape2 (back), skirtF, skirtB, blended with the thighs.
- At most 4 weights per corner. Test with ready, run, roll, heavy, climb and sit of refs/sw-hero.glb and repair what collapses or where a leg comes through the cloth. NO MOTIONS go into the new file.
- One texture of 768 x 768 of its own (not 1024: the file of the hero must stay small); the back gets a generous share. Where two layers lie over each other at a seam they never share a plane.""",
  ', and below it: the hero in all four pieces from behind at the distance of the game on a black, a middle grey and a pale ground; six moments of the motions; each piece alone on the old hero; the four pieces side by side',
  ['art-tool/build/sw-third/sw-hero.glb'] + sorted(hero + f for f in os.listdir(os.path.join(here, 'sw-hero')) if f.endswith('.py')))

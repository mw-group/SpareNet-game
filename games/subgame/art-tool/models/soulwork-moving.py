# Writes the briefs of two sets that were found wanting when the figures were watched moving (soulwork/docs/JANUARY.md, rows 4.5 and 4.6): python3 soulwork-moving.py
# After them figure.ts has to use them: the caller takes `turn` while it turns on the spot, and `sways` goes; which() takes jogL, jogR and jog-back for the hero from 2.8 m/s on.
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
foe = runpy.run_path(os.path.join(here, 'soulwork-foemoves2.py'), run_name='lib')['foe']
foe('sw-moves-caller2', 'the caller', 'sw-caller', "THESE ARE LOOPS, no blows: there is no HIT, no warning and no held pose. Both begin and end in the first pose of the accepted 'idle', with the same speed. It stays on its stool.", """  1 idle, 4.00 s, loop, the accepted one made anew, because in it nothing moves but the bell, by less than 40 mm, so that it looks like wood: now it LIVES while it waits. Two slow breaths, seen from 8 metres in breast and shoulders (the shoulders rise by 25 mm); the long neck sways like a reed, its upper end 0.12 m to one side and later 0.08 m to the other,
    the head and the horn arrive after it; once, between 2.2 and 3.0, one hand lets go of the knee, strokes the horn and goes back. Never larger than that: the deep breath of 'call' is its warning and must not be mistaken for this one.
  2 turn, 1.20 s, loop: it turns round to its own left while the game turns the root, about 60 degrees a second; make the clip itself WITHOUT any turning of the root. The neck and the horn look 25 degrees ahead to the left the whole time, the breast 10 degrees; both feet push it round in short steps beside the stool, left foot, right foot, each lifted 60 mm; at each push the stool tips by 2 degrees and comes down again, the bell on its horn swings after. The game plays it backwards for the other side, so it must look right that way too.""",
  'One on every floor, sitting, 1.5 to 14 metres away.', 'Polite, conscientious, breathless. It waits for its turn to speak, and it is never quite still.')

d = json.load(open(os.path.join(here, 'sw-moves-more.json')))
head, tail = d['keep'].split('- THE MOTIONS')[0], d['keep'][d['keep'].index('- HOW TO ANIMATE'):]
d['keep'] = head + """- THESE ARE LOOPS, no blows. He keeps his eyes, breast and guard on somebody straight in front of him while his legs carry him elsewhere, FAST: 4.7 m/s, which is his jog. The old side and back steps are made for 2.2 and 2.0 m/s; at 4.7 the feet slide by a metre a second.
- THE MOTIONS:
  1 jogL, 0.60 s, loop, to HIS OWN LEFT at 4.7 m/s, 2.82 m in one round, no travel in the root. The pelvis turns up to 50 degrees into the way, the spine turns back again, so that breast, head and weapon stay to the front; the legs run, in front of and behind each other, with a short moment in the air as in 'jog'. No crossing that would trip him.
  2 jogR, 0.60 s, the same to his own right, not a mere mirror image: weapon and shield stay in their hands.
  3 jog-back, 0.60 s, straight backwards at 4.7 m/s: quick, long steps from the hip, on the balls of the feet, trunk a little forward, eyes to the front.
  In all three: the foot that stands moves against the way at exactly 4.7 m/s, within 0.2; never below the ground; THE LEFT FOOT IS FURTHEST AHEAD IN THE WAY AT 0.54 s, as in 'jog', because the game changes from one into the other in the middle of a step. Trunk, arms and hands from 'ready', with the small swing of 'jog'.
  4 to 15: the same three for the other four kinds of weapon: great-jogL, great-jogR, great-jog-back, and so with axe-, maul- and pole-. Hips and legs are THE SAME KEYS as in 1 to 3, copied by your script; trunk, arms and hands are those of '<kind>-ready' with the small swing of '<kind>-jog'. Nothing long goes into the ground or through the legs.
""" + tail
# The game's own file has all old clips of all five kinds on the same bones: 'jog', 'ready', 'great-ready' and so on are to be read there.
d['refs'] = d['refs'] + ['soulwork/assets/models/hero.glb']; d['keep'] += "\n- The clips named here ('jog', 'ready', 'great-jog' ...) are in refs/hero.glb, on the same bones."
d['size'] = 'The player sees him from behind at 3 to 4 metres nearly all the time, and most of all while he circles round a foe.'
json.dump(d, open(os.path.join(here, 'sw-moves-sidejog.json'), 'w'), ensure_ascii=False, indent=2)

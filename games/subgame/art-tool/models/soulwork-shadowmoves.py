# Writes the brief of the last fight's quiet motions (docs/BEAM.md, section 3): four of the shadow, one of the hero. The shadow is the hero's own body
# (art-tool/shade.mjs), so all of them are made on the hero's skeleton; everything it fights with are the hero's accepted blows.
# python3 soulwork-shadowmoves.py; the file is taken from the hero's first brief, so the common rules are the same.
import json, os
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, 'sw-moves-more.json')))
head, tail = d['keep'].split('- THE MOTIONS')[0], d['keep'][d['keep'].index('- HOW TO ANIMATE'):]
d['keep'] = head + """- THE HANDS ARE EMPTY AND OPEN in every motion here: leave the sword out of the new file, and where another rule speaks of closed fists or a grip it does not hold. The bones fingersR and fingersL stretch the fist into an open, soft hand, fingers a little bent, thumb apart.
  IT IS SEEN AS A BLACK SHAPE WITHOUT A FACE: everything must be understood from the outline alone, from in front at 2 to 6 metres. So both arms stand free of head and trunk, with air between them.
- THE MOTIONS:
  1 asks, 4.60 s, once, from the first pose of 'ready' and back to it: in the middle of the fight it stops and holds out both arms TO BE LIFTED UP, as one who is tired of standing. It must first be taken for the beginning of a grasp, and at the second look for the opposite. The sword arm sinks (0-0.4), feet come together, the shoulders fall;
    from 0.5 to 1.2 both arms rise forwards and up, not steep: hands at the height of the brow, 0.55 m before it, 0.5 m apart, PALMS TURNED TO EACH OTHER, elbows bent by 40 degrees and soft, head laid back by 12 degrees. HELD from 1.2 to 4.2, almost still: a breath, the arms sink by 3 cm with tiredness and are raised again once, the weight goes from one foot to the other. Then they drop, back to 'ready' by 4.6.
    No reaching, no snatching, no begging on the knees, no trembling. It is a GROWN-UP: no gesture of a small child, no bouncing on the toes.
  2 asks-on, 3.00 s, loop: only the held part of 'asks', first and last pose the same as 'asks' at 1.20, for the later times when it stops longer.
  3 goes-down, 3.20 s, once, from the first pose of 'ready': it has no strength left and does not fall: it turns the palms up, looks at them (0.3-0.9), bends the knees and lets itself down with one hand on the floor (1.0-2.0), sits on the floor, legs drawn up loosely to one side, back round (2.2); then both arms come up as in 'asks', lower, hands at the height of its own brow (2.4-3.1).
  4 waits, 5.00 s, loop, begins in the last pose of 'goes-down': sits with both hands raised, quite still; a slow breath, the head sinks and comes up again once.
  5 lifts, 5.20 s, once, THE HERO'S motion, he starts and ends in the calm first pose of 'idle': he lifts the sitting one off the scale; the game carries the other along, fixed to the hands and the breast of the hero. The shadow sits before him, its middle 0.75 m ahead of the root. He goes down on one knee (0.3-1.1), arms go under its arms and round its back, hands meet (1.2-1.8), he braces himself for a great weight, breathes in
    (1.8-2.1), rises, AND IT WEIGHS NOTHING: he comes up a little too fast and too high, onto the balls of the feet, catches himself (2.1-2.7). He stands holding it close, cheek beside its head, still, from 2.7 to 3.7; turns the trunk by 40 degrees to his left, bends forward and sets it on its feet on the ground beside him (3.7-4.6), opens the arms slowly and stands with empty open hands (4.6-5.2).
    At 2.70 the bones 'gripR' and 'gripL' must lie 0.22 m apart behind the back of a body like his own standing 0.30 m before the root.
""" + tail
d['size'] = 'The player sees it from the front at 2 to 6 metres, dark against white paper, and the last one from behind and slanting at 4 metres.'
d['sheet'] = d['sheet'] + ', and every motion once more as a bare black silhouette from the front'
json.dump(d, open(os.path.join(here, 'sw-moves-shadow.json'), 'w'), ensure_ascii=False, indent=2)

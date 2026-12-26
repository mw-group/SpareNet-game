# Writes the briefs of what the endings need (soulwork/docs/SHOTS.md, fifth pictures): two motions of the hero at the low table, and a loop at the table for
# the two of the others who do not sit in their own 'stay'. python3 soulwork-ending.py
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, 'sw-moves-more.json')))
head, tail = d['keep'].split('- THE MOTIONS')[0], d['keep'][d['keep'].index('- HOW TO ANIMATE'):]
d['keep'] = head + """- NO WEAPON: leave the sword out of the new file, and where another rule speaks of closed fists or a grip it does not hold. Hands are soft; the bones fingersR and fingersL open and close them.
- THE PLACE: he sits on the ground behind a very low table. Its top is 0.36 m above the ground, its middle 0.62 m in front of the root, 0.9 m wide, 0.5 m deep; build it as a plain box for your pictures only, it does not go into the file. Legs crossed or folded beneath him so that neither knee nor foot goes through it. Back a little round, shoulders down.
- THE MOTIONS:
  1 sit-table, 5.00 s, loop: he sits and looks at the bowl that stands on the table 0.55 m before the root. Hands lie loosely in his lap. A slow breath in shoulders and back, the head sinks by two degrees and comes back, no more: quite still. It is also seen from behind.
  2 wash, 5.00 s, once: begins and ends with the seat, legs and trunk of 'sit-table'. The bowl is 0.15 m wide and 0.07 m high; build a plain one for your pictures, fixed to the bone gripL while the left hand has it; it does not go into the file. 0.0: the LEFT hand already holds the bowl by its rim, upright, just on the table, 0.50 m before the root. The right hand has a small cloth, which is not seen: flat fingers in the bowl.
    From 0.4 to 2.3 the right hand wipes round inside it, two calm rounds, the wrist leads. 2.3 to 2.7: the right hand goes down onto the table and stays there. 2.7 to 3.5: the left hand lifts the bowl by 0.10 m and turns it over, bottom up, without haste. AT 3.60 the rim is on the table, 0.55 m before the root, 0.10 m to his left; AT 3.70 the hand opens and leaves the bowl; it comes to rest flat on the table beside it at 4.1. FROM 4.1 TO 5.0 NOTHING MOVES but the breath.
    Nobody sees this for its skill. It is a thing somebody has done ten thousand times and now somebody else does it for the first time: careful, plain, no sadness played.
""" + tail
d['size'] = 'The player sees it from the side and from behind at 3 metres, quietly, for five seconds.'
json.dump(d, open(os.path.join(here, 'sw-moves-wash.json'), 'w'), ensure_ascii=False, indent=2)

foe = runpy.run_path(os.path.join(here, 'soulwork-foemoves2.py'), run_name='lib')['foe']
TABLE = """  1 table, 6.00 s, loop: {who} sits on the ground at a very low table and looks at the bowl before it. Table top 0.36 m above the ground, its middle 0.62 m before the root, 0.9 m wide, 0.5 m deep, bowl 0.55 m before the root: build both as plain boxes for your pictures only. {how} Slow breath, once the head sinks a little and comes up again; nothing else.
  THIS IS A LOOP, no blow: there is no HIT and no warning; where the text around speaks of blows it does not count."""
foe('sw-table-keeper', 'the doorkeeper, one of the people', 'sw-keeper', 'The loop closes in place and speed.', TABLE.format(who='the keeper', how='The long coat lies folded under and round it on the ground, nothing goes through the floor. Back straight from habit, hands on the thighs; whatever the figure holds in its other motions rests in its lap.'), 'Seen from the side at 3 to 4 metres.', 'Someone who has stood behind a counter all his life and has been asked to sit down.')
foe('sw-table-measurer', 'the measurer, one of the people', 'sw-measurer', 'The loop closes in place and speed.', TABLE.format(who='the measurer', how='Legs folded to one side, the tape rolled up in the lap, both hands on it and for once quite still.'), 'Seen from the side at 3 to 4 metres.', 'Someone who has stopped counting.')

# Writes the briefs of the blows of the foundry's foes, made on their accepted rigs: python3 soulwork-foundryfoes.py striker ladler miscast trimmer (only those whose models are there).
# Times and steps follow soulwork/content/foes.ts, what must be seen follows soulwork/docs/FOES.md.
import json, os, runpy
here = os.path.dirname(os.path.abspath(__file__))
field = runpy.run_path(os.path.join(here, 'soulwork-fieldfoes.py'))
foe, STAB = field['foe'], field['STAB']
def first(name): return f"All motions begin and end in the first pose of '{name}' unless another beginning or end is given."
CLEAR = ' THE POSE BEFORE A BLOW MUST BE ANOTHER BLACK SHAPE THAN THE STANDING FIGURE, known at once from behind the hero at 6 metres.'

foe('sw-moves-striker', 'the striker, one of a pair', 'sw-striker', first('stands'), """  1 notice, 0.90 s: the head comes up as far as it goes, the eyes go to the hero, down to the floor where he stands: there lies the next piece. The hammer comes off the floor.
  2 first, 2.60 s, HIT 0.80-0.92, STEP 0.8 m forward from 0.54 to 0.80: hammer straight up over the head with both hands, body stretched to its whole length, on the toes, up there by 0.30 and STILL until 0.54; then one step and it falls straight down ahead, head of the hammer on the floor 2.2 m before the root at 0.80, back bent, knees deep, stops dead, the haft jars. Lies till 1.15; back slowly, a breath on the haft.
  3 second, 3.10 s, HIT 1.45-1.57, STEP 0.8 m from 1.19 to 1.45: the same blow, later: the hammer goes up TOGETHER with that of the other one, there by 0.45, and STAYS up, quite still but for the breath, until 1.19 (one hand's breadth higher at 1.0), then falls as in 'first'.
  4 again, 2.55 s, HIT 0.90-1.02, STEP 0.8 m from 0.64 to 0.90: begins in the pose 'first' has at 1.20 s (= 'second' at 1.85): hammer up from the floor in one swing past the right side and over the head, there by 0.42, held until 0.64, falls as in 'first'. Afterwards it leans on the haft, empty, until 2.2.
  5 ring, 3.10 s, HIT 1.30-1.42: BOTH together: the haft is taken at its end, arms stretched up and WIDE over the head, trunk bent far back, legs apart, a great open shape (there by 0.55, held trembling until 1.08), then down before its own feet, 0.9 m ahead, with everything it has, down on one knee; the blow goes out as a ring in the floor. Needs until 2.7 to get up along the haft.
  6 amiss, 2.10 s: begins in the pose 'first' has at 0.85 s: the beat is broken: the other one's hammer has struck it on the back: thrown forward by a step's breadth, hammer lost out of the left hand, stands bent, looks for the first time towards the other one, then at its own hands; takes the haft again at 1.8.
  7 alone, 1.30 s, loop, HIT 0.80-0.92, no step: the other one is dead. It goes on: a tired blow on the place where the other one's hammer used to strike, up by 0.45, down at 0.80, rests half a beat too long, waits for a stroke that does not come. Begins and ends in the pose with the hammer on the floor, haft held low.
  8 hurt, 0.45 s: only the shoulders give way; the hammer stays where it is.
  9 open, 2.20 s, loose end: goes down on both knees, hands let go of the haft, the lead apron stands open like a door to the side, breast free. Ends there.
  10 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast') + """; one hand feels for the haft. Ends there.
  11 rise, 1.00 s, from the last pose of killed up into stands.
  12 die, 2.80 s: lets the hammer head sink onto the floor, once more, quite gently, as one taps to say: done; kneels, falls forward over the stiff apron, lies on its breast, arm along the haft.""",
  'Always two of them at right angles to each other, 1.5 to 11 metres away.', "Craftsmen of a beat that has never been broken. Slow lift, stillness, a fall like a stone. They spend nothing beside the blow: feet planted, no flourish, no anger, eyes on the piece." + CLEAR)

foe('sw-moves-ladler', 'the ladler', 'sw-ladler', "Motions 1, 2, 3 begin FULL in the first pose of 'holds'; those marked EMPTY use the first pose of 'hollow'. Mesh and bone 'lead': level in every frame while the ladle is full, scale 0 when empty.", """  1 notice, 0.90 s: it does not look up: the ladle turns towards the hero and the hood follows the ladle.
  2 pour, 2.70 s, HIT 1.10-1.22: the full ladle is drawn back past the right hip, far behind, and up, trunk wound after it, white lead hangs over the rim in a thick lip (highest at 0.62, held until 0.82), then a long flat swing from behind through below to the front: at 1.10 the bowl lies on the floor 2.4 m ahead, lip down, and what was in it runs on along the floor (made by the game; 'lead' goes to 0 between 1.02 and 1.14). It bends after it, looks along the white, until 1.9; then turns the empty ladle over, lays it on the shoulder: ends in the first pose of 'hollow'.
  3 scoop, 1.90 s, HIT 0.80-0.92, STEP 0.5 m forward from 0.60 to 0.80: someone is close: the bowl is turned over and lifted straight up above the hood (there by 0.32, held until 0.58), and comes down flat with its bottom, 2.0 m before the root, on the floor. Full to full: the lead stays in by itself, it is only a little less.
  4 scoop-empty, 1.90 s, EMPTY, HIT 0.80-0.92, same step: from the shoulder up over the hood and down, lighter, wilder, turns it by a quarter too far.
  5 fill, 1.70 s, from the first pose of 'hollow' to the first pose of 'holds': kneels down at the edge of the pool on one knee, dips the bowl 0.35 m below its own feet's level 0.9 m ahead (0.55), draws it through slowly, waits till the surface is quiet ('lead' appears at 1.0), at 1.30 it is up, level; stands up without spilling.
  6 hurt, 0.45 s: bends OVER the ladle and shields it with its back.
  7 hurt-empty, 0.45 s, EMPTY.
  8 open, 2.20 s, loose end: falls back onto its seat, the long handle across the legs, the bowl tips over on the floor beside it ('lead' to 0 by 0.5), hood back by a hand's breadth, breast free. Ends there.
  9 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast') + """; the bowl scrapes once over the floor, scooping nothing. Ends there.
  10 rise, 1.10 s, from the last pose of killed up into the first pose of 'hollow'.
  11 die, 2.80 s: goes on its knees, sets the ladle down level before it with endless care, bends its hood over it until it touches the rim, looks in, and stays so.""",
  'One of it by its pool, 1.5 to 8 metres away.', "Nothing exists for it but the surface in the ladle. As long as it is full every movement is slow, round, level, like someone who carries a sleeping animal; empty it is hasty, clumsy, ashamed." + CLEAR)

foe('sw-moves-miscast', 'the miscast, a creature of lead things in three forms', 'sw-miscast', "Each motion begins and ends in the first pose of its form: LOW 'crouches', TALL 'towers', LONG 'spreads', unless another beginning or end is given. Limbs may stretch and shorten like in the walks; joints stay closed.", """  1 notice, 0.80 s, LOW: the frame rears up a little and the hollow of the window looks at the hero; bars click into place one after the other.
  2 pounce, 2.20 s, LOW, HIT 0.85-1.10, STEP 3.8 m forward from 0.72 to 1.08: draws itself BACK flat along the floor behind its own hind legs, half as high and half as long as before (there by 0.30, QUITE still until 0.70), then shoots forward, limbs ahead, 1.2 m high, lands on the arms at 1.08, slides, sorts out its bars until 2.0.
  3 snap, 1.20 s, LOW, HIT 0.50-0.62, STEP 0.4 m from 0.36 to 0.50: the front rears up like a lid (held 0.18-0.36), both arms clap together 1.5 m ahead at knee height.
  4 snap-long, 1.20 s, LONG, the same times: both ribs clap together before the frame.
  5 topple, 3.00 s, TALL, HIT 1.25-1.32: both arms straight up, side by side, 4 m high in the air, then it leans BACK, 20 degrees, on its heels (there by 0.70, sways, held until 0.98), and falls forward in one piece like a ladder: flat on the floor at 1.25, tips of the arms 3.3 m before the root, narrow. Lies till 2.0, clatters back up limb by limb.
  6 stamp, 1.90 s, TALL, HIT 0.90-1.02: one leg is drawn up under the frame, high, knee above the window (held 0.40-0.74), arms out for balance; stamps down beside the other; a shiver goes up through all its pieces.
  7 sweep, 2.30 s, LONG, HIT 0.95-1.25: the right rib is wound round BEHIND its back, all the frame turned after it (there by 0.45, held until 0.72), then sweeps level at 0.9 m height from 100 degrees right to 100 degrees left, stretched to 3.9 m, thin, whistling; wraps round itself and unwinds.
  8 lash, 1.70 s, LONG, HIT 0.75-0.90: the left rib is folded upright beside the frame like a shut umbrella (held 0.26-0.54), then lashes straight ahead at breast height, 4.3 m, a line; hangs loose, is reeled in.
  9 hurt-low, 10 hurt-tall, 11 hurt-long, 0.45 s each: one bar is knocked out of line and springs back.
  12 open-low, 13 open-tall, 14 open-long, 2.30 s each: beaten out of its shape: in 0.35 s it FALLS APART: every bar, limb and the spout drops to the floor and lies by itself within 0.9 m round the root, no two alike; the 'seed' lies free and bright between them, 0.25 m above the floor on a bent bar, until 1.55; then the pieces tremble, creep, lean against each other. ALL THREE END IN ONE AND THE SAME HEAP.
  15 form-low, 16 form-tall, 17 form-long, 0.90 s each: from that heap up into the first pose of the form, the seed is lifted in last.
  18 killed, 1.60 s, from the pose open has at 1.0 s: """ + STAB.format('the seed, on the floor') + """; the pieces draw in round the blade once and lie still. Ends there.
  19 rise, 0.90 s, from the last pose of killed into the common heap.
  20 die, 3.00 s, from the common heap: tries once to be the frame, once to be the kettle's lid, gives both up; the pieces lay themselves down side by side, quite neatly, in a row, the seed in the middle; there it stays.""",
  'One of it, 1.3 to 8 metres away.', "Lead that remembers. It has no muscles: it leans, tips, slides, pours itself along; each piece has its own small weight and arrives a moment after the last. In rest never quite still, before a blow absolutely still. Not a beast, not a man, and never funny." + CLEAR, 20000)

foe('sw-moves-trimmer', 'the trimmer', 'sw-trimmer', first('snips'), """  1 notice, 0.50 s: the head jerks round: something sticks out there. Four short snips.
  2 clip, 1.50 s, HIT 0.62-0.72, STEP 1.8 m forward from 0.36 to 0.62: BOTH ARMS FLY OPEN WIDE to the sides, blades spread, a small body with four long points, twice as broad as before (there by 0.18, still until 0.36), then runs in and closes both shears at once 1.6 m ahead at the height of a shield, 1.0 m; hangs on, tugs; springs back.
  3 clip2, 1.70 s, HIT 0.45-0.55, STEP 0.7 m from 0.25 to 0.45: begins in the pose clip has at 0.78 s: arms open once more, not so wide, higher (0.20), and close, crosswise; then it is out of breath: stands with hanging blades, chest going, until 1.5.
  4 snip, 1.80 s, HIT 0.66-0.76, STEP 2.0 m from 0.36 to 0.66: both arms open wide as in clip, but the body turned sideways and low, one shear high, one low (held 0.20-0.38), then darts in under a stretched arm and cuts UPWARDS, right shear 1.8 m ahead from 0.8 to 1.3 m height; runs on two steps on the spot, looks at the blades: nothing; until 1.6.
  5 tidy, 2.60 s: something small has fallen on the floor: down on both knees at 0.25, back to everything else, trims it with tiny quick cuts, blows the dust away, tries whether it is even, puts it before itself, wipes the place with the forearm; up at 2.35.
  6 hurt, 0.35 s: flinches flat, blades together.
  7 open, 2.20 s, loose end: falls back on its seat, legs apart, shears hang open to both sides, breast free, looks at itself: now IT sticks out. Ends there.
  8 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast') + """; both shears close softly on the blade and cannot cut it. Ends there.
  9 rise, 0.80 s, from the last pose of killed up into snips.
  10 die, 2.40 s: falls on its knees, draws in arms, blades, head and feet until nothing sticks out any more, a smooth small bundle, tips over on its side.""",
  'One to three of them, 1.2 to 9 metres away.', "Quick, dry, neat, nervous like a bird; runs, stops dead, runs. Its joints stay close to the body, always; only for a blow everything flies open, and it hates that. Grown up and tired behind all the haste, never childlike, never comic." + CLEAR)

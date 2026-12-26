# Writes the briefs of the foes' motions of the Dropfields, made on their accepted rigs: python3 soulwork-fieldfoes.py shutin catcher ... (only those whose models are there).
# Times and steps follow soulwork/content/foes.ts; what must be seen follows soulwork/docs/FOES.md.
import glob, json, os, runpy, sys
here = os.path.dirname(os.path.abspath(__file__)); games = os.path.join(here, '..', '..')
base = runpy.run_path(os.path.join(here, 'soulwork-foemoves.py'))['brief']
IDLE = "All motions begin and end in the first pose of 'idle' unless another beginning or end is given."
STAB = "a man who stands 1.1 m in front thrusts a sword into {0} from the front at 0.60, holds until 1.05, draws it out"

def foe(name, who, src, first, moves, size, weight, triangles=14000, more=[]):
  if src[3:] not in sys.argv[1:]: return
  base(name, who, src, first, moves, size, weight)
  p = os.path.join(here, name + '.json'); d = json.load(open(p)); at = f'art-tool/models/{src}/'  # the accepted copy; the folder in build/ may be under repair
  d['refs'] = [at + f'out/{src}.glb'] + sorted(at + os.path.basename(f) for f in glob.glob(os.path.join(games, at, '*.py'))) + more
  d['what'] = d['what'].replace('refs/rig.py, refs/moves.py, refs/publish.py,\nrefs/verify.py', 'refs/*.py'); d['triangles'] = triangles
  json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

foe('sw-moves-shutin', 'the shut-in, a wardrobe with somebody in it', 'sw-shutin', IDLE, """  1 notice, 0.90 s, from the first pose of 'wait': the gap closes with a snap; a moment of nothing; then the case is heaved up, legs come out below, and the door opens again by three fingers. Ends in idle.
  2 gulp, 2.60 s, HIT 1.15-1.32, STEP 0.6 m forward from 0.95 to 1.15: both doors swing wide open by 0.35 and stay so (held till 1.05): a black hole with a pale figure deep in it, which looks at one kindly and does nothing yet; then it shoots forward out of the hanging clothes down to the hips, both long arms wide, and closes them 2.3 m before the root at breast height, draws back what it has caught.
    The doors stay open until 2.30, the person hangs out of them tired; at 2.6 they are closed.
  3 gulp-hold, 1.10 s: from the pose gulp has at 1.32 s: it has caught somebody: arms with the prey before the open case, rocks it twice gently, lets go. Ends in the pose gulp has at 2.30 s.
  4 slam, 1.50 s, HIT 0.62-0.78: only its RIGHT door opens and is drawn far back to the side like a hand before a slap (held 0.25-0.52), then it flaps round flat across the front, 2.2 m far because the whole case turns into it; stands open till 1.35.
  5 tip, 3.10 s, HIT 1.30-1.42, STEP 1.5 m from 1.05 to 1.35: the whole case leans BACK on its heels, 25 degrees, toes in the air (held 0.6-1.0), then falls forward like a plank, flat on its face at 1.35: the upper edge strikes 2.4 m before the root. Doors spring open below it; two arms press it up like a man doing a push-up, twice in vain, up at 3.1.
  6 fall, 4.00 s, HIT 0.65-0.75: struck from BEHIND: it staggers on its toes, arms come out and grope for something to hold, falls flat on its front at 0.70 without any step; lies there helpless, bare back board up, legs kick in the air, till 3.0; rolls half over an edge, up at 4.0.
  7 whirl, 1.90 s, HIT 0.75-1.00: somebody is behind it: both doors open to the half, case wound to the left (held 0.35-0.68), then one full turn to the right with both doors flying out straight; turns a little too far, comes to rest.
  8 hurt, 0.50 s: struck on the doors: the case rocks, clothes sway in the gap.
  9 open, 2.20 s, loose end: out of balance: sits down with a bump on the plinth, legs apart, both doors fall open, the person inside sinks forward, breast free, looks up. Ends there.
  10 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast of the person inside') + """; the person folds itself up, sinks back into the clothes. Ends there.
  11 rise, 1.10 s, from the last pose of killed up into idle.
  12 die, 3.00 s: the arms take hold of both doors from inside and close them, quite carefully, the last gap too; then the legs give way, the case sits down, leans to one side and stands still, a wardrobe again.""",
  'One of it, 1.5 to 10 metres away, mostly from the front.', "The case is a stiff heavy wooden box: it never bends, it tilts over its edges, bumps, rocks and settles. The person in it is soft, slow and shy. The difference between both is what makes it alive. It means no harm: it wants to have somebody in there with it.")

foe('sw-moves-catcher', 'the catcher', 'sw-catcher', IDLE + " It never sees: in every motion except 'missed', 'crush', 'open', 'killed' and 'die' the face stays to the sky.", """  1 notice, 0.90 s: stops, one ear to the front, the palms turn there first, then the body.
  2 listen, 2.4 s, loop: stands quite still, one hand raised, turns the palm slowly from left to right like an ear.
  3 catch, 2.00 s, HIT 1.00-1.22, STEP 3.6 m forward from 0.82 to 1.18: both arms open wide, as wide as they go, palms ahead, knees bend (held still 0.40-0.78: a great open cross), then a long flat leap forward, both arms close before the breast 1.9 m before the root at the height of a man's breast; lands on one knee, arms shut.
  4 missed, 3.00 s: begins in the pose catch has at 1.25 s: arms shut round nothing. It waits a moment. Opens them a little. The head comes forward, for the first time, down, it looks into its empty palms, turns them over once (0.6-2.3), the shoulders sink; then the face goes slowly back up to the sky and it stands up.
  5 crush, 1.90 s: begins in the pose catch has at 1.25 s: it holds somebody: presses them tight, cheek down on their head, rocks once to each side (squeeze at 0.90), then the arms get tired and open, it steps back.
  6 sweep, 1.70 s, HIT 0.72-0.98: the right arm is wound far round behind its own back, trunk turned away (held 0.30-0.62), then the arm flies round level at breast height from 110 degrees right to 110 degrees left, hand open, 2.6 m far; the arm wraps round its own body at the end and has to be unwound.
  7 hurt, 0.50 s: struck without knowing from where: arms jerk up to protect not itself but what it might be holding.
  8 open, 2.20 s, loose end: falls on both knees, arms hang with the palms up on the floor, face to the sky, throat and breast free. Ends there.
  9 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast') + """; the arms come up once and close softly round the air, sink. Ends there.
  10 rise, 1.00 s, from the last pose of killed up into idle.
  11 die, 2.80 s: goes down on its knees and then on its back, slowly, so that nothing it carries is hurt; lies with the face to the sky, both palms open on its breast, waiting.""",
  'One to three of them, 1.5 to 10 metres away, also seen from above.', "Someone who is ready, always: weight on the balls of the feet, arms open, tender and in a terrible hurry. Every blow is an embrace that comes too hard. Long arms arrive late and swing on.")

foe('sw-moves-rummager', 'the rummager', 'sw-rummager', IDLE, """  1 notice, 0.60 s: the head comes up with a jerk, looks PAST the one who comes, snatches the bundle closer.
  2 throw, 1.50 s, HIT 0.85-0.95: its back to the player: bends, picks something up with both hands (0.30), holds it to its eyes (0.45-0.62), no, and throws it over its own head backwards without looking: hands let go at 0.62 high above the head, moving back; digs on at once. (The thing is made by the game.)
  3 run, 0.50 s, loop, two steps at 5.0 m/s: flees with the bundle, one hand behind on its knot.
  4 swing, 1.60 s, HIT 0.62-0.84: takes the bundle off the shoulder by its knot with both hands, winds round with it (held 0.28-0.55, bundle low behind the hip), then swings it once all round itself level at hip height, 1.7 m far, is carried round by it, sits down for a moment, shoulders it again.
  5 swing2, 2.20 s, HIT 0.85-1.12: the same with a bundle in which there is lead: it can hardly be lifted, drags along the floor in the wind up (held 0.45-0.78), then flies wide, 2.2 m, and pulls the little one off its feet so that it lies on the belly behind it until 1.7.
  6 heavy, 1.10 s, loop, two steps at 1.7 m/s: carries a bundle full of lead: bent to the floor, knees shaking, bundle low on the hips.
  7 scatter, 3.00 s: struck; the bundle has burst at 0.0 (the game hides 'bundle', shows 'rags'): it throws up its hands, drops on its seat at 0.35, legs apart, and sorts: this to the left, that to the right, holds one up, no; at 2.6 it ties the sheet together again and gets up.
  8 hurt, 0.40 s: a hop and a jerk, both hands to the bundle.
  9 open, 2.20 s, loose end: falls on its back onto the bundle like a beetle, arms and legs up, tired. Ends there.
  10 killed, 1.60 s, from the last pose of open: """ + STAB.format('the breast, slanting downwards,') + """; Ends lying.
  11 rise, 0.80 s, from the last pose of killed up into idle.
  12 die, 2.20 s: gets smaller and smaller over its bundle, puts both arms round it, lays the head on it as on a pillow, still.""",
  'Three to five of them at once, 2 to 10 metres away, mostly from behind.', "Quick, busy, absent-minded, like a bird on the ground: jerks and pauses, never smooth. It is not angry with anybody, it is only looking. The bundle is heavier than itself and always half a beat late.")

foe('sw-moves-household', 'the Household in its first shape, a house on six legs', 'sw-household', IDLE, """  1 notice, 2.0 s, from the first pose of 'count': the lamp curtains are drawn aside together, the house lifts itself on its legs, front first, shakes dust off the roof, the door turns to the front. Ends in idle.
  2 lurch, 3.10 s, HIT 1.25-1.60, STEP 5 m forward from 1.05 to 1.60: rears back and to one side until it nearly falls, front legs off the floor (held 0.55-1.0), then it topples forward and runs after itself, sill low like a ram 0.6 m above the floor, stops with all legs braced at 1.7, roof and pipe swing on; needs until 3.1 to stand up straight.
  3 kick, 1.80 s, HIT 0.90-1.05: the whole house leans over to its LEFT, the three right legs are drawn up under it (held 0.40-0.82), then they come down together, stamping wide out, 3.4 m from the middle.
  4 kick2, 2.20 s, HIT 0.80-0.95: begins in the pose kick has at 1.10 s: leans over to its RIGHT, left legs drawn up (held 0.30-0.74, a little longer than one expects), stamps; sways to and fro until 2.2.
  5 grab, 2.80 s, HIT 1.30-1.46: the front sinks down, the door opens wide with a jerk at 0.45, dark inside, nothing (held 0.6-1.2); then four long arms shoot out together, 4.4 m before the root, hands close at the height of a man's breast; the arms are slowly drawn in, one after the other, till 2.5; the door closes.
  6 grab-hold, 1.20 s: from the pose grab has at 1.46 s: they have somebody: draw them to the sill, pat them, push them out again. Ends in the pose grab has at 2.5 s.
  7 sit, 3.70 s, HIT 1.50-1.64: stands up as high as its legs go, floor 2.4 m above the ground, everything drawn in (held 0.8-1.4), then all legs give way at once and the house comes down flat; shingles jump, walls bulge; it sits, legs flat out to all sides, until 3.0, gathers them, up.
  8 catch, 2.0 s: turns its back to the player: runs a step and holds the open roof up like a lap; something falls in at 0.40; it sinks under it, is pleased, shakes it into its place.
  9 hurt, 0.60 s: doors and shingles rattle through once from the struck side to the other.
  10 open, 2.60 s, loose end: a leg is gone: the front caves in, the sill lies ON THE FLOOR, the door falls open towards the player, inside the edge of a table; tries once to lift itself, no. Ends there.
  11 killed, 1.60 s, from the last pose of open: the man stands 1.1 m before the sill and thrusts in at the open door at 0.60, holds till 1.05; the whole house shudders from front to back. Ends in the last pose of open.
  12 rise, 1.40 s, from the last pose of open up into idle.
  13 limp1, 2.0 s, loop at 1.9 m/s, WITHOUT legF1; 14 limp2, 2.0 s, loop at 1.9 m/s, WITHOUT legF1 and legF2: the front hangs low and knocks on the floor at every second step.
  15 limp1-idle, 4.0 s, loop; 16 limp2-idle, 4.0 s, loop: standing in the same states, crooked, trying to look straight.
  17 collapse, 3.80 s: from the last pose of open: everything rattles faster and faster until 0.8, then stands still for a moment; the roof slides off backwards (1.0-1.6), the four walls open outwards like a flower and lie flat on the floor at 2.2 (the dust settles), the legs lie flat under the floor boards; what remains is a floor of boards at 0.12 m height with nothing on it (the table and the people are set there by the game from 1.6 on). Ends so.""",
  'One of it, 6 m wide, 2 to 15 metres away, from the front and a little from below.', "A house is stiff: it does not bend, it tilts, rattles, creaks at its seams, and everything loose in it (shingles, curtains, pipe, door) arrives later. Six legs carry it like a tray of full cups. It is a family that means well and is clumsy with its own size.")

RING = ' Each of these exists for n = 6, 5, 4 and 3 people, named with the number in front (6-ring, 5-ring ...); same length and times for every n; the knots of neighbours meet within 10 mm in every frame unless it is said that a hand is let go. Where people do something one after the other, person k (0 to n-1, counted to their own left) has a clip of his own: then the name ends with -k (6-count2-0 ... 6-count2-5).'
foe('sw-moves-kin', 'the family, the Household in its second shape: ONE person of a ring', 'sw-kin', "All motions of the ring begin and end in the first pose of 'n-idle' unless another beginning or end is given." + RING, """  1 n-ring, 2.20 s, HIT 0.95-1.60: all pull together: lean in backwards over the table, knots drawn close to the hips (held 0.45-0.85), then the whole ring is flung round to their own left (the GAME turns the ring once by 370 degrees during HIT; in the file only the pose): bodies lean far out, 40 degrees, carried by their hands, the outer shoulder ahead, feet run sideways as fast as they can, skirts and coats fly; stumble to a stop till 2.2.
  2 n-ringback, 2.30 s, HIT 0.80-1.35: begins in the pose n-ring has at 1.65 s; the same the other way round, wound up shorter.
  3 n-close, 2.70 s, HIT 1.15-1.30: all straighten up tall, breasts out, faces up, knots lifted to the shoulders (held 0.30-0.60), run (the game moves the ring by 4 m from 0.60 to 1.10), then all bend over outwards at once, knots high and down to the front, heads down; hang there out of breath till 2.3.
  4 n-count2-k, 4.60 s, HIT 3.00-3.16: they stand still. Person k stamps the right foot on the boards at 0.35 + k times 0.35 s, knee high before, and nods; the others only turn their eyes there. With fewer than six people the count still has six beats: beats without a person stay silent. Then nobody moves for 0.9 s: it is the turn of the one who is missing. At 3.0 all reach out together to the front with both knots, as far as arms and bodies go, mouths open, and hang so; slowly back until 4.6.
  5 n-relink, 2.00 s: a hand has just been broken off: all stagger outwards, arms high; the two at the gap (they have clips of their own, n-relink-R for the one whose right hand is free, n-relink-L for the one whose left hand is free) look at the empty end, search, and find each other at 1.2; all pull tight.
  6 hurt, 0.50 s, once for every n: the wave of a blow goes through the shoulders.
  7 fling-lead, 1.90 s, HIT 0.80-1.02, fling-link and fling-hold: for the blow in which one side lets go and the outermost person is whipped across the front: lead is that person, 0.55 to 0.75 drawn back low to its right, then flying forward, body level, held by one hand only, free arm ahead; link, the next one, is stretched as a rope between; hold, the third, stands with both feet braced. Describe in notes.md where the game has to put them at 0, 0.55, 0.80, 0.91, 1.02, 1.5 and 1.9 s (their places in metres before the middle of the ring).
  8 n-open, 2.20 s, loose end: all have fallen on their knees, hand in hand, heads down, breathing. n-killed, 1.60 s, from there: one is thrust through from the front at 0.60 until 1.05; all feel it. n-rise, 1.20 s: up into n-idle.
  9 3-die, 4.0 s: the last three: they let go of each other at last, one hand after the other, astonished; each looks at its own two hands; sits down on the floor beside a chair, and lays the head on its arms as people fall asleep at a table. The knots stay with them.""",
  'Six to three at once, 1.5 to 8 metres away, mostly from the front, always from outside the ring.', "They are never one alone: a pull that begins in one hand goes through all of them. Heavy at the hands, light at the feet, like a round dance that has got out of control. Loving, stubborn, tired.", 1500, ['art-tool/models/sw-kin/out/sw-table.glb'])

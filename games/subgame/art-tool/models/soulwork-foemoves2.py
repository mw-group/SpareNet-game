# Writes the briefs of the motions of the tethered one and the hook arm, made on their accepted rigs. Run it once those models are there.
# Times and steps follow soulwork/content/foes.ts; what must be seen follows soulwork/docs/FOES.md.
import glob, json, os, runpy
here = os.path.dirname(os.path.abspath(__file__)); games = os.path.join(here, '..', '..')
brief = runpy.run_path(os.path.join(here, 'soulwork-foemoves.py'))['brief']

def foe(name, who, src, first, moves, size, weight):
  brief(name, who, src, first, moves, size, weight)
  p = os.path.join(here, name + '.json'); d = json.load(open(p)); at = f'art-tool/build/codex-model/{src}/'
  d['refs'] = [at + f'out/{src}.glb'] + sorted(at + os.path.basename(f) for f in glob.glob(os.path.join(games, at, '*.py')))
  d['what'] = d['what'].replace('refs/rig.py, refs/moves.py, refs/publish.py,\nrefs/verify.py', 'refs/*.py')
  json.dump(d, open(p, 'w'), ensure_ascii=False, indent=2)

foe('sw-moves-tethered', 'the tethered one', 'sw-tethered', "All motions begin and end in the first pose of 'idle' (stone on the floor under the figure, at the root) unless another beginning or end is given. The file holds the real heights; the game lifts nothing. The stone is the only thing with weight, the body only follows it through the cord. A stone that lies on the floor lies still, apart from the game's travel.", """  1 stonefall, 3.00 s, HIT 1.00-1.12, STEP 3.2 m forward from 0.62 to 1.00: with both arms going up the body rises fast, the stone is swung up behind the back; from 0.50 to 0.80 it HANGS there: body bent back like a bow 1.4 m higher than at rest, the black stone high behind the head; then stone first down: at 1.0 the stone strikes the floor 1.35 m in front of the root, the cord
    pulls the body after it, stretched out level, face down, at knee to hip height of a man: helpless, jerked straight, arms still forward. The stone lies there until 2.4 while the body flutters low behind it and tries to rise; from 2.4 to 3.0 the feet haul the stone back over the floor to the root and the body goes up into idle.
  2 ropewhirl, 1.50 s, HIT 0.50-0.75: begins in the pose stonefall has at 1.35 s (stone lies in front, body low). The stone is snatched in close behind the body, trunk twisted far away (held 0.20-0.40), then body and stone fly ONCE round the root in a full level turn to the left between 0.45 and 0.78, stone at the height of a man's hip, 2.3 m from the root at its farthest, body leaning out the other way; the stone drops at the root, body swings out, idle.
  3 hurt, 0.60 s: struck in the air: blown back and to the side like a curtain, the cord snaps tight, swings forward again.
  4 open, 2.20 s, loose end: the balance is gone: the body sinks, folds backwards over the stone, hangs with limp arms, breast up and open at a height of 0.9 m, breathing in small jerks. Ends there.
  5 killed, 1.60 s, from the last pose of open: a man who stands 1.1 m in front thrusts a sword into the breast from the front at 0.60, holds until 1.05, draws it out; the body quakes and sinks to the floor beside the stone. Ends lying there, light, nearly without touching the floor.
  6 rise, 1.00 s, from the last pose of killed up into idle.
  7 die, 3.00 s: the cord loosens itself at the ankles (it falls down along the stone), the stone stays where it is, the body is NOT laid down: it goes up, slowly first, arms opening, face up, turning a little, 7 m above the floor at 3.0. Quiet, almost relieved.
  8 notice, 0.90 s: the head lifts, the closed face turns to the front as if it heard something, both hands reach out, the cord tightens with a small jerk.""",
  'One or two of them, 1.5 to 12 metres away, mostly from the front.', "The body weighs nothing: it starts late, drifts on, is blown about, never stands. The stone weighs everything: it falls fast, stops dead, and jerks the body after it. Every blow tells this difference. Eerie and sad, not wild.")

foe('sw-moves-hookarm', 'the hook arm', 'sw-hookarm', "All motions begin and end in the first pose of 'idle' unless another beginning or end is given.", """  1 cast, 2.20 s, HIT 0.95-1.20: he turns side on, the long arm goes up and out to HIS right, straight, slanting high above the head, the white hook stands still against the sky (held 0.40-0.82), the left arm stretched straight ahead, one finger pointing at the enemy: "next". At 0.90 the arm whips over and forward, and the hook FLIES out of the sleeve in one straight level line at breast height
    (bone hook moves away, bone cord is stretched after it): 1.6 m in front of the root at 0.95, 7.4 m at 1.18, at once back: 2.5 m at 1.32, in the sleeve at 1.45. Then he winds the arm in with trouble, the cord twitches, he sets the shoulder right, long and helpless.
  2 reap, 1.70 s, HIT 0.62-0.78: begins in the pose cast has at 1.45 s: something has been hooked and lies before him. The arm goes straight up over the head, trunk stretched, point down (held 0.25-0.55), then the hook comes down like a scythe onto the place 1.7 m in front, the trunk bends after it; the point sticks, he tears it loose.
  3 rake, 1.00 s, HIT 0.55-0.70, STEP 0.9 m forward from 0.30 to 0.55: the long arm stretched out level to HIS right and back, trunk wound up (held 0.22-0.45), then a wide level pull from his right to his left at breast height, two short steps.
  4 rake2, 1.50 s, HIT 0.42-0.58, STEP 0.6 m from 0.20 to 0.42: begins in the pose rake has at 0.72 s; the arm goes on a little further to the left, hangs there (held 0.14-0.34), and comes back from left to right; then the weight of the hook turns him half round, he must catch himself.
  5 hurt, 0.60 s: struck; cap and shade jerk aside, the hook swings, he straightens the apron.
  6 open, 2.20 s, loose end: his own hook has pulled him off his feet: falls forward onto one knee, the long arm lies stretched on the floor before him, breast open to the front, head up. Ends there.
  7 killed, 1.60 s, from the last pose of open: a man who stands 1.1 m in front thrusts a sword into the breast at 0.60, holds until 1.05, draws it out; he sinks onto both knees and the left hand. Ends there.
  8 rise, 1.10 s, from the last pose of killed up into idle.
  9 die, 2.60 s: sinks onto the knees, tries once to lay the long arm in order beside him as if it were a tool that has to be handed back, tips over to the side and lies still.
  10 notice, 0.90 s: the chin goes up, the finger of the left hand points: you. The hook is lifted from the floor before the chest.""",
  'One of him, 2 to 12 metres away, mostly from the front, often behind others.', "A stiff, punctual official with one arm that is too long and too heavy: the body moves little and exactly, the arm swings after it and pulls it out of balance at the end. Dry and cold, never wild.")

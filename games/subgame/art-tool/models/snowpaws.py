# Writes the briefs of the snowball fight (owner, 12-29 01:05: Codex makes the material of a new game: eight players online, four to a team, twelve
# small animals, funny motions, an open snow field in warm colours). Only made and kept. Order: sp-cat, sp-moves, then the other animals.
import json, os
here = os.path.dirname(os.path.abspath(__file__))
def put(name, **b): json.dump(dict(game='snowpaws', **b), open(os.path.join(here, name + '.json'), 'w'), indent=2, ensure_ascii=False)

STYLE = ('A cheerful snowball fight between small animals on a sunny winter afternoon, two teams of four. Everything is round, soft and toy-like, as if sewn and knitted by hand '
         'and brought to life: plush fur, chunky wool, thick snow. Colours are rich and WARM: honey sunlight, peach and rose light on the snow, lilac and soft blue shade, tomato red, '
         'mustard, teal and pumpkin as accents. Never cold grey, never plain white: painted snow always carries warm light and coloured shade, sparkle and small soft dents. ')
ANIMAL = ('Upright on two legs, 1.2 m to the top of the skull (ears, horns and mane go beyond it), about two and a half heads tall: a very large head, short thick arms with mitten paws of a thumb and three stubby '
          'fingers, a round belly, short legs with big feet. Large lively eyes, brows that can be read from afar, a mouth. No whole suit of clothes: fur, and one or two winter things of its own. ')
TEAM = ('The scarf and the bobble of its hat or ear band (what shows the team) are one separate mesh object named team with a material named team, painted in nearly white wool with light grey folds only, because the game '
        'multiplies it by the colour of the team. ')
CAST = dict(
 cat='A cat: cream fur with ginger patches, sly half-closed eyes, a crooked smile, a knitted ear band.',
 lion='A lion: honey fur and a huge fluffy mane that is much too big for him, he thinks he is a king; tiny ear muffs lost in the mane.',
 tiger='A tiger: orange with bold brown stripes, thick white cheeks, a proud chest and a very small knitted hat on a very big head.',
 bear='A bear: chocolate brown, the widest of all, sleepy small eyes, an enormous belly, a patched waistcoat that no longer closes.',
 rabbit='A rabbit: soft white and rose fur, very long ears of which one hangs down, two big front teeth, puffy cheeks, a hot-tempered look, a quilted vest.',
 dog='A dog: tan and white, one ear up and one down, tongue out at the corner, eager round eyes, a bell-less collar and leg warmers.',
 fox='A fox: rust red, white bib, narrow clever eyes, a tail almost as big as itself, a small green cape.',
 cow='A cow: white with dark brown patches, broad pink muzzle, short rounded horns with knitted caps on their tips, a calm absent look.',
 mouse='A mouse: grey-lilac, enormous round ears, tiny body, thin tail, an oversized jumper whose sleeves are rolled into thick cuffs.',
 monkey='A monkey: warm brown with a peach face, ears that stick out, a wide grin, a long curled tail, a striped jumper.',
 pig='A pig: peach pink, round snout, floppy ears, curly tail, rosy cheeks, a short puffer jacket like a pillow.',
 horse='A horse: chestnut, long funny face with big nostrils and big teeth, a fringe over one eye, a mane and tail like brushed wool, a checked blanket round the shoulders.')
line = ' '.join(f'{i + 1}. {t}' for i, t in enumerate(CAST.values()))
SEEN = 'Seen from behind and above at 5 to 7 metres in play, eight at once; from the front at 2 metres when chosen and when a round is won or lost: face, hands and the whole silhouette must be funny and lovable.'

put('sp-cat', what=STYLE + CAST['cat'] + ' ' + ANIMAL + TEAM + 'It is the first of twelve and sets hand, proportions and skeleton for all. BEFORE modelling paint ONE line-up of all twelve side by side with the '
    'built-in image tool, same scale and same hand, each told apart by its silhouette alone, and save it as out/lineup.png: later runs work after it. The twelve: ' + line + ' All designs are original; no resemblance to animals of known films, games or books.',
    size=SEEN, thin='15 mm', gap='6 mm', triangles=5500, refs=[],
    keep='''- A skeleton that ALL TWELVE animals will share, so make it general and clean, at most 44 bones, in a relaxed A-pose, names exactly:
  root, hips, spine, chest, neck, head, jaw, brow.L, brow.R, lid.L, lid.R, ear1.L, ear2.L, ear1.R, ear2.R, shoulder.L, arm1.L, arm2.L, hand.L, fingers.L, thumb.L (and .R),
  leg1.L, leg2.L, foot.L, toe.L (and .R), tail1, tail2, tail3, mouth.L, mouth.R (corners of the mouth: grin and pout), tongue, and hold.R: a bone in the right palm where a snowball of 16 cm sits.
  The jaw opens the mouth (model the inside of the mouth), the lids close the eyes, the brows move up and down. At most 4 weights per corner, smooth at every joint.
- Mesh objects: body, team. No motions yet except one action named idle, 2 s, a round loop: breathing, a blink, the tail swings slowly.''',
    sheet=', the closed eyes and the open mouth, and the line-up below')

put('sp-moves', what=STYLE + 'The MOTIONS of all twelve animals, made on the first of them. refs/sp-cat.glb is the finished figure with its skeleton: import it, keep mesh, texture, bone names and rest pose exactly, and animate it. '
    'You are now a lead animator of slapstick cartoons: strong key poses with a clear line, big wind-ups, stretch in the pose (by bones turning and moving; scale of bones only between 0.8 and 1.25), late ears, tail and belly, a held pose so that the joke can be read, faces that act (brows, lids, jaw). '
    'Physical comedy, never painful: nobody is hurt. Everything must be readable from 7 metres behind and above.',
    size=SEEN, thin='15 mm', gap='6 mm', triangles=5500, refs=['art-tool/build/codex-model/sp-cat/out/sp-cat.glb', 'art-tool/build/codex-model/sp-cat/out/sheet.png'],
    keep='''- The model stays as it is; deliver it with these actions, sampled at 30 a second, root on the spot (the game moves it), feet that do not slide or sink, loops that close exactly:
  idle (loop, 2.4 s, stamps its cold feet and rubs its paws) / walk (loop, 0.8 s, wading with high knees) / run (loop, 0.5 s, belly swings, arms row) /
  knead (1.2 s: bends down, digs up snow with both paws like a dog, pats it round, licks its lips, ends with the ball in the right hand) / carry (loop, 2 s, standing with the ball behind the back, whistling innocently) / carry-run (loop, 0.5 s) /
  aim (loop, 1 s: one eye shut, tongue out, arm far back) / throw (0.7 s: windmill of the arm, the ball leaves at exactly 0.30 s, the swing turns it once round itself) / throw-big (1.3 s: a ball larger than its head lifted with both paws, wobbles, leaves at 0.80 s, it falls on its nose behind it) /
  hit (0.5 s: snow in the face, shakes it off) / fall-back (1.1 s: feet fly up, lands on its bottom and then flat, arms and legs spread as a star, ends lying) / fall-front (1.1 s: face into the snow, bottom in the air, ends so) / up (1.0 s, from the end of fall-back) / up-front (1.0 s, from the end of fall-front) /
  dizzy (loop, 2 s: staggers on crossed legs, head circles slowly, eyes half shut, tongue out) / dodge (0.6 s, a roll like a ball to the front) / slide (loop, 1 s, on its belly down a slope, arms out like a bird) /
  glad (loop, 2.4 s: silly dance with swinging hips, then a jump with a turn) / glad-2 (loop, 2 s: beats its chest and coughs) / sad (loop, 2.8 s: shoulders drop, sinks to its knees, beats the snow slowly with one paw) / sad-2 (loop, 2.6 s: stands with hanging ears, kicks a lump of snow, wipes its nose).
- No fast trembling anywhere: it tires the eyes. Big clear swings instead.
- The file is named sp-moves.glb. In notes.md: a table of all actions with length, whether it loops, and the moment the ball leaves the hand; largest foot slip in cm; compare bones and rest pose with the reference by reading both files.''',
    sheet=', and below it four moments of EVERY motion in a row with its name')

for a, t in CAST.items():
    if a == 'cat': continue
    put('sp-' + a, what=STYLE + t + ' ' + ANIMAL + TEAM + 'refs/lineup.png shows all twelve; make this one after it. refs/sheet.png shows the finished first one, the cat: same hand, same finish, same kind of proportions, but told apart at a glance by silhouette alone. The design is original; no resemblance to animals of known films, games or books.',
        size=SEEN, thin='15 mm', gap='6 mm', triangles=5500,
        refs=['art-tool/build/codex-model/sp-moves/out/sp-moves.glb', 'art-tool/build/codex-model/sp-cat/out/lineup.png', 'art-tool/build/codex-model/sp-moves/out/sheet.png'],
        keep='''- refs/sp-moves.glb holds the shared skeleton and all motions. Import it, remove its meshes, KEEP names and rest pose of all bones and all actions exactly, and bind the new meshes (body, team) to it. The face really uses jaw, lids, brows, mouth.L, mouth.R and tongue: grin, pout and scream must read as clearly as on the reference. Joints sit where the bones are; width of belly, head, ears, muzzle,
  mane, horns and tail are free and carry the character. Unused ear or tail bones may stay without weights. At most 4 weights per corner, smooth at every joint. Look at the figure in ALL motions: nothing tears, collapses or goes deeper than 2 cm into itself (a big belly or mane: shape it so that arms pass).
- Export all actions, sampled; compare names and lengths of actions and names of bones with the reference by reading both files, result into notes.md.''',
        sheet=', and below it eight moments of its motions: knead, throw, fall-back, fall-front, dizzy, run, glad, sad')

FIELD = 'The field is an open meadow of 40 by 28 m in a snowy valley, late afternoon sun from the front left. '
put('sp-field', what=STYLE + FIELD + 'THE GROUND of the field: one thick blanket of snow with slopes that matter in play: a broad soft hill of 2.2 m in the middle, a hollow of 0.8 m on each side of it, a raised bank of 1.4 m with a ramp at each short end (the bases of the two teams), '
    'a frozen pond of 7 m near one long side at the lowest place, trodden paths with small paw prints, a rounded rim of snow 1 m high all round. Fair: the two halves are turned images of each other (180 degrees), except for the pond and the painting. No slope that is walked on is steeper than 28 degrees.',
    size='Seen from 2 to 7 metres above the ground for the whole game, it fills half of the screen: the painted snow must have material and small forms everywhere, no blank or blurred parts.', thin='5 cm', gap='3 cm', triangles=9000, refs=[],
    keep='''- EXCEPTION to the one texture: the ground is one surface cut into four quarters along x = 0 and y = 0, four mesh objects ground-a, ground-b, ground-c, ground-d, each with its own material and its own texture of 1024 x 1024; the cuts have the same corners on both sides and the painting runs through without a seam.
- The ice of the pond is a fifth object named ice (its place in the snow is open below it). The ground has no underside and nothing stands on it.
- Also deliver out/heights.json: { step: 0.5, x0, z0, rows } with the height of the ground every 0.5 m, in the axes of the exported file (y up).''',
    sheet=', the whole from above, and three views from the eye of a player')

def family(name, what, size, models, **more): put(name, what=STYLE + FIELD + what, size=size, thin=more.get('thin', '2 cm'), gap='1 cm', triangles=0, refs=[], models=[dict(name=n, triangles=t, what=w) for n, t, w in models],
    keep='- There are no reference files for this set: the measures given for each model count. The underside that stands in the snow is open and goes 10 cm below the ground, with a small painted collar of snow where it leaves it.')
COVER = 'Seen at 2 to 20 metres, many times on the field; close to the camera when a player hides behind it.'
family('sp-cover', 'THINGS TO HIDE BEHIND. Clear simple outlines: from afar one sees at once whether one can look over it (0.8 m high) or not (1.5 m).', COVER, [
 ('wall-low', 700, 'Low wall of hand-pressed snow bricks, 2.4 m wide, 0.8 high, 0.5 deep, rounded, two bricks gone at the top.'),
 ('wall-high', 900, 'High wall of the same bricks, 2.4 m wide, 1.5 high, 0.5 deep, with one round loophole.'),
 ('wall-corner', 800, 'Corner of the low wall, both legs 1.5 m, 0.8 high.'),
 ('wall-broken', 500, 'The low wall after many hits: slumped heap, same width, 0.4 high.'),
 ('snowman', 1400, 'Fat snowman 1.6 m high, 1.1 wide, carrot nose askew, a bucket as hat, twig arms, offended face.'),
 ('hay', 500, 'Round bale of golden hay with a thick cap of snow, 1.2 m high, 1.3 wide.'),
 ('logs', 900, 'Stack of cut logs with warm yellow cut faces and snow on top, 2 m wide, 0.8 high, 0.8 deep.'),
 ('crates', 700, 'Two wooden fruit crates and a half barrel full of oranges, 1.4 m wide, 0.8 high.')])
family('sp-trees', 'TREES AND PLANTS round the field and some on it.', 'Seen at 4 to 40 metres, up to sixty at once: strong silhouettes, few triangles.', [
 ('fir-tall', 700, 'Tall fir, 6 m high, 2.8 wide: big soft tiers with thick snow, warm green below.'), ('fir-round', 500, 'Small plump fir, 2.6 m high, 1.8 wide.'),
 ('fir-lights', 900, 'Fir of 4.5 m hung with warm round lamps and ribbons.'), ('fir-far', 60, 'Very simple fir for the distance, 6 m high, 2.8 wide.'),
 ('birch', 700, 'Birch, 5 m high, cream bark, a few orange leaves left, snow in the forks.'), ('berries', 400, 'Bush with red berries and snow, 1 m high, 1.3 wide.'),
 ('stump', 350, 'Tree stump with a snow cushion, 0.5 m high, 0.8 wide.'), ('rock', 350, 'Round boulder with a snow cap, 1 m high, 1.6 wide.')], thin='3 cm')
family('sp-village', 'THE EDGE OF THE FIELD: a small winter fair that makes the place feel warm. No chimneys.', 'Seen at 8 to 30 metres behind the field, never entered.', [
 ('hut', 2200, 'Small wooden house with a deep roof under thick snow, round door, windows glowing honey yellow, 5 m wide, 4 deep, 4.5 high.'),
 ('hut-tall', 2200, 'Narrow house of two floors in tomato red wood with a balcony, glowing windows, 4 m wide, 4 deep, 6.5 high.'),
 ('stall', 1600, 'Stall for hot cocoa with a striped awning in mustard and cream, steaming kettle, cups on the board, 2.6 m wide, 2 deep, 2.6 high.'),
 ('fence', 300, 'Piece of a low wooden fence with snow, 2.5 m long, 0.8 high, that joins its like at both ends.'),
 ('bridge', 900, 'Small arched wooden footbridge with snow, 4 m long, 1.6 wide, 1 high.')], thin='3 cm')
family('sp-camp', 'THE BASES of the two teams and the lamps. What shows the team is a separate mesh object named team with a material team in nearly white cloth, because the game multiplies it by the colour of the team.', COVER, [
 ('flag', 500, 'Flag pole of a ski with a big soft flag with a paw print, 2.8 m high; the cloth is the object team.'), ('arch', 1000, 'Arch of snow and fir twigs as entrance, 3 m wide inside, 3 high, with a cloth banner (object team).'),
 ('lamp', 500, 'Lamp post of wood, 2.4 m high, round honey-coloured lamp, a wreath.'), ('bench', 450, 'Bench with a knitted blanket and snow, 1.6 m wide.'),
 ('fire', 600, 'Ring of stones with glowing logs, 1 m wide; the flames are painted later as an effect.'), ('sledge', 600, 'Wooden sledge with a rope, 1.2 m long.'),
 ('bunting', 300, 'String of little pennants, 5 m long, hanging in a bow between two points 2.6 m high; the pennants are the object team.')])
family('sp-balls', 'SNOWBALLS and what the animals use.', 'Seen at 1 to 15 metres, balls often and flying.', [
 ('ball', 120, 'Snowball, 16 cm across, uneven, with dents of paws.'), ('ball-big', 260, 'Big snowball, 60 cm across, with twigs and a leaf stuck in it.'), ('ball-giant', 500, 'Giant rolled snowball, 1.4 m across, with the rolled layers visible and a lost mitten in it.'),
 ('pile', 500, 'Pyramid of ready snowballs, 0.8 m wide, 0.6 high.'), ('lump-1', 60, 'Broken piece of a snowball, 7 cm.'), ('lump-2', 60, 'Another broken piece, 5 cm.'), ('heap', 300, 'Heap of loose snow to dig balls from, 1.2 m wide, 0.4 high.'),
 ('bucket', 350, 'Tin bucket worn as a helmet, dented, 0.55 m wide, open below, sits on a head of 0.5 m.'), ('mitts', 400, 'Pair of giant woollen mittens lying in the snow, 0.6 m wide, a thing to pick up.'), ('cocoa', 350, 'Mug of hot cocoa with marshmallows, 0.35 m high, a thing to pick up.')], thin='1 cm')
family('sp-far', 'WHAT STANDS FAR AWAY.', 'Seen at 60 to 200 metres, never near, with very few triangles: painting does the work, in light hazy warm colours.', [
 ('peaks', 500, 'A ring segment of 90 degrees with radius 160 m round the origin: snowy mountains in peach light and lilac shade, 45 m high; four of them turned by 90 degrees close the ring without a visible seam.'),
 ('hills', 500, 'A ring segment of 90 degrees with radius 80 m: rolling snow hills with painted fir woods, 14 m high; four close the ring.'),
 ('hamlet', 700, 'A far village of six little houses with glowing windows on a slope, 24 m wide, 8 high.')], thin='20 cm')
print(len([f for f in os.listdir(here) if f.startswith('sp-') and f.endswith('.json')]))

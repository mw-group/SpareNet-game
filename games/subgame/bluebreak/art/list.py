# Writes the list of pictures for Codex: python3 art/list.py -> ../art-tool/manifests/bluebreak.json
import json
from pathlib import Path
STYLE = ('Style: painted tin toy game art for a phone game, clean and cheerful, rounded chunky shapes with a slightly darker edge, enamel paint and brass with a soft sheen, '
         'soft light from the upper left, strong silhouette that still reads at thumbnail size. No text, no letters, no numbers, no logo.')
ONLY = ' Only this one thing, no people, no scenery, no ground, no shadow on the ground. '
TOP = ' Seen straight from above like a toy lying on a table, its front pointing down to the lower edge of the picture, symmetrical left and right.'
items = []
def add(name, w, h, what, **more):
    items.append({'name': name, 'file': more.pop('file', f'assets/{name}.png'), 'size': [w, h], 'prompt': what + STYLE, 'plain': True, **more})
def thing(name, w, h, what, **more): add(name, w, h, what + ONLY, **more)

PLANE = 'A small stout one-seat toy aeroplane with one propeller, seen straight from above, its nose pointing up to the upper edge of the picture, symmetrical left and right: short broad wings, {} enamel with {}, a round glass cockpit with the head of a pilot in a leather cap, a small tail, the propeller a thin still brass blade.'
thing('plane1', 92, 92, PLANE.format('cream white', 'sky blue wing tips and one orange stripe on each wing'))
thing('plane2', 92, 92, PLANE.format('cream white', 'leaf green wing tips and one yellow stripe on each wing'), ref='plane1', refUse='cast')

for name, w, h, what in [
  ('brolly', 72, 72, 'A flying machine made of one open umbrella with eight panels in dark teal and pale grey, with a brass hub and a small round red lamp in the middle.' + TOP),
  ('can', 92, 88, 'A flying tin watering can in dark blue green enamel with two small brass propellers left and right and a wide brass rose pointing down.' + TOP),
  ('buoy', 78, 78, 'A round floating harbour buoy as a flying machine: dark red and cream enamel rings, a brass cage with a yellow lamp in the middle, four short brass spikes.' + TOP),
  ('gull', 96, 66, 'A flying tin seagull machine with long narrow wings in slate grey and white enamel, brass joints and a brass beak.' + TOP),
  ('pinwheel', 84, 84, 'A paper toy windmill with six curved blades in plum and pale pink around a brass knob.'),
  ('kite', 90, 92, 'A box kite machine of dark plum cloth on thin wooden rods, with a brass lamp in the middle and two short ribbon tails.' + TOP),
  ('flake', 80, 80, 'A tin snowflake with six strong arms in deep blue enamel with white edges and a brass knob in the middle.'),
  ('blower', 96, 90, 'A flying snow plough machine in dark blue and orange enamel with a wide curved brass scoop in front and two round fans on its back.' + TOP),
  ('lens', 84, 84, 'A round burning glass in a thick dark bronze ring with four small feet, the glass amber coloured.'),
  ('scarab', 90, 90, 'A tin scarab beetle machine in dark bottle green enamel and copper with half open wing covers and a small round mirror on its back.' + TOP),
  ('coil', 82, 88, 'A flying electric coil: a copper wire spool on a dark violet enamel base with a round white glass ball in the middle and two brass fins.' + TOP),
  ('cloud', 104, 80, 'A tin thundercloud machine, dark grey violet rounded puffs riveted together with brass rivets, with three short brass spouts pointing down.' + TOP),
  ('ray', 112, 90, 'A tin manta ray machine in deep navy enamel with pale edges on its wide wings, brass eyes and a short jointed tail.' + TOP),
  ('shell', 86, 86, 'A tin nautilus shell machine in dark coral and cream enamel, a strong spiral with a brass opening.'),
  ('clockbird', 96, 78, 'A clockwork swallow machine in dark red enamel with a cream clock face without numbers on its back, brass wing feathers.' + TOP),
  ('vane', 88, 92, 'A flying weather vane machine: a dark green enamel ball with a brass arrow pointing down and four brass wind cups on arms.' + TOP),
  ('bellows', 150, 130, 'A big heavy airship machine built around leather bellows, dark brown leather folds between two dark teal enamel plates, two brass nozzles in front, four small propellers at the corners.' + TOP),
  ('balloon', 84, 104, 'A friendly small hot air balloon seen from the front, striped in cream and orange, with a wicker basket holding a wooden crate.'),
]: thing(name, w, h, what)

for name, w, h, what in [
  ('boss1', 380, 300, 'A huge flying rain machine shaped like a copper rain barrel lying between two dark blue green enamel water tanks, with five brass taps and garden sprinklers in front, a round red glass lamp in the middle, small propellers behind.' + TOP),
  ('boss2', 360, 330, 'A huge flying fog machine: a round lighthouse head in dark red and cream enamel rings with a large yellow lamp in the middle, two big brass foghorns pointing down left and right.' + TOP),
  ('boss3', 300, 280, 'The body of a huge flying windmill: a round tower roof of dark plum enamel shingles with a thick brass hub in the middle and two wooden galleries left and right.' + TOP),
  ('boss3-turn', 420, 420, 'The four sails of a windmill, a large even cross of wooden lattice arms with plum and cream cloth, a brass ring in the middle, seen straight from the front.'),
  ('boss4', 360, 340, 'A huge flying snow globe machine: a large glass ball with a tiny snowy village inside, held in a deep blue enamel ring with brass claws, two big snow blowers left and right.' + TOP),
  ('boss5', 380, 330, 'A huge flying sun machine: a sunflower shaped ring of polished bronze mirrors around a large amber burning glass, on a dark bottle green enamel body with copper legs folded at the sides.' + TOP),
  ('boss6', 390, 310, 'A huge flying storm organ: a half circle of dark violet and brass organ pipes pointing down, copper coils with white glass balls at both ends, a round red lamp in the middle.' + TOP),
  ('boss7', 320, 320, 'The middle of a huge storm machine: a round eye like a camera shutter of dark navy enamel blades around a glowing turquoise glass, with a thick brass rim.'),
  ('boss7-turn', 450, 450, 'A wide round ring of eight curved dark navy and coral enamel blades like a whirlwind, completely empty in the middle, brass rivets.'),
  ('boss8', 340, 340, 'A huge round astronomical clock machine without any numbers: dark red enamel face with golden sun, moon and star signs, two ornate brass hands, a round glass heart in the middle.'),
  ('boss8-turn', 470, 470, 'A wide round brass gear ring with sixteen teeth and small enamel plates in dark red and cream showing sun, cloud, rain drop and snowflake, completely empty in the middle.'),
]: thing(name, w, h, what)

GROUND = (' Painted map view from very high above, camera looking straight down, an upright picture filled from edge to edge, no horizon, no sky, no machines, no people. '
          'Quiet and soft with low contrast, muted darker middle tones, large calm areas, few details, nothing white, nothing bright red or pink. ')
for i, what in enumerate([
  'Flooded rice terraces in curved steps on a rainy day, dull green banks and grey blue water, two tiny farmhouses at the edge.',
  'An old harbour in fog, slate blue water with wooden piers and a few small moored boats along the left and right edges, the middle open water.',
  'Rolling hills in the wind with long bent grass in dusty olive green, a winding path and some dark mauve blossom trees along the edges.',
  'A high mountain pass at dusk, blue grey rock and shaded blue snow, dark fir trees along the edges, a frozen stream winding through the middle.',
  'A hot desert with soft ochre brown dunes and the ruins of an old iron glasshouse half buried along the edges.',
  'The roofs of an old city at night in rain, dark slate and violet tiles, narrow streets, a few small warm windows.',
  'A dark stormy sea with long swells in deep teal and navy, thin quiet foam lines and two small rocky islands at the edges.',
  'A sea of clouds in the evening seen from above, muted violet and dusty blue puffs, with some dark brass and wood platforms of an old weather station along the left and right edges.',
], 1): add(f'ground{i}', 720, 1440, what + GROUND, transparent=False)

add('bg-title', 760, 1400, 'An upright picture: high above a green valley with terraces and a river a small cream white and sky blue propeller aeroplane, seen from behind and above, climbs towards a great round hole in dark rain clouds through which a deep blue sky and broad soft sunlight come; around the hole the small dark shapes of flying umbrellas and brass weather machines. The upper third is calm dark blue cloud, the lower third soft and quiet. ', transparent=False)
add('bg-end', 760, 1400, 'A bright morning seen from the air, portrait picture. A small cream white and sky blue propeller aeroplane with an orange stripe on each wing, seen from behind, flies away in the middle of the picture into a completely clear deep blue sky with only a few tiny white clouds far away. Below lie green rice terraces, a harbour town with a lighthouse, a windmill on a hill and the sea, all in warm sunlight; small machines made of brass and enamel stand in the fields, at rest, with flowers growing on them. The upper third is empty sky.', transparent=False)
add('cover', 1200, 675, 'A small cream white and sky blue propeller aeroplane with an orange stripe on each wing, seen from the side and a little above, flies to the right through loose curving rows of round glowing pink and amber balls, towards a huge brass and enamel weather machine with taps, horns and a red lamp in dark rain clouds; behind the plane the clouds break open to a deep blue sky. Empty calm space at the top left. ', file='cover.png', transparent=False)

for name, what in [('it-needle', 'three thin upright bright blue darts side by side'), ('it-fan', 'an open fan of five amber rays'), ('it-seek', 'two green swallows curving towards each other')]:
    thing(name, 58, 58, f'A round game badge like an enamel pin with a thick brass rim, seen straight from the front: on a dark blue ground {what}, large and simple.')
thing('it-bomb', 58, 62, 'A small round glass bottle filled with bright blue sky and one tiny white cloud, with a cork and a brass ring, seen straight from the front.')
thing('it-heart', 58, 58, 'A small round game badge like an enamel pin with a thick brass rim, seen straight from the front: on a cream ground a small sky blue aeroplane from above, large and simple.')
thing('sun', 34, 34, 'A small round golden sun like a brass button with eight short rounded rays, seen straight from the front, flat and simple.')
thing('medal', 96, 96, 'A round brass medal with a small golden sun rising over one cloud, on a short sky blue ribbon, seen straight from the front.')
BLANK = 'seen straight from the front, lit evenly, completely blank'
thing('panel', 360, 360, f'A square plate {BLANK}: smooth cream white enamel, plain and light, in a frame of deep navy enamel with a thin brass line and small brass screws in the corners, the middle large.', skin=[46, 46, 46, 46])
for name, what in [('btn-orange', 'warm orange'), ('btn-blue', 'deep sky blue'), ('btn-navy', 'dark navy')]:
    thing(name, 270, 92, f'A wide rounded rectangular game button {BLANK}, about three times as wide as high: glossy {what} enamel with a thin brass rim, a soft light reflection along the upper edge and a thick darker lower edge that gives it depth.', skin=[44, 42, 44, 44])
thing('b-pause', 76, 76, 'A round game button seen straight from the front: dark navy enamel with a thin brass rim, in its middle two short thick upright cream bars side by side.')
thing('b-bomb', 128, 128, 'A large round game button seen straight from the front: deep sky blue enamel with a thick brass rim, in its middle a small round glass bottle with a cork, filled with bright blue sky and one tiny white cloud.')
thing('puff', 420, 260, 'One soft loose white cloud seen from above, wide and thin, with feathery see-through edges.')
out = Path(__file__).parents[2] / 'art-tool/manifests/bluebreak.json'
out.write_text(json.dumps({'style': STYLE, 'items': items}, ensure_ascii=False, indent=1) + '\n')
print(len(items))

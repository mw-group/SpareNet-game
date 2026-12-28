# Briefs for the places and things of the 15 listed 3D games whose figures were remade by listed-heroes.py (owner, 12-28 15:26, card "places and things, all").
# Codex makes them, they are only kept. Not here: the tracks and islands one drives, flies or walks on (land-*, isle-*), because the rules of the games follow their shapes.
import json, os, struct
here = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(here, '../..')
S = {
 'tidelight': ('A causeway in the sea at dusk, lanterns, crabs, kites; warm lights on blue-green water. A child runs along it; seen from behind and above at 4 to 30 metres, always coming towards the player.', {
   'road': 'road0 road1 road2 roadHole post light', 'bars': 'log logWide net netWide rock stack coral', 'sea': 'boat0 boat1 buoy sail shell kite kiteBig', 'far': 'hut isle lighthouse tide'}),
 'snowball-run': ('A snowy mountain slope with a village; a sledge races down it. Seen from behind and above at 5 to 40 metres. Things with "Go" in the name are the same thing with a sign that they can be broken: keep that difference clear.', {
   'bars': 'crate crateGo fence fenceGo ice iceGo wall arch', 'ways': 'ground0 ground1 ground2 powder warm lampGo lampNo post', 'things': 'bell goldBell ball head pine rock twig house0 house1'}),
 'six-sided-town': ('A tiny town on the six sides of a cube, like a toy on a table. Seen from above at a slant at 8 to 12 metres. ground, ice, water, pad, bridge, button are tiles of 1 x 1 metre that lie side by side: their edges stay exactly where they are.', {
   'tiles': 'ground00 ground01 ground10 ground11 ground20 ground21 ground30 ground31 ground40 ground41 ground50 ground51', 'work': 'ice water pad bridge button buttonOn gate gateOpen crate posts', 'homes': 'door-a door-b door-c home-a home-b home-c parcel-a parcel-b parcel-c', 'trees': 'tree0 tree1 tree2 tree3 tree4 tree5 cloud'}),
 'paper-boats': ('A race of folded paper boats on a garden pond, everything seen as large as an insect sees it. Seen from behind and above at 4 to 20 metres. The first number of a boat is its colour, the second how wet and torn it is: 0 crisp, 2 soggy.', {
   'boats-a': 'boat0-0 boat0-1 boat0-2 boat1-0 boat1-1 boat1-2', 'boats-b': 'boat2-0 boat2-1 boat2-2 boat3-0 boat3-1 boat3-2', 'plants': 'flower0 flower1 flower2 flower3 grass0 grass1 clover mushroom turf', 'pond': 'pad padFlower pebbles rock lantern goal cap dream'}),
 'tallow-hollow': ('A town of candle makers at night, drowned in wax; dark, eerie, warm light only from candles. Seen by the player\'s own eyes from 0.4 to 20 metres. No blood.', {
   'guns': 'gun-arc gun-coach gun-pistol p-ammo-arc p-ammo-coach p-ammo-pistol', 'hands': 'hold-arc hold-coach hold-pistol', 'doors': 'p-door-gate p-door-iron p-door-wax p-door-wood p-pillar p-seal p-valve', 'works': 'p-boiler p-press p-stove p-vat p-cabin p-shelf p-counter',
   'church': 'p-altar p-bell p-pew p-tomb p-stone p-candle p-candles p-great', 'street': 'p-barrel p-crate p-cart p-bench p-table p-bed p-well p-tree p-lamppost', 'small': 'p-heal p-key p-lantern p-note'}),
 'saltwind': ('A flying club of mail aeroplanes among islands. The bits are parts that break off in a crash; in-* is the inside of each aeroplane as the pilot sees it, from 0.5 to 2 metres; props turn round their middle.', {
   'cabins': 'in-clover in-pepper in-walnut', 'parts': 'bit-clover-nose bit-clover-tail bit-clover-wing bit-pepper-nose bit-pepper-tail bit-pepper-wing bit-walnut-nose bit-walnut-tail bit-walnut-wing bit-wheel prop2 prop3 prop4'}),
 'windbend': ('A motorbike race through six lands. Hundreds of these stand beside the road, seen at 5 to 150 metres at high speed: strong silhouettes, very few triangles; never more than said.', {
   'trees-a': 'bamboo cedar cedar2 fir fir2 maple pine moss', 'trees-b': 'bush bush2 cactus dry fern boulder boulder2 rock crag pillar pillar2 tea', 'houses': 'house farm cabin hut shed shrine lighthouse pump', 'harbour': 'box-blue box-blue2 box-green box-green2 box-red box-red2 box-sand box-sand2 crane ship boat',
   'road': 'arrow-l arrow-r bollard drums lamp lantern paperlamp logs pylon gate', 'wheels': 'wheel spin'}),
 'rumble-alley': ('An old bowling alley of animals. Balls and pins are seen from 0.3 to 20 metres, the hall from the player\'s place at its near end.', {
   'things': 'ball0 ball1 ball2 ball3 pin bar', 'hall-0': 'hall0', 'hall-1': 'hall1', 'hall-2': 'hall2', 'hall-3': 'hall3'}),
 'upstairs-billiards': ('A small billiard hall on the second floor in the evening. Seen from 0.3 metres (cue, balls) to 8 metres (room). The finished new table is refs/sheet.png: the same wood and brass.', {
   'things': 'cue-ebony cue-maple cue-plum cue-sea lamp', 'cloth': 'felt-blue felt-green felt-sand felt-wine', 'room': 'room'}),
 'bathhouse-rally': ('Table tennis in the hall of an old bath house. Seen from 2.5 metres behind the player.', {
   'things': 'table bat0 bat1', 'room-0': 'room0', 'room-1': 'room1', 'room-2': 'room2', 'room-3': 'room3'}),
 'market-kickabout': ('Football of the market people after closing time, in a yard among the stalls. Seen from above at a slant at 8 to 15 metres.', {'yard': 'yard ball'}),
 'ebb-court': ('Beach volleyball at low tide. The court is seen at 5 to 10 metres, the shore behind it up to 80 metres. The ball is drawn about nine times larger than life on purpose or made smaller by the game: keep its size.', {
   'court': 'ball net mesh post bench parasol parasol2 star crab', 'shore': 'hut palm palm2 canoe canoe2 pier wreck arch', 'rocks': 'rock rock2 rock3 isle isle2 isle3 dune'}),
 'blotter-rally': ('Toy karts race over a writing desk; everything is an ordinary thing of a desk, huge beside the karts (1 kart is 1.8 metres long here, a pencil 32). Seen at 5 to 80 metres at high speed.', {
   'books': 'bookpile bookrow notes notes2 envelope calc keyboard phone globe', 'tools': 'pencil pencil2 brushes jar inkwell scissors stapler sharpener tape tapeup tube eraser', 'small': 'button clip coins cookie die die2 marble marble2 pin mug plant clock lamp', 'race': 'arch gate arrow-l arrow-r stamp star sticky windup axle parcel flyer crane lens pan pan2 pan3'}),
 'swell-supper': ('The galley of a ship that rolls. Seen from above at a slant at 6 to 9 metres: food must be known at a glance, raw, cut, boiled and fried clearly different, simple large forms, appetising colours.', {
   'food-a': 'egg-raw egg-fried fish-raw fish-cut fish-boiled fish-fried prawn-raw prawn-boiled prawn-fried burnt', 'food-b': 'leek-raw leek-cut potato-raw potato-cut potato-boiled potato-fried tomato-raw tomato-cut noodle-raw noodle-boiled rice-raw rice-boiled', 'galley': 'pot pan plate dirty board rack sink bin back crate barrel bollard buoy'}),
 'answer-isle': ('A small quiet island where a young person gardens, fishes and talks to neighbours, through four seasons (0 spring, 1 summer, 2 autumn, 3 winter at the end of a name). Seen from above at a slant at 6 to 12 metres.', {
   'crops': 'c-cucumber c-leek c-melon c-mushroom c-pea c-pumpkin c-radish c-snowcabbage c-spinach c-strawberry c-sweetpotato c-tomato sprout young', 'green': 'leaf0 leaf1 leaf2 leaf3 bush0 bush1 bush2 bush3 pine0 pine3 fruit', 'ground': 'posy0 posy1 posy2 posy3 tuft0 tuft1 tuft2 tuft3 edge0 edge1 edge2 edge3 bed0 bed1 reed',
   'finds': 'd-clam d-crab d-curio d-glass d-kelp d-rope d-stone d-wood pebble rock stump mud0 mud1 rod can oranges', 'houses': 'hut shed stall glass bath shrine frame site oto', 'harbour': 'pier0 pier1 ferry bibiboat rowboat buoy bridge', 'works': 'bell bench board lamp pump vane well0 well1 cloud',
   'garden-a': 'x-birdbath x-castle x-flowers x-garland x-hammock x-parasol', 'garden-b': 'x-pinwheels x-pond x-scarecrow x-signpost x-swing x-telescope'})}
def tri(p):
    b = open(p, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); return sum(j['accessors'][q['indices']]['count'] // 3 for m in j['meshes'] for q in m['primitives'])
KEEP = ("- Render the reference files first and look at them: each new model is the SAME thing with the same name, the same colours in general, the same outer size within 2 percent, the same origin and the same "
        "direction, because the rules of the game follow the old shapes; but it looks as if a very good artist had designed it: real construction, worn edges, grain, painted light and shade. "
        "Each file keeps the names of the mesh objects of its reference (what was several objects stays several, with the same work) and the names of its materials for the same parts; a name ending in -light or a material ending in _shine is what glows. "
        "Files that differ only by a number or a colour word are one model in several colours or states: build it once. Triangles are a limit, not a goal. At the end compare every file with its reference (names of meshes and materials, box, origin) by a program and write the result into notes.md.")
ROOM = ("\n- THIS IS A WHOLE ROOM seen from inside, so other than said above: up to six colour textures of at most 2048 x 2048 each, repeated boards, tiles and plaster may share and repeat a texture, and it is many objects, not one continuous surface. "
        "What the player walks, bowls, plays on and strikes against stays exactly where it is. Nothing may stand where the reference leaves the way or the view free. No flicker: no two faces in one place.")
STYLE = {'tidelight': 'tidelight', 'snowball-run': 'snowball', 'six-sided-town': 'sixtown', 'paper-boats': 'paperboats', 'tallow-hollow': 'tallow', 'saltwind': 'saltwind', 'windbend': 'windbend', 'rumble-alley': 'rumble', 'upstairs-billiards': 'billiards',
         'bathhouse-rally': 'bathhouse', 'market-kickabout': 'kickabout', 'ebb-court': 'ebbcourt', 'blotter-rally': 'blotter', 'swell-supper': 'supper', 'answer-isle': 'answerisle'}
names = []
for game, (seen, sets) in S.items():
    for s, fs in sets.items():
        fs = fs.split(); ps = [f'{game}/assets/{f}.glb' for f in fs]; n = [tri(os.path.join(G, p)) for p in ps]; room = s.startswith(('room', 'hall', 'yard'))
        small = game == 'windbend'
        limit = [int(round(max(t * (1.15 if small else 1.3), t + (20 if small else 100)) / 10) * 10) for t in n]
        b = dict(game=game, what=f'Things of one place in the game: {seen} refs/sheet.png shows the finished new figure of this game: the same hand and the same finish, so that both belong together. The design is original.',
                 size='', thin='1 cm', gap='5 mm' if game not in ('windbend', 'blotter-rally') else '4 cm', keep=KEEP + (ROOM if room else ''), refs=ps + [f'art-tool/build/codex-model/lh-{STYLE[game]}/out/sheet.png'],
                 models=[dict(name=f, what=f'the new version of refs/{f}.glb.', triangles=k) for f, k in zip(fs, limit)])
        name = f'lp-{STYLE[game]}-{s}'; json.dump(b, open(os.path.join(here, name + '.json'), 'w'), indent=2, ensure_ascii=False); names.append(name)
# Those with bones, and the second team of the beach.
from importlib import util
src = open(os.path.join(here, 'listed-heroes.py')).read(); RIG = eval(src[src.index('RIG = (') + 6:src.index('STILL = (')])
for game, f, t, nodes, what in [('tallow-hollow', 'chandler', 4400, 'as in the file', 'The master of the candle makers, the last and greatest foe: huge, made of wax and of the things of the workshop. Eerie, no blood.'), ('tallow-hollow', 'friend', 4600, 'as in the file', 'The second player, a living person with a lantern among people of wax.'),
        ('tidelight', 'crab', 1200, 'as in the file', 'A large crab that walks across the causeway.'), ('paper-boats', 'duck', 1700, 'as in the file', 'A duck on the pond, a giant beside the paper boats, friendly and in the way.'), ('answer-isle', 'p-oto', 3200, 'as in the file', 'Oto, a neighbour on the island.')]:
    b = dict(game=game, what=what + f' Render refs/{f}.glb first and look at it: keep who it is, its main colours and its size. refs/sheet.png shows the finished new figure of this game: the same hand and finish. The design is original.', size=S[game][0], thin='8 mm', gap='4 mm', triangles=t,
             keep=RIG.format(f=f + '.glb', nodes=nodes), sheet=', and below it six moments of its motions', refs=[f'{game}/assets/{f}.glb', f'art-tool/build/codex-model/lh-{STYLE[game]}/out/sheet.png'])
    name = f'lp-{STYLE[game]}-{f}'; json.dump(b, open(os.path.join(here, name + '.json'), 'w'), indent=2, ensure_ascii=False); names.append(name)
a = ['lh-ebbcourt'] + [f'lh-ebbcourt-man{i}a' for i in range(1, 6)]
b = dict(game='ebb-court', what='The second team of beach volleyball players. refs/lh-ebbcourt.glb (man0a) and refs/lh-ebbcourt-man1a.glb to man5a.glb are the finished new players of the first team; refs/man0b.glb to man5b.glb are the old players of the second team, the same persons in other clothes. Make man0b to man5b from the finished new ones: '
         'the same body, face, hair, skeleton, motions, UVs; only the colours and patterns of the clothes change to those of the old second team, painted with the same care.', size='Four at once, seen from behind at 5 to 8 metres; teams must be told apart at a glance.', thin='8 mm', gap='4 mm',
         keep='- Each file is a copy of the finished one with another picture on it (each keeps a texture of its own, not one for all, other than said above); names of meshes, materials, bones and motions stay. Compare them by a program at the end.',
         refs=[f'art-tool/build/codex-model/{x}/out/{x}.glb' for x in a] + [f'ebb-court/assets/man{i}b.glb' for i in range(6)], models=[dict(name=f'man{i}b', what=f'refs/{a[i]}.glb in the clothes of refs/man{i}b.glb.', triangles=5700) for i in range(6)])
json.dump(b, open(os.path.join(here, 'lp-ebbcourt-team.json'), 'w'), indent=2, ensure_ascii=False); names.append('lp-ebbcourt-team')
for n in names:
    b = json.load(open(os.path.join(here, n + '.json'))); assert all(os.path.exists(os.path.join(G, r)) for r in b['refs']), n; assert len({os.path.basename(r) for r in b['refs']}) == len(b['refs']), n
print(len(names), ' '.join(names))

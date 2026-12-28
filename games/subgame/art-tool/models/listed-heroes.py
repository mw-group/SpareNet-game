# Writes the briefs of the leading model of each listed 3D game that still has a figure made by script (owner, 12-28 04:16: Codex makes them, they
# are only kept; they go into the games later). Run from anywhere: python3 listed-heroes.py
import json, os
here = os.path.dirname(os.path.abspath(__file__))
SAME = ("Render refs/{f} first, from all sides, and look at it: it is the figure the players know. Keep WHO it is: the same person or thing, the same "
        "clothes, the same main colours in the same places, the same height. Make it as if a very good artist had designed it from the beginning: a real face "
        "with well shaped eyes, brows and mouth, hair in a few sculpted locks, hands with fingers, cloth with folds, painted light and material. ")
RIG = ("- refs/{f} holds the present figure with its skeleton and all its motions. Import it, KEEP the armature, the names and rest pose of all bones and all "
       "motions exactly as they are, and bind the new meshes to that skeleton (at most 4 weights per corner, smooth weights at every joint; nothing tears or "
       "collapses in any motion). Same total height, joints where the bones are. The new mesh objects have the same names as the old ones and each does the same "
       "work ({nodes}); materials keep the names of the old ones for the same parts. What the old figure holds, sits on or rides stays at the same place and the "
       "same size, because hands and feet meet it in the motions. Export all motions as actions, sampled: at the end compare names and lengths of the motions, "
       "names of bones and names of meshes with the reference by reading both files, and write the result into notes.md.")
STILL = ("- The new file has the same mesh object names ({nodes}), the same material names for the same parts, the same origin, the same direction and the same "
         "outer size within 2 percent as refs/{f}, because other files of the game are set on it or move around it.")
M = [
 # name, game, file, triangles, meshes, what, how it is seen
 ('lh-tidelight', 'tidelight', 'kid', 6000, 'body, face, frame', 'The child who runs along an old causeway in the sea at dusk, jumps and slides, and now and then flies with a kite frame.', 'Seen from behind and a little above at 4 to 7 metres for the whole game; the back, the hair and the legs matter most.'),
 ('lh-snowball', 'snowball-run', 'rider', 4500, 'man, sledge', 'The rider on a wooden sledge who races down a snowy mountain, wrapped up warm.', 'Seen from behind at 5 to 8 metres; the winter clothes and the sledge matter most.'),
 ('lh-sixtown', 'six-sided-town', 'man', 4500, 'body, face', 'The postman of a tiny town built on the six sides of a cube, who pushes parcels to the right doors: round, kind, tidy.', 'Seen from above at a slant at 8 to 12 metres, small on the screen: a clear silhouette and large simple forms.'),
 ('lh-paperboats', 'paper-boats', 'crew0', 2200, 'soft', 'One of the tiny rowers of a paper boat race on a garden pond.', 'Four to eight of them at once, seen from behind and above at 4 to 8 metres.'),
 ('lh-tallow', 'tallow-hollow', 'walker0', 3200, 'body, glow', 'A townsman of a town of candle makers who has turned into walking wax: clothes and skin run down and have hardened in drops, a small light behind the eyes. Eerie and sad, not bloody: no wounds, no blood.', 'Seen from the front at 2 to 15 metres in the dark, up to twelve at once.'),
 ('lh-saltwind', 'saltwind', 'clover', 4000, 'hull, hull-light', 'A small friendly mail aeroplane of a flying club among islands. Wheels and propeller are other files and are not part of it: leave their places free.', 'Seen from behind and above at 12 to 20 metres for the whole game, and close by in the hangar.'),
 ('lh-windbend', 'windbend', 'rider-haru', 4000, 'frame, frame-light', 'A racer with the motorbike: one figure and one machine. Wheels are other files and are not part of it: leave their places free.', 'Seen from behind at 3 to 5 metres for the whole race, eight at once.'),
 ('lh-rumble', 'rumble-alley', 'club0', 6000, 'soft', 'A guest of a small old bowling hall who throws the ball, is glad and is sad.', 'Seen from behind at 3 metres before the throw and from the front at 2 metres after it: face and hands matter.'),
 ('lh-billiards', 'upstairs-billiards', 'table', 12000, 'frame', 'The billiard table of a small hall on the second floor: dark polished wood with worn edges, brass, leather pockets, turned legs. The cloth is another file, refs/felt-green.glb, and the lamp above it too, refs/lamp.glb: they are only there to show what must fit; the balls roll on the old measures, so rails, pockets and height stay exactly where they are.', 'Seen from above and at the height of the cue at 0.5 to 3 metres: the wood fills half of the screen.'),
 ('lh-bathhouse', 'bathhouse-rally', 'man0', 6500, 'soft', 'A guest of an old bath house who plays table tennis in the hall after the bath. The bat is another file: the hand closes round its handle.', 'Seen from behind at 2.5 metres and from the front across the table at 4 metres.'),
 ('lh-kickabout', 'market-kickabout', 'bakery1', 3800, 'body', 'A player of the football team of the bakery at the market: plays in work clothes, after closing time.', 'Eight at once, seen from above at a slant at 8 to 15 metres; close by when a goal is shown.'),
 ('lh-ebbcourt', 'ebb-court', 'man0a', 5600, 'soft', 'A beach volleyball player at low tide, sporty and cheerful, in modest sports clothes.', 'Four at once, seen from behind at 5 to 8 metres; from the front at 3 metres after a point.'),
 ('lh-blotter', 'blotter-rally', 'kart-bolt', 3500, 'body, cart-light', 'A toy driver in a kart made of things from a desk, who races over a writing desk. Wheels are other files and are not part of it: leave their places free.', 'Seen from behind at 3 to 5 metres for the whole race, eight at once.'),
 ('lh-supper', 'swell-supper', 'cook0', 5000, 'as in the file', 'A cook in the galley of a ship that rolls in the swell: carries pots, cuts, washes up.', 'Four at once, seen from above at a slant at 6 to 9 metres: clear silhouette, large head and hands.'),
 ('lh-answerisle', 'answer-isle', 'hero', 5500, 'as in the file', 'The young person who comes to live on a small quiet island: gardens, fishes, talks to the neighbours.', 'Seen from behind and above at 6 to 9 metres for many hours, and from the front at 2.5 metres in talks.'),
]
for name, game, f, tri, nodes, what, seen in M:
    still = f in ('clover', 'table')
    refs = [f'{game}/assets/{f}.glb'] + ([f'{game}/assets/felt-green.glb', f'{game}/assets/lamp.glb'] if f == 'table' else [])
    file = f + '.glb'
    for r in refs: assert os.path.exists(os.path.join(here, '../..', r)), r
    start = SAME if not still else 'Render refs/{f} first, from all sides, and look at it: keep what it is, its colours and its measures, and make it as if a very good artist had designed it from the beginning, with real parts, painted light and material. '
    b = dict(game=game, what=what + ' ' + start.format(f=file) + 'The design is original.', size=seen, thin='8 mm' if f != 'clover' else '4 cm', gap='4 mm' if f != 'clover' else '2 cm',
             triangles=tri, keep=(STILL if still else RIG).format(f=file, nodes=nodes), sheet='' if still else ', and below it six moments of its motions', refs=refs)
    json.dump(b, open(os.path.join(here, name + '.json'), 'w'), indent=2, ensure_ascii=False)
print(len(M))

# The others of the same games, after the first one of each was made: its sheet goes with the brief, so that all come from one hand.
# (first one, files, triangles of the first are kept)
MORE = [('lh-tallow', 'walker1 walker2 walker3 wick drip crust'), ('lh-windbend', 'rider-olle rider-marta rider-nagi rider-pepa rider-goro rider-kit rider-suzu'),
        ('lh-saltwind', 'pepper walnut'), ('lh-supper', 'cook1 cook2 cook3'), ('lh-bathhouse', 'man1 man2 man3'), ('lh-rumble', 'club1 club2 club3'),
        ('lh-paperboats', 'crew1 crew2 crew3'), ('lh-blotter', 'kart-wata kart-pim kart-moku kart-nib kart-gomu kart-stub kart-orizu'), ('lh-ebbcourt', 'man1a man2a man3a man4a man5a'),
        ('lh-kickabout', 'bakery0 bakery2 bakery3 fish0 fish1 fish2 fish3 flowers0 flowers1 flowers2 flowers3 greens0 greens1 greens2 greens3'),
        ('lh-answerisle', 'bibi pell maro ines rui teo lune guest')]
for first, others in MORE:
    old = json.load(open(os.path.join(here, first + '.json'))); was = os.path.basename(old['refs'][0])
    for f in others.split():
        b = json.loads(json.dumps(old).replace(was, f + '.glb')); ref = f"{b['game']}/assets/{f}.glb"
        assert os.path.exists(os.path.join(here, '../..', ref)), ref
        b['what'] = 'One of a family of figures of the same game; refs/sheet.png shows a finished one: the same hand, the same finish, the same kind of proportions, but another person or thing, which must be told apart at a glance. ' \
            + ('What the family is: ' + b['what'])
        b['keep'] = b['keep'].replace('The new mesh objects have', 'It may have other mesh objects than named here: the reference decides. The new mesh objects have')
        b['refs'] = [ref, f'art-tool/build/codex-model/{first}/out/sheet.png']
        json.dump(b, open(os.path.join(here, f'{first}-{f}.json'), 'w'), indent=2, ensure_ascii=False)

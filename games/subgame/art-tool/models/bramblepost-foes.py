"""Writes the briefs of the foes of Bramblepost, land 1. Run from the game folder. What all have in common stands here once."""
import json

WORLD = ("It lives in the same world as refs/concept.png and refs/sheet.png (the hero, already finished): the same hand made it. Match that style exactly: sculpted, rounded, hand-painted, clear colours, warm light from above left painted in. "
         "The brambles are the sorrow of letters that were never delivered: thick plum purple and wine red vines, dark at the root, with a few honey yellow thorns and small green leaves, and somewhere a piece of cream letter paper with a red wax seal. "
         "They are afraid and stubborn, not evil: no gore, no blood, no teeth, nothing disgusting. Children play this game. When struck they shake and give up; they are never cut open. The design is your own, no known creature of another game.")
SIZE = ("Up to six of them move at once, seen from 4 to 12 metres, mostly from the front and from slightly above. The outline has to tell what it is and what it is about to do; the eyes are the brightest thing in it. "
        "In the game the texture is made smaller, to 512 x 512: the face and the big marks need clear, broad colours, and the head a generous share of the texture. "
        "Texture as JPEG of at most 512 x 512 for a small foe, 1024 x 1024 for a big one, 260 KB; the whole file under 550 KB.")
KEEP = ("- refs/{old}.glb holds the present foe with its skeleton and its motions: {clips}. Import it, KEEP the armature, the names and rest pose of the bones and all motions exactly as they are, "
        "remove its old meshes, and bind your new ones to that skeleton (at most 4 weights per corner, smooth weights where limbs bend; nothing tears or collapses in any motion). Same outer size as the old foe within 5 percent, joints where the bones are. "
        "{parts} Export all motions as actions, sampled, so that none is lost or changes its length: at the end compare names and lengths with the reference by reading both files.\n"
        "- refs/*.py are the scripts with which the hero was made (keeping skeleton and motions, checking, baking, the sheet). Take over what helps; the shapes must be new.")
P = {
 'thornling': (2500, 'idle, notice, walk, run, wind, leap, rest, hit, dazed',
  "The thornling: the smallest and most common thing that grows from an undelivered letter, about knee to hip high (1 metre with its crown). A stubborn plump seed that has pushed itself out of the earth on two short root feet and has wound its vines into a body. "
  "It hops about, startles, crouches and then leaps at you head first. Two long whips of vine serve it as arms. On its head a crown of blunt curved thorns and a sprout with two fresh green leaves that nods with every step; on its back sticks a crumpled corner of the letter it grew from, with a red wax seal. "
  "A real face, grumpy and a little frightened: heavy brow of twisted vine, two large glowing amber eyes with a clear shape, a small pouting mouth line. The vines of the body run in one direction, coil over each other in the painting and in the big forms, with a dark glossy skin, lighter at the edges. Funny and touching when it sits down dazed.",
  "One mesh named 'seed' with two materials: 'body' for everything, 'eyes_shine' for the glowing eyes only."),
 'stump': (3000, 'idle, notice, walk, wind-sweep, sweep, wind-stomp, stomp, rest, hit, dazed',
  "The gatepost: a big old bramble stump that guards a pasture, 2.3 metres high, broad, heavy and slow. Once it was the post of a gate to which somebody nailed a letter box; the vines have lifted it out of the ground and it walks on two thick bundles of roots. "
  "Its body is one hollow, twisted trunk with deep running grain, broken open at the top in a jagged rim, dark inside, three wild roses and moss on the rim. Under the rim a face in the wood: heavy brow, two amber eyes glowing deep in their sockets, a mouth like a crack. An old night watchman who has forgotten what he watches. "
  "Two very long arms of braided vine that end in heavy knotted clubs with big blunt thorns; it sweeps with them and stomps. Before its chest it carries a shield: the old weathered door of the letter box and planks of the gate, bound together with vines and rusty iron bands, a brass horn emblem in the middle. The shield breaks off as one piece in the fight; behind it the chest must look finished: a pale, tender place in the wood with a cream letter grown into it.",
  "Two meshes: 'trunk' with the materials 'body' and 'eyes_shine' (the eyes only), and 'shield' with the material 'body', a part of its own that the game hides when it is broken off; it hangs 4 cm before the chest and hides nothing unfinished."),
}
for name, (triangles, clips, what, parts) in P.items():
    b = {'game': 'bramblepost', 'what': what + '\n' + WORLD, 'size': SIZE, 'thin': '14 mm', 'gap': '6 mm', 'triangles': triangles, 'keep': KEEP.format(old=name, clips=clips, parts=parts),
         'sheet': ', and below it eight moments of the motions, among them the end of every warning (wind) and the middle of every blow' + ('; also the front without the shield' if 'shield' in parts else ''),
         'refs': [f'bramblepost/assets/{name}.glb', 'art-tool/models/courier/concept.png', 'art-tool/build/codex-model/courier/out/sheet.png'] + [f'art-tool/models/courier/{s}.py' for s in ('preserve', 'inspectglb', 'checks', 'bake', 'rig', 'packing', 'sheet')]}
    with open(f'games/subgame/art-tool/models/{name}.json', 'w') as f: json.dump(b, f, indent=2, ensure_ascii=False)
    print(name, len(what))

"""Writes the briefs of the Unopened (arm, heart) and of the small thrown things. Run from the game folder, after bramblepost-later.py."""
import json, runpy

L = runpy.run_path('games/subgame/art-tool/models/bramblepost-later.py')
f, REFS, TOOLS = L['f'], L['REFS'], L['TOOLS']
ALL = ("The Unopened is the last foe of the story. It has grown out of one single letter that a mother never dared to open, and does not want to give it up. It is afraid, not wicked: it holds, it does not hunt. At the end it lets go. It must be grand, sad and beautiful, not horrible. "
       "It stands in the middle of a great post hall full of undelivered letters. Wine red and plum purple vines as thick as trunks, slick, with light on their backs, cream letters caught between them, blunt honey yellow thorns, dark small leaves, a few faded roses.")
SIZE = ("Seen from 3 to 25 metres, from slightly above, it fills half of the picture; the player also stands right beside it. The outline has to tell what it is about to do. In the game the texture is made smaller, to 512 x 512: large calm shapes, clear broad colours. "
        "Texture as JPEG of at most 1024 x 1024 and 300 KB; the whole file under 700 KB.")
B = {
 'm5-arm': (3000, 'idle, grow, wind-slam, slam, lie, rise, wind-sweep, sweep, hit, wilt',
  "One arm of the Unopened; the game shows it twice, left and right. A mighty root of a thicket: one vine as thick as a trunk, two or three thinner ones wound round it in a long spiral, tapering to a curled tip with a heavy knot of thorns before it, with which it slams and sweeps. Standing it is an S 6 metres high; lying flat it is 8.3 metres long. "
  "Six or seven cream letters with red seals are clamped between the vines, as if it kept them safe. On the inner side of the knot it is tender: rose coloured with a bud; that is where one strikes it while it lies. It has no face, but its way of moving is a gesture of holding.",
  "One mesh named 'arm' with one material 'body'. The vine is bent far by its 8 bones (standing in an S, lying straight): give it enough rings, spread the weights smoothly along its length, and check that nothing folds in or gets thin in grow, slam, lie, sweep and wilt."),
 'm5-heart': (4000, 'idle, wind-rain, rain, bow, open, hit, up, end',
  "The heart of the Unopened: the letter itself, grown to a closed envelope as large as a cart, 3 metres wide and 2.1 high, hanging in the air, held by vines all round like a treasure in arms. Warm cream paper with thickness, soft dents, worn corners, folds at the flap, an old stamp and a postmark (no readable words) on the front side beside the wax, faint tear stains. "
  "In the middle of the front the wax seal, 1 metre across, bright gold, with a post horn pressed into it: round, thick, with a poured rim. The vines cross over the corners, four long ends hang down and move; two big roses at the upper corners. The whole has nearly a face without having one: the flap as a brow, the seal as a mouth that keeps silent.",
  "Meshes: 'letter' (envelope and vines) and four states of the seal, of which the game shows only one at a time: 'wax-0' whole, 'wax-1' with one deep crack, 'wax-2' broken in many pieces that still hold together, 'wax-3' open: only a few pieces at the rim are left and the flap's edge is seen. All with one material 'body' and the same texture; the seal at most 350 triangles in each state. "
  "Behind the wax the paper must look finished. The bones that lift the flap, squeeze the vines and spread the ends keep their work: in 'rain' the flap opens a hand's breadth, in 'end' the vines let go one after another."),
}
write = L['write']
for name, (triangles, clips, what, parts) in B.items():
    write(name, {'what': what + '\n' + ALL + '\n' + f['WORLD'], 'size': SIZE, 'thin': '3 cm', 'gap': '12 mm', 'triangles': triangles, 'keep': L['KEEPS'].format(old=name, clips=clips, parts=parts),
          'sheet': ', and below it eight moments of the motions, each beside a grey figure 1.6 m high' + ('; also the four states of the seal' if name == 'm5-heart' else '')})
SHOTS = [
 ('m2-spark', 160, "The ball of light a bog lantern throws (0.17 m radius with a few small thorns and a short tail of flame behind, about 0.5 m long in all): a seed of honey yellow to white light in a loose twist of dark vine. Meshes as in the reference; two materials: 'eyes_shine' for the light, 'body' for the vine."),
 ('m4-page', 90, "A letter folded to a dart, 0.8 m long, flies along the same direction as in the reference: cream and lilac paper, airmail edge in teal and coral, a pink thorn at its tip, a red seal. The paper has thickness. Material 'body'."),
 ('m5-page', 60, "A folded letter that flies, 0.4 m: cream paper, wine red seal, a dark wine red back so that it is seen against the pale floor. Material 'body'."),
 ('m5-thorn', 250, "A ring of thorns that shoots out of the stone floor, 1.7 m radius, 1.5 m high, origin at the floor, its foot a little below: eight to ten strong curved thorn vines of different height leaning outward, wine red with honey yellow tips, two or three small torn letters speared low. Must read as 'do not stand here' in half a second and still be blunt enough for a children's book. Material 'body'."),
]
b = {'game': 'bramblepost', 'what': "Small things that the foes throw or raise, in an adventure about delivering lost letters. They are seen for one or two seconds at a time, in quick movement, from 2 to 12 metres: one glance has to be enough, so each has one strong form and strong light against dark.\n" + f['WORLD'],
     'size': "In the game the shared texture is made smaller, to 256 x 256: broad colours, no fine lines. Texture as JPEG of at most 512 x 512 and 80 KB.", 'thin': '12 mm', 'gap': '5 mm',
     'keep': "- The reference .glb files show role, size, origin and direction of every model: keep origin, direction and outer size within 5 percent. Same names for the meshes as there. No skeletons. All files share the same texture bytes. No transparency.",
     'models': [{'name': n, 'triangles': t, 'what': w} for n, t, w in SHOTS], 'refs': [f'bramblepost/assets/{n}.glb' for n, _, _ in SHOTS] + REFS + TOOLS[:4]}
with open('games/subgame/art-tool/models/foe-shots.json', 'w') as h: json.dump(b, h, indent=2, ensure_ascii=False)
print('arm, heart, foe-shots')

# Writes ../art-tool/manifests/unfallen-snow.json, the list of pictures for art-tool/draw.mjs.
# The thing itself comes first in every prompt, the style after it, then what must not be there.
import json, os
STYLE = ("Gouache and coloured pencil picture book illustration on slightly rough paper, soft overcast light from the upper left, calm clear shapes, "
         "muted palette of slate blue, moss green, old wood brown and cream, warm ochre accents. No outlines in black. No text, no letters, no logo, no border. "
         "Original design, not resembling any existing character or brand.")
NORED = " There is no red anywhere in the picture."
items = []
def add(name, size, prompt, **more): items.append({"name": name, "file": f"assets/{name}.png", "size": list(size), "prompt": prompt, **more})
def place(name, w, prompt): add(name, (w, 720), prompt + " Seen straight from the side like a wide theatre stage. The lowest third of the picture is a flat, plain, empty walkway from the left edge to the right edge, calm and free of objects. No people, no animals." + NORED, transparent=False)
ONLY = " Only this one figure, no scenery, no ground, no shadow, no other people or objects."
def hero(name, size, prompt): add(name, size, prompt + " Full figure seen in three-quarter view from the side, facing right, standing upright and still. The coat hides the legs completely: the figure ends at the straight lower hem of the coat, no legs, no feet, no shoes are visible." + ONLY, align="bottom")
def boot(name, size, prompt): add(name, size, prompt + " One single boot, exactly from the side, toe pointing right, sole flat. Only this one object." + NORED, density=2)
def folk(name, size, prompt): add(name, size, prompt + " Full figure from head to shoes, three-quarter view, facing right, standing still." + ONLY + NORED, align="bottom")
def foe(name, size, prompt, **more): add(name, size, prompt + " Facing left. One single creature or object, no scenery, no ground, no shadow, no people." + NORED, **more)
def face(name, prompt, ref=None): add(name, (360, 420), prompt + " Bust portrait from the chest up, three-quarter view, facing right, straight flat lower edge, plain empty transparent background. Only this one person.", align="bottom", **({"ref": ref, "refUse": "cast"} if ref else {}))

# ── places, chapter 1 ──
place("bg-house", 1440, "The inside of an old wooden workshop where knotted cords are kept: along the whole back wall high shelves with hundreds of small knotted cords hanging from pegs, a round iron stove with a kettle at the far left, a window with evening light, a workbench in the middle right, a wooden ladder up to an attic at the far right. Wooden floor boards.")
place("bg-village", 2160, "A small mountain village street in late autumn, one wide row: a wooden knot-house with a round attic window at the far left, low stone and timber cottages with moss roofs, a little well, a notice board, a stubble field with a wooden pole behind a fence, and a water mill with its wheel at the far right. Dark mountains far behind, one very tall white mountain among them. Bare grass, no snow in the village.")
place("bg-slope", 2160, "A wide mountain path through tall dark cedar trees. At the far left the ground is mossy and green beside a mossy boundary stone; from there to the right the ground, the roots and the branches are covered with old hard snow. Mist between the trunks, pale sky.")
place("bg-ferry", 2160, "An old river crossing in a snowy ravine: snowy bank with a tool shed at the left, then a long wooden plank bridge reaching from the left over a dark cold river to the right side of the picture, a tall weathered wooden bell frame without a bell standing right of the middle behind the bridge, misty cliffs behind. The bridge deck fills the whole lowest third from the middle to the right edge.")
add("bg-title", (1280, 720), "A small wooden house with one lit round attic window at the right on a hillside of dry autumn grass, dusk. Behind it an enormous white snow mountain fills the left and the middle, and above its peak an immense cloud of snow is hanging, held back, not falling. A single thin red thread runs from the lit window through the evening air to the top of the mountain. Large calm sky in the upper half. No people.", transparent=False)

# ── the company ──
hero("h-iori", (190, 300), "A serious seventeen-year-old village craftswoman with chin-length dark brown hair, a wooden knitting needle stuck behind one ear, a thick ochre yellow scarf, a long slate blue wool coat down to the ankles with a cream work apron over it. In her right hand she holds one very long pale wooden knitting needle like a walking staff. A thin bright red cord is tied round her left wrist, the only red in the picture.")
hero("h-doran", (230, 330), "A big broad-shouldered man of forty-one with a short grey-brown beard, tired kind eyes, a knitted moss green cap and a long heavy brown oilskin coat down to the ankles. He carries a large wooden post mallet on his shoulder.")
boot("boot-iori", (54, 60), "A sturdy dark brown laced ankle boot with a little cream wool at the top.")
boot("boot-doran", (66, 70), "A heavy worn black-brown leather work boot.")

folk("n-tove", (170, 250), "A small wiry old woman of seventy-five with white hair in a knot held by two needles, round spectacles, a grey shawl, a dark green dress and a cream apron, hands folded round a cup.")
folk("n-kit", (120, 180), "A nine-year-old village boy with tousled light brown hair, a missing front tooth, an oversized patched blue jacket and short boots.")
folk("n-bettan", (170, 250), "A thin old fisherman of eighty with a white moustache, a wide dark blue jersey, rubber boots and a fishing rod over his shoulder.")
folk("n-osk", (230, 270), "A cheerful round peddler with a curled moustache, a patchwork waistcoat and an enormous wooden back frame loaded with pots, rolls of cloth and coils of cord.")
folk("n-clerk", (160, 260), "A very neat young office clerk with a small smile, a pale grey uniform coat with silver buttons, a flat grey cap, a leather folder under the arm and small silver scissors on a chain.")
folk("n-hobb", (190, 270), "A stout miller of sixty dusted with flour, grey whiskers, rolled up sleeves, a flour-white apron over a brown shirt, twisting his cap in both hands.")
folk("n-marn", (170, 250), "A tall straight farmer woman of sixty with a grey braid, a dark blue headscarf, a brown skirt and folded arms, amused look.")

IORI = "Portrait of a serious seventeen-year-old craftswoman with chin-length dark brown hair, a wooden knitting needle behind one ear, a thick ochre yellow scarf and a slate blue wool coat. "
face("p-iori", IORI + "Calm, attentive expression.", "h-iori")
face("p-iori-sad", IORI + "Sad, eyes lowered, lips pressed together, no tears.", "h-iori")
face("p-iori-firm", IORI + "Determined expression, looking straight ahead, slightly raised chin.", "h-iori")
face("p-doran", "Portrait of a big man of forty-one with a short grey-brown beard, tired kind eyes, a knitted moss green cap and a heavy brown oilskin coat. Dry, closed expression.", "h-doran")
face("p-tove", "Portrait of a wiry old woman of seventy-five with white hair in a knot held by two needles, round spectacles, a grey shawl and a cream apron. Stern but fond.", "n-tove")
face("p-saya", "Portrait of a gentle woman of thirty-five with long dark brown hair loosely tied at the shoulder, laughter lines, a dark blue travelling cloak. She smiles although it is hard for her. A thin bright red cord lies over her fingers, the only red in the picture.")

# ── foes, chapter 1 ──
foe("f-looseend", (130, 110), "A small tangled ball of frayed grey-blue yarn with two tiny button eyes and three loose ends lifted like legs and a tail, a little lost.")
foe("f-strawman", (220, 270), "An old scarecrow walking by itself: a sack head with a stitched mouth and two dark holes for eyes, a torn straw hat, a faded blue farmer's jacket full of straw, long stick arms spread wide, a single wooden pole as leg, frayed cords hanging from the sleeves. Sad, not frightening.", align="bottom")
foe("f-lantern", (130, 170), "An old unlit brass hand lantern with a cracked glass, floating, two dim pale eyes behind the glass, a frayed grey cord hanging from its ring like a tail.")
foe("f-signpost", (190, 260), "A crooked wooden signpost that has come alive: one thick post with two blank arrow boards like arms pointing in wrong directions, a knothole face, roots like feet, moss and frayed cords.", align="bottom")
foe("f-ferrybell", (330, 340), "A huge old green bronze bell that has come alive, leaning forward, its dark mouth half open with a heavy clapper like a tongue, two pale lights for eyes, thick wet frayed ropes hanging from its crown like arms, river weed and drops of water.", align="bottom")

# ── the interface ──
add("ui-paper", (360, 240), "A sheet of thick cream handmade paper with soft deckled edges and a thin slate blue pencil line near the rim, a small stitched thread cross in each corner.", skin=[52, 46, 52, 46])
add("ui-button", (270, 92), "A cream linen cloth label with rounded corners, a fine slate blue running stitch along the rim, slightly darker lower edge.", skin=[44, 38, 44, 38])
add("ui-button-red", (270, 92), "A deep madder red felt label with rounded corners, a fine cream running stitch along the rim, slightly darker lower edge.", skin=[44, 38, 44, 38])
add("ui-bubble", (240, 140), "A rounded plate of dark slate blue slate stone with a thin light chalk line near the rim, slightly rough edge.", skin=[36, 34, 36, 34])
ICON = " One simple bold icon, readable when tiny, cream coloured with a slate blue shade. Only this one object."
add("i-hit", (48, 48), "A wooden mallet striking down diagonally." + ICON)
add("i-shield", (48, 48), "A round wooden shield seen from the front." + ICON)
add("i-mend", (48, 48), "A sewing needle with a loop of thread forming a heart." + ICON)
add("i-word", (48, 48), "A speech bubble with a small knot of cord in its middle." + ICON)
add("i-snag", (48, 48), "Small open scissors." + ICON)
add("i-rest", (48, 48), "A small crescent moon." + ICON)
add("knot", (56, 56), "One single tight decorative knot of thick bright red cord, round and symmetric, seen from the front. Only this one object.")
add("knot-empty", (56, 56), "One single loose open loop of thin grey cord, round, seen from the front. Only this one object." + NORED)
add("cord", (620, 40), "One single long straight horizontal bright red wool cord, reaching from the left edge to the right edge, a few fine loose fibres. Only this one cord.", thin=True)
add("wrist", (420, 420), "A young person's left forearm and open hand seen from above, slate blue wool sleeve pushed back, a thin bright red cord tied round the wrist with a small careful knot; fibres of the cord are fraying, and its free end floats up and pulls towards the upper right as if drawn by something. Only the arm and the cord, nothing else.")

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..', 'art-tool', 'manifests', 'unfallen-snow.json')
json.dump({"game": "unfallen-snow", "style": STYLE, "items": items}, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'pictures')

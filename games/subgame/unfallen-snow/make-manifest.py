# Writes ../art-tool/manifests/unfallen-snow.json, the list of pictures for art-tool/draw.mjs.
# The thing itself comes first in every prompt, the style after it, then what must not be there.
import json, os
STYLE = ("Gouache and coloured pencil picture book illustration on slightly rough paper, soft overcast light from the upper left, calm clear shapes, "
         "muted palette of slate blue, moss green, old wood brown and cream, warm ochre accents. No outlines in black. No text, no letters, no logo, no border. "
         "Original design, not resembling any existing character or brand.")
NORED = " There is no red anywhere in the picture."
items = []
def add(name, size, prompt, **more): items.append({"name": name, "file": f"assets/{name}.png", "size": list(size), "prompt": prompt, **more})
def place(name, w, prompt, ground="bare trodden earth"): add(name, (w, 720), prompt + f" Seen straight from the side like a wide theatre stage. The lowest third of the picture is a flat, plain, empty walkway of {ground}, from the left edge to the right edge, calm and free of objects. No people, no animals." + NORED, transparent=False)
ONLY = " Only this one figure, no scenery, no ground, no shadow, no other people or objects."
def hero(name, size, prompt): add(name, size, prompt + " Full figure seen in three-quarter view from the side, facing right, standing upright and still. The coat hides the legs completely: the figure ends at the straight lower hem of the coat, no legs, no feet, no shoes are visible." + ONLY, align="bottom")
def boot(name, size, prompt): add(name, size, prompt + " One single boot, exactly from the side, toe pointing right, sole flat. Only this one object." + NORED, density=2)
def folk(name, size, prompt): add(name, size, prompt + " Full figure from head to shoes, three-quarter view, facing right, standing still." + ONLY + NORED, align="bottom")
def foe(name, size, prompt, **more): add(name, size, prompt + " Facing left. One single creature or object, no scenery, no ground, no shadow, no people." + NORED, **more)
def face(name, prompt, ref=None): add(name, (360, 420), prompt + " Bust portrait from the chest up, three-quarter view, facing right, straight flat lower edge, plain empty transparent background. Only this one person.", align="bottom", **({"ref": ref, "refUse": "cast"} if ref else {}))

# ── places, chapter 1 ──
place("bg-house", 1440, "The inside of an old wooden workshop where knotted cords are kept: along the whole back wall high shelves with hundreds of small knotted cords hanging from pegs, a round iron stove with a kettle at the far left, a window with evening light, a workbench in the middle right, a wooden ladder up to an attic at the far right. Wooden floor boards.", "wooden floor boards")
place("bg-village", 2160, "A small mountain village street in late autumn, one wide row: a wooden knot-house with a round attic window at the far left, low stone and timber cottages with moss roofs, a little well, a notice board, a stubble field with a wooden pole behind a fence, and a water mill with its wheel at the far right. Dark mountains far behind, one very tall white mountain among them. Bare grass, no snow in the village.")
place("bg-slope", 2160, "A wide mountain path through tall dark cedar trees. At the far left the bank is mossy and green beside a mossy boundary stone; from there to the right the bank, the roots and the branches are covered with old hard snow. Mist between the trunks, pale sky.", "dark earth and moss at the far left, which soon turns into trodden pale blue-white snow for all the rest")
place("bg-ferry", 2160, "The broad deck of an old wooden river bridge, the viewer stands on the bridge itself and looks across it. Directly behind the deck runs a low wooden railing with snow on it, behind the railing lies a wide dark cold river, and beyond it misty snowy cliffs. At the far left, behind the railing, a snowy bank with an open tool shed. Right of the middle a tall weathered wooden bell frame without a bell stands on the edge of the deck. At the far right bridge and railing disappear in thick white mist.", "thick weathered grey-brown bridge planks laid side by side, a little snow in the cracks")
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

# ── the other two of the company ──
hero("h-piri", (180, 290), "A small quick young woman of nineteen with short messy copper brown hair under a knitted moss green hood, a sly half smile, a patched long green coat with very many pockets down to the ankles, a bandolier of thread spools across the chest and brass thimbles on all fingers of one hand.")
hero("h-pell", (230, 330), "An empty old-fashioned postman's overcoat that walks by itself, nobody is inside it: a long dark violet-grey greatcoat with brass buttons and a short shoulder cape, the raised collar is hollow and dark, a flat postman's cap floats a little above the empty collar where a head would be, two pale friendly lights glow softly in the darkness under the cap, empty white gloves hang at the ends of the sleeves, a big worn leather mail bag across the front.")
boot("boot-piri", (50, 58), "A small worn green-brown leather ankle boot with a loose lace.")
boot("boot-pell", (64, 66), "An old polished black postman's boot, hollow and empty.")
face("p-piri", "Portrait of a small quick young woman of nineteen with short messy copper brown hair under a knitted moss green hood, a green patched coat and a bandolier of thread spools. Sly, cheerful half smile, one eyebrow raised.", "h-piri")
face("p-piri-sad", "Portrait of a small quick young woman of nineteen with short messy copper brown hair under a knitted moss green hood, a green patched coat and a bandolier of thread spools. She looks away, ashamed, no smile.", "h-piri")
face("p-pell", "Portrait of an empty postman's overcoat, nobody inside: raised hollow dark collar with brass buttons and a short shoulder cape in dark violet-grey, a flat postman's cap floating above it, two pale friendly lights glowing in the darkness under the cap like eyes.", "h-pell")

# ── chapter 2 ──
place("bg-threeford", 2160, "One wide row of a busy small river town in the first snow: tall narrow timber houses with steep snowy roofs standing on wooden posts, a stone office building with a wide staircase at the far left, a baker's stall with a glowing stone oven, a blue house, a big old wooden house with an empty carved sign of a knot in the middle, a market stall roof, two small identical houses side by side with open windows, and a wooden town gate to the north at the far right. River with moored boats glimpsed between the houses.", "trodden snow over grey cobblestones")
place("bg-ansel", 1440, "The inside of a very large old wooden hall whose back wall is covered from floor to ceiling with shelves and rows of hundreds of bare empty wooden pegs, nothing hangs on any of them, a rolling ladder, a tall window with pale winter light at the right, two small coat hooks beside the window, a tidy empty table.", "old wooden floor boards")
place("bg-loft", 1440, "The inside of an old wooden ferry store under a sloping roof at night: sacks and torn fishing nets, a small bed of sacks at the left middle, an open round hatch with moonlight and falling snow, a wooden hoist with a rope and a small door at the far right, one small lantern.", "rough old wooden floor boards")
place("bg-office", 2160, "The inside of a long, very tidy town office at night lit by a few green shaded lamps: a wall of hundreds of small wooden drawers, a long counter, tall baskets full of cut pale threads, an old leather glove pinned to a post, and right of the middle an enormous wooden spinning wheel twisting pale grey threads into one thick grey rope. High shelves with big brown books at the far right. Moonlight from high windows.", "clean dark polished floor boards")
folk("n-queue", (170, 262), "A plump cheerful townsman of forty in a brown winter coat and a round fur cap, holding a small knotted grey cord carefully in front of him with both hands like something heavy.")
folk("n-baker", (180, 256), "A warm-hearted baker woman of fifty-five with strong bare forearms dusted with flour, a cream headscarf, a big cream apron over a brown dress, a puzzled friendly look, hands moving as if kneading.")
folk("n-couple", (260, 268), "Two people, a husband and a wife of about sixty, standing politely a step apart and facing each other a little, he bows with his hat in his hand, she in a dark blue coat, both wear the same mended grey gloves.", )
folk("n-sister", (150, 240), "A tiny very upright old lady of seventy-five in a lavender grey dress with a white lace collar, white hair in a high bun, lips pressed together.")
folk("n-ansel", (180, 262), "A tall stooped gentle old craftsman of eighty with a long white beard, a round felt cap, a grey smock and empty hands held in front of him with the fingers lightly bent as if holding a thread. He smiles without a care.")
face("p-corvin", "Portrait of a calm tired gentleman of forty-eight with neatly combed black hair, grey at the temples, dark rings under kind intelligent eyes, a high-collared pale grey uniform coat with silver buttons.")
foe("f-snippet", (140, 120), "A small flying creature made of an old pair of iron tailor's scissors: the open blades are its beak, the two finger rings are its round eyes, two small tufts of cut grey thread are its wings.")
foe("f-stamptoad", (180, 150), "A fat sulky toad made of a big wooden rubber stamp and a dark blue ink pad: the stamp handle is its round back, the ink pad is its wide mouth, ink drips.", align="bottom")
foe("f-coatstand", (220, 280), "An old wooden coat stand come alive: a thin tall pole with curved arms raised like antlers, a forgotten grey coat and scarf hanging from it so that it looks like a hunched waiting person, three curved feet.", align="bottom")
foe("f-shears", (380, 350), "An enormous old iron cutting machine come alive: a pair of gigantic upright shears with open blades like a tall beak, mounted on a heavy wooden frame with two iron wheels and brass gauges that look like calm eyes, cut threads hanging from the frame.", align="bottom")

# ── chapter 3 ──
place("bg-flat", 2160, "An endless flat white snow plain under a heavy grey sky, one line of tall thin wooden marker poles leading away into the haze, in the middle right a small old weathered post station house of grey wood with a snowy roof, a door and one warmly lit window, a lone slate blue letter box on a post some way to the left of the house. Fine drifting snow far behind. The ground is even, firm snow.", "firm even blue-white snow")
place("bg-station", 1440, "The inside of an old wooden country post office lit by one warm oil lamp: the back wall is one enormous rack of wooden pigeonholes full of neat bundles of blank envelopes, tidy stacks of blank envelopes up to the ceiling, a low iron stove with a kettle and an armchair at the left, a blue wooden box in the middle right, a long counter with rows of tied brown parcels at the right, one empty iron coat hook beside the door.", "worn wooden floor boards")
place("bg-wall", 1440, "A clear winter night on a snow plain: a long high wall built of packed snow blocks runs along the whole back, strengthened with wooden posts, a small campfire with a kettle in a sheltered corner at the left middle, blankets beside it, at the far right the wall has a wide gap through which the dark blue plain and one tiny lit window far away can be seen. Stars.", "firm blue-white snow at night")
folk("n-marit", (190, 262), "A sturdy old farmer woman of seventy in a thick grey-brown fur-lined coat, a dark blue knitted headscarf, big mittens, a rope over one shoulder for pulling a sledge, weathered sceptical face.")
folk("n-aldo", (180, 240), "A tiny bent friendly man of ninety with very pale milky eyes, a few white hairs, a big grey cardigan, a scarf striped in ochre and slate blue round his neck, both hands on a walking stick.")
foe("f-milestone", (150, 150), "An old round-topped grey granite milestone that walks on two short stone feet, blank front without any writing, a tired patient face formed by cracks, snow and moss on its head.", align="bottom")
foe("f-kite", (170, 190), "An old diamond-shaped paper kite come alive, faded ochre and slate blue, patched, two worried painted eyes, a long tail of paper bows, a torn loose string, floating.")
foe("f-lateletters", (190, 170), "A whirling flock of old blank envelopes that together form the shape of a hurried bird, tied loosely with grey string, floating.")
foe("f-snowman", (330, 340), "A gigantic old snowman grown out of a wall of packed snow blocks, stooped and gentle, coal lumps for eyes, one missing, long bare branches for arms, the bleached white ragged rest of a knitted scarf round its neck, icicles, seated weight, sad and patient, not frightening.", align="bottom")

# ── the interface ──
add("ui-paper", (360, 240), "A sheet of thick cream handmade paper with soft deckled edges and a thin slate blue pencil line near the rim, a small stitched thread cross in each corner.", skin=[52, 46, 52, 46])
add("ui-button", (270, 92), "A cream linen cloth label with rounded corners, a fine slate blue running stitch along the rim, slightly darker lower edge.", skin=[44, 38, 44, 38])
add("ui-button-red", (270, 92), "A deep madder red felt label with rounded corners, a fine cream running stitch along the rim, slightly darker lower edge.", skin=[44, 38, 44, 38])
add("ui-bubble", (240, 140), "A plain rounded plate of smooth dark slate blue stone, seen exactly from the front, one single thin light chalk line close to the rim, nothing else on it: no flowers, no leaves, no corner ornaments, completely empty.", skin=[36, 34, 36, 34])
ICON = " One simple bold icon, readable when tiny, cream coloured with a slate blue shade. Only this one object."
add("i-hit", (48, 48), "A wooden mallet striking down diagonally." + ICON)
add("i-shield", (48, 48), "A round wooden shield seen from the front." + ICON)
add("i-mend", (48, 48), "A sewing needle with a loop of thread forming a heart." + ICON)
add("i-word", (48, 48), "A speech bubble with a small knot of cord in its middle." + ICON)
add("i-snag", (48, 48), "Small open scissors." + ICON)
add("i-rest", (48, 48), "A small crescent moon." + ICON)
add("knot", (56, 56), "One single tight decorative knot of thick bright red cord, round and symmetric, seen from the front. Only this one object.")
add("knot-empty", (56, 56), "One single loose open ring of thick pale cream wool cord, round, seen from the front, clearly readable when tiny. Only this one object." + NORED)
add("cord", (620, 40), "One single long straight horizontal bright red wool cord, reaching from the left edge to the right edge, a few fine loose fibres. Only this one cord.", thin=True)
add("wrist", (420, 420), "A young person's left forearm and open hand seen from above, slate blue wool sleeve pushed back, a thin bright red cord tied round the wrist with a small careful knot; fibres of the cord are fraying, and its free end floats up and pulls towards the upper right as if drawn by something. Only the arm and the cord, nothing else.")

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..', 'art-tool', 'manifests', 'unfallen-snow.json')
json.dump({"game": "unfallen-snow", "style": STYLE, "items": items}, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'pictures')

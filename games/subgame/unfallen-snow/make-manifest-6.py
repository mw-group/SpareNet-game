# Writes ../art-tool/manifests/unfallen-snow-6.json: the pictures of chapter 6 and the epilogue.
# Same style and same manner as make-manifest.py. The files land in the assets folder of the game itself.
# The entries of KNOWN are drawn already; they stand here because a new picture can only refer to one of its own list
# (their originals are copied into art-tool/build/unfallen-snow-6/ before drawing).
import json, os, re
here = os.path.dirname(os.path.abspath(__file__))
STYLE = re.search(r'STYLE = \((.*?)\)\nNORED', open(os.path.join(here, 'make-manifest.py'), encoding='utf8').read(), re.S).group(1)
STYLE = eval('(' + STYLE + ')')
NORED = " There is no red anywhere in the picture."
ONLY = " Only this one figure, no scenery, no ground, no shadow, no other people or objects."
items = []
def add(name, size, prompt, **more): items.append({"name": name, "file": f"../unfallen-snow/assets/{name}.png", "size": list(size), "prompt": prompt, **more})
def place(name, w, prompt, ground, **more): add(name, (w, 720), prompt + f" Seen straight from the side like a wide theatre stage. The lowest third of the picture is a flat, plain, empty walkway of {ground}, from the left edge to the right edge, calm and free of objects. No people, no animals." + NORED, transparent=False, **more)
def hero(name, size, prompt, **more): add(name, size, prompt + " Full figure seen in three-quarter view from the side, facing right, standing upright and still. The coat hides the legs completely: the figure ends at the straight lower hem of the coat, no legs, no feet, no shoes are visible." + ONLY, align="bottom", **more)
def boot(name, size, prompt): add(name, size, prompt + " One single boot, exactly from the side, toe pointing right, sole flat. Only this one object." + NORED, density=2)
def foe(name, size, prompt, **more): add(name, size, prompt + " Facing left. One single creature or object, no scenery, no ground, no shadow." + NORED, **more)
def face(name, prompt, ref=None): add(name, (360, 420), prompt + " Bust portrait from the chest up, three-quarter view, facing right, straight flat lower edge, plain empty transparent background. Only this one person.", align="bottom", **({"ref": ref, "refUse": "cast"} if ref else {}))

KNOWN = {"p-saya": (360, 420), "p-corvin": (360, 420), "bg-village": (2160, 720)}
for name, size in KNOWN.items(): add(name, size, "Drawn already.", transparent=not name.startswith("bg-"))

# ── places ──
place("bg-stairs", 2160, "High on an enormous white mountain at early morning: behind the walkway very wide old stone steps, half buried in deep blue-white snow, climb slowly from the lower left to the upper right between snow-laden rocks; at the far left an old stone gate, here and there a leaning wooden rail post with a frayed pale cord, at the far right the dark blue entrance of an ice cave. Low over everything the flat underside of an immense heavy motionless snow cloud fills the whole sky, pale grey and soft.", "firm smooth blue-white snow")
place("bg-corridor", 2160, "The inside of a long high corridor of clear old ice, blue and pale green light falling through the ice from above: smooth ice walls like tall windows, and deep inside the ice hang hundreds of thin pale threads and small knots, frozen while drifting; a few smooth icicles from the ceiling, an ice bench at the left middle, a wide bright opening with white daylight at the far right.", "smooth milky ice")
place("bg-hut", 1440, "The inside of a very small old wooden mountain hut with walls frosted white, calm cold daylight: on all walls narrow shelves up to the ceiling with thousands of tiny thumb-high figures made of snow, neatly side by side, in the middle a small wooden table with one candle and two chairs facing each other, one ordinary chair and one very high chair, a small square window full of white light at the left, a low wooden door at the far right.", "pale frosted wooden floor boards")
place("bg-summit", 1440, "The broad flat top of an enormous snow mountain, open to all sides, far blue mountain ranges and tiny valleys deep below in clear morning light at the horizon; at the far left a very small snowed-in wooden hut. The upper half of the picture is only calm pale empty sky.", "clean smooth untouched snow")
place("bg-attic", 1440, "The inside of a small cosy attic room under a sloping roof with old beams: a big round window in the middle through which soft falling snow and a pale evening sky are seen, below it a child's narrow bed with a patchwork blanket in ochre and slate blue, a small wooden chair beside it, a shelf with a wooden toy sledge and balls of wool, an iron coat hook on the slope of the roof, a warm oil lamp, the upper end of a ladder at the far left.", "old warm wooden floor boards")
place("bg-white", 2160, "The very same village street in the early morning after the first snowfall: every roof, fence, the well and the mill wheel carry a soft thin layer of fresh snow, warm light in the windows, a pale rose and blue clear sky, the tall mountain far behind is clear and has no cloud above it.", "fresh thin white snow without any footprint", ref="bg-village", refUse="same")
place("bg-autumn", 2160, "A mountain path between tall cedar trees on a bright late autumn day, golden light between the trunks, mossy green bank, ochre and copper coloured leaves on the ground, dry grass; no snow at all on the path. At the far left a mossy boundary stone. Between the trees at the right one sees far away an enormous white mountain under a wide clear blue sky without a cloud.", "dark earth with moss and a few golden leaves")

# ── people ──
hero("h-saya", (180, 296), "The same gentle woman of thirty-five: long dark brown hair loosely tied at the shoulder, a dark blue travelling cloak with its hood down, reaching to the ankles, one hand holding the cloak closed. She smiles a little, very tired." + NORED, ref="p-saya", refUse="cast")
boot("boot-saya", (52, 58), "A small worn dark brown laced travelling boot with a little frost on the toe.")
hero("h-corvin", (190, 312), "The same tall gentleman of forty-eight: combed black hair, grey at the temples, short grey beard, a long high-collared pale grey uniform coat with silver buttons down to the ankles, empty hands hanging at his sides." + NORED, ref="p-corvin", refUse="cast")
boot("boot-corvin", (62, 64), "A polished black leather officer's boot with snow on the toe.")
add("n-winter", (200, 360), "Winter as a person: a child of about nine, but as tall as a door, very slender, calm round pale face, large dark blue eyes, white hair like fresh snow falling to the shoulders, a very long plain robe of white and pale blue felt that lies on the floor all round, long sleeves that hide the hands, a small knitted grey woollen shawl much too small for him round his shoulders. Friendly, slow, a little shy. Full figure, three-quarter view, facing right, standing still." + ONLY + NORED, align="bottom")
WINTER = "Portrait of Winter as a person: a calm child of about nine with a round very pale face, large dark blue eyes, white hair like fresh snow falling to the shoulders, a plain robe of white and pale blue felt and a small knitted grey woollen shawl. "
face("p-winter", WINTER + "Quiet, serious, attentive, very tired eyes." + NORED)
face("p-winter-glad", WINTER + "The very first careful smile, eyes a little wider, surprised by himself." + NORED, "p-winter")
face("p-corvin-sad", "The same gentleman, his hair in disorder with snow in it, the collar open. His eyes are closed and he has bowed his head, exhausted, all the composure gone." + NORED, "p-corvin")
face("p-saya-glad", "The same woman at home without her cloak, in a simple moss green dress, a warm wide smile, wet shining eyes, lamp light on her face." + NORED, "p-saya")
add("n-pellrest", (220, 300), "An old wooden chair, and over its back hangs, neatly put down, an empty old-fashioned dark violet-grey postman's greatcoat with brass buttons and a short shoulder cape, its sleeves folded in the lap of the chair, a flat postman's cap laid on the seat. Only a coat, peaceful, no face, no lights. Three-quarter view, facing right. Only this one object, no scenery, no ground, no shadow, no people." + NORED, align="bottom")

# ── what is met on the way ──
foe("f-sledge", (210, 150), "An old wooden children's sledge come alive: upturned curved runners like the horns of a goat, two eager knothole eyes at the front, a frayed grey pulling cord like a tail, a little snow on it.", align="bottom")
foe("f-shovel", (150, 240), "An old wooden snow shovel come alive, standing upright by itself on its broad worn blade, a tired friendly face in the grain of the blade, a grey woollen glove forgotten on the handle, a frayed cord round the grip.", align="bottom")
foe("f-strand", (180, 130), "A thick frayed strand of many twisted pale grey cords, floating in the air in a loose curve like a blind snake, its open end spread like a hand with many thin fingers.")
foe("f-greatrope", (400, 360), "One gigantic rope as thick as a tree, twisted out of ten thousand pale grey and cream cords, rearing up in heavy coils like a resting serpent without head or face; countless small untied knots stick out of it, and in the innermost coil a tall gentleman with black hair in a pale grey uniform coat is held fast by the chest and arms, his head bowed, unharmed, like someone asleep standing.", align="bottom")

# ── the last trial ──
add("x-snow", (1400, 460), "One immense heavy mass of falling snow like a wide rolling wave seen from the front: soft round billows of white and pale blue at the lower edge, dense and white above, reaching from the left edge to the right edge, straight at the top. Only this one snow mass, no ground, no people." + NORED, align="top")
add("x-newknot", (150, 150), "One single beautiful round knot, tied from one bright red cord and one snow white cord together, symmetric, seen from the front. Only this one object.")

out = os.path.join(here, '..', 'art-tool', 'manifests', 'unfallen-snow-6.json')
json.dump({"game": "unfallen-snow-6", "style": STYLE, "items": items}, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(items), 'pictures')

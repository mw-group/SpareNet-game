# Writes ../art-tool/manifests/small-weather.json, the list of pictures for art-tool/draw.mjs.
# The thing itself comes first in every prompt, the style after it, then what must not be there.
import json, os
STYLE = ("Soft pastel chalk and gouache picture for a gentle phone game, lightly grained paper, big rounded simple shapes, soft daylight from the upper left, "
         "palette of cornflower blue, cream, butter yellow, coral pink and pale teal. No black outlines. No text, no letters, no logo, no border. "
         "Original design, not resembling any existing character or brand.")
ONLY = " Only this one object, no scenery, no ground, no shadow, no other objects."
items = []
def add(name, size, prompt, **more): items.append({"name": name, "file": f"assets/{name}.png", "size": list(size), "prompt": prompt, **more})
def view(name, prompt, **more): add(name, (720, 1280), prompt + " No people, no animals, no cloud with a face.", transparent=False, **more)
def body(name, size, prompt): add(name, size, prompt + " A plump rounded cloud creature seen from the front, without any face: no eyes, no mouth; its front middle is smooth, light and empty, because a face will be laid over it. Soft but clear rim, readable at once as one shape." + ONLY)
def bit(name, size, prompt, **more): add(name, size, prompt + ONLY, **more)
def face(name, prompt): add(name, (300, 340), prompt + " Bust portrait from the chest up, three-quarter view, facing right, straight flat lower edge, plain empty transparent background. Only this one figure.", align="bottom")

# ── the room and the places ──
view("bg-room", "A small cosy attic room seen straight from the front: in the upper two thirds one very wide open window with pale wooden frame and thin cream curtains drawn far aside, outside it a big calm pale blue sky, low down the roofs and chimneys of a little town and a round green mountain shaped like the brim of a hat; below the window a broad wooden window sill, under it a plain cream plank wall. The sky takes up the whole middle and is empty and calm. The lowest quarter is a plain warm wooden floor with a round teal rug, empty.")
view("bg-night", "The same attic room and window at night: the sky deep cornflower blue with a few small stars, a few yellow windows in the town, the room in soft blue dusk light with a warm small lamp glow at the right edge.", ref="bg-room", refUse="same")
view("bg-meadow", "A tall view over a wide green summer meadow with flowers at the bottom, a small windmill and hedges, above it a very big empty pale sky that fills three quarters of the picture.")
view("bg-harbour", "A tall view over a small harbour with sailing boats, a quay with ropes and a striped lighthouse at the bottom, a dark teal sea behind, above it a very big empty windy pale sky that fills three quarters of the picture.")
view("bg-town", "A tall view over the crowded warm red and cream roofs of a little town with many smoking chimneys, a bakery and washing lines at the bottom, above it a very big empty butter yellow afternoon sky that fills three quarters of the picture.")
view("bg-hill", "A tall view of a high mountain pass with grey rocks, a last patch of snow, thin fir trees and a wooden weather hut at the bottom, above it a very big empty clear cold blue sky that fills three quarters of the picture.")
view("bg-title", "A small town of cream houses with coral roofs at the foot of a round green mountain shaped like the brim of a hat, early morning; in front at the bottom the open attic window of one house with a potted plant on the sill. The sky above is very big, calm and empty, going from pale teal to butter yellow, and fills two thirds of the picture.")

# ── the cloud ──
body("c-wisp", (260, 200), "A very small fluffy newborn cloud of only four little puffs, creamy white with a pale blue lower rim, one tiny curl on top.")
body("c-plain", (340, 260), "A young round cloud of six soft puffs, creamy white with a pale blue lower rim, two curls on top.")
body("c-warm", (340, 260), "A young wide cloud, much broader than tall, of seven soft puffs side by side in warm rose, peach and butter yellow, like a cloud in evening sun, its top edge made of three equal low bumps, no curl and no point on top.")
body("c-cold", (340, 260), "A young round cloud of six soft puffs in pale ice blue and white, its rim set with small frost crystals, two small icicles hanging below.")
body("c-wet", (340, 260), "A young round heavy cloud of six soft puffs in cornflower blue grey, sagging a little at the bottom, a few big drops hanging from its lower rim.")
body("c-wild", (340, 260), "A young cloud of tousled lavender grey puffs, its tips all blown up and to the side like ruffled hair, two small swirls at the sides.")
G = (420, 330)
body("w-fair", G, "A big friendly fair-weather cloud like a sheep, bright creamy white small round puffs all over, a thin golden sunlit rim.")
body("w-rain", G, "A big soft spring rain cloud in light grey blue with a fresh pale green lower rim, fine threads of rain hanging below like a fringe.")
body("w-thunder", G, "A big towering summer thundercloud, piled up high in dark slate violet with warm butter yellow light inside its folds, a small yellow lightning bolt at each side.")
body("w-snow", G, "A big round snow cloud, thick and white like a down quilt with pale blue shadows, large soft snowflakes sitting on its rim.")
body("w-fog", G, "A big low wide fog cloud in pearl grey, soft layers like folded veils that fade out into thin streamers at both sides.")
body("w-wind", G, "A slender fast wind cloud in pale teal and white, drawn out to the left into three long curling tails.")
body("w-glow", G, "A big calm evening cloud in layers of coral pink, apricot and gold with a violet lower rim, as at sunset.")
body("w-hail", G, "A big knobbly hail cloud in cool blue grey, hard round puffs like pebbles, white round hailstones stuck in its lower rim, a stubborn sturdy shape.")
body("w-frost", G, "A slim elegant cloud in silvery white and ice blue, its rim made of fine glittering ice needles and small star crystals.")
body("w-storm", G, "A compact round whirling storm cloud in dark teal and slate blue, wound up like a snail shell round its middle, short tousled arms all round.")
body("w-rainbow", G, "A big bright white cloud with a complete soft rainbow rising in an arch from its left side over its top to its right side, a few drops of light below.")
body("w-stars", G, "A thin transparent looking night cloud in deep blue and violet, little golden stars shining through it, a slim golden crescent moon resting on its top.")
# Faces are put together from these.
bit("e-open", (44, 56), "One single simple cartoon eye: a tall dark navy blue oval with one small round white highlight at the upper left.")
bit("e-glad", (56, 36), "One single simple closed happy cartoon eye: one thick dark navy blue arc, curved upwards like a small hill, round ends.")
bit("e-sleep", (56, 32), "One single simple closed sleeping cartoon eye: one thick dark navy blue arc, curved downwards like a small bowl, round ends.")
bit("e-cross", (56, 44), "One single simple cartoon eye that is squeezed shut in a sulk: a thick dark navy blue angle mark like the sign > with round ends.")
bit("m-smile", (52, 28), "One single simple small cartoon mouth, smiling: one thick dark navy blue arc curved downwards like a bowl, round ends.")
bit("m-open", (56, 48), "One single simple small cartoon mouth, wide open with joy: a dark navy blue half circle, flat side up, with a coral pink tongue.")
bit("m-oh", (32, 38), "One single simple small cartoon mouth in surprise: a small dark navy blue upright oval with a coral pink inside.")
bit("m-sad", (52, 28), "One single simple small cartoon mouth, sad: one thick dark navy blue arc curved upwards like a small hill, round ends.")
bit("m-wave", (60, 26), "One single simple small cartoon mouth, unsure: one thick dark navy blue wavy line, round ends.")
bit("cheek", (64, 44), "One soft blurred oval spot of coral pink pastel chalk, like a blushing cheek.")

# ── things ──
F = (150, 150)
bit("f-dew", F, "A small glass bowl full of clear morning dew drops on a green leaf.")
bit("f-tea", F, "A round teal teacup with steam curling up from it in one big soft swirl.")
bit("f-candle", F, "A short fat butter yellow candle in a tin holder with a warm calm flame.")
bit("f-ice", F, "Three clear pale blue icicles tied together with a cream ribbon like a bunch of carrots.")
bit("f-fizz", F, "A glass bottle of coral pink fizzy lemonade with big bubbles jumping out of its neck.")
bit("f-camomile", F, "A small cream bowl of dried camomile flowers with a wooden spoon.")
bit("i-food", F, "A cream porcelain bowl with a small silver spoon and a folded teal napkin.")
bit("i-walk", F, "A small wooden reel with a long loose cream ribbon, like a lead for a kite.")
bit("i-music", F, "A small open wooden music box with a brass crank and a brass cylinder.")
bit("i-stroke", F, "One open friendly hand, palm down, in a teal knitted sleeve, seen from the side as if stroking something.")
bit("i-alone", F, "A small open window with a cream curtain blowing out of it.")
bit("i-book", F, "A thick closed cornflower blue book with a golden sun and a white cloud on its cover and a coral ribbon.")
C = (90, 90)
bit("k-sun", C, "One round golden drop of sunlight with short soft rays.")
bit("k-frost", C, "One single six-armed pale blue snow crystal, thick simple arms.")
bit("k-dew", C, "One single big clear blue water drop with a white highlight.")
bit("k-ember", C, "One single small glowing orange ember, like a tiny soft coal, with a warm rim.")
bit("k-gust", C, "One single white and teal swirl of wind, a thick simple spiral.")
bit("k-feather", C, "One single soft cream down feather, curved.")
bit("k-note", C, "One single golden musical note, thick and round.")
K = (130, 130)
bit("s-kite", K, "A small mended diamond-shaped paper kite in coral and cream with a short tail of bows.")
bit("s-peg", K, "A big old wooden clothes peg with a tiny white cloth bow.")
bit("s-button", K, "One shiny silver coat button beside one black crow feather, tied together with thread.")
bit("s-compass", K, "An old brass ship's compass with open lid.")
bit("s-glass", K, "An old brass barometer with a round white dial without numbers and a blue needle.")

# ── people ──
face("p-quill", "A slim woman of seventy with short white hair, round glasses pushed up on her forehead, a cornflower blue raincoat and a pencil behind her ear, attentive amused look.")
face("p-tam", "A boy of nine with freckles, messy ginger hair, a coral striped jumper with a patch on the elbow and a ball of string in his hand, eager look.")
face("p-rook", "A broad woman of fifty with a yellow headscarf, rosy cheeks, rolled up sleeves, a cream apron with clothes pegs clipped along its edge, one hand on her hip.")
face("p-low", "A heavy old sea captain of seventy-five with a grey beard, a dark teal seaman's jacket, a knitted cap, a kind and worried look.")
face("p-soot", "A small tidy crow with blue black feathers, a tilted head, bright clever eyes and a silver button held in its beak.")

# ── endings ──
E = " A quiet wide picture, full of light and feeling, the lower quarter calm and simple because words will stand there."
view("z-fair", "A sunny early summer day over the little town with coral roofs below the round green mountain: a clear blue sky with many small white clouds like a flock of sheep, their shadows wandering over the hills." + E)
view("z-rain", "Fine soft spring rain over the little town with coral roofs and its gardens: fresh pale green trees, wet shining roofs, rings in a pond, light grey sky with one bright gap." + E)
view("z-thunder", "A mighty summer thundercloud piled up high over yellow wheat fields and a tiny town in the evening, lit gold from the side, one distant bolt of lightning, dark violet sky, warm and grand, not frightening." + E)
view("z-snow", "Thick quiet snow falling at dusk on the little town with coral roofs, deep snow on the roofs, warm yellow windows, footprints in a lane." + E)
view("z-fog", "Morning fog in the valley: only the church tower, a few chimneys and tree tops look out of a soft pearl grey sea of mist, a pale round sun behind it." + E)
view("z-wind", "A bright windy autumn day on a hill above the sea: bent grass, flying leaves, washing and one coral kite high up in a racing sky with long torn clouds." + E)
view("z-glow", "A great sunset over the harbour: coral, apricot and gold clouds in long layers, mirrored in calm water, small boats dark against it." + E)
view("z-hail", "White hailstones bouncing on a village lane and in overturned buckets, dark blue grey sky with sunlight breaking in from the side, green leaves shining, cheerful and wild." + E)
view("z-frost", "A very clear freezing morning on the mountain: millions of tiny ice crystals glitter and float in low golden sunlight, white frosted fir trees, pale blue shadows." + E)
view("z-storm", "Seen from high above the open sea: a small perfectly round spiral storm cloud travels over dark teal water with white waves, in its middle one round calm eye full of sunlight." + E)
view("z-rainbow", "A complete bright soft rainbow over the little town with coral roofs and the round green mountain just after rain, shining wet fields, dark cloud leaving at one side, golden sunlight from the other." + E)
view("z-stars", "A perfectly clear night over the sleeping little town and the round mountain: an enormous sky full of stars with the milky way, one thin silver veil of cloud, a slim crescent moon." + E)

# ── the interface ──
add("ui-paper", (360, 240), "A sheet of thick cream paper with rounded corners and a soft wavy pale blue chalk line near the rim.", skin=[50, 50, 50, 50])
add("ui-button", (270, 100), "A cushion-like cream felt label with very round corners, a soft pale blue lower edge.", skin=[48, 44, 48, 44])
add("ui-button-main", (270, 100), "A cushion-like cornflower blue felt label with very round corners, a soft darker blue lower edge.", skin=[48, 44, 48, 44])
add("cover", (1280, 720), "One small round creamy white cloud with a happy simple face, two dark oval eyes, a small smile and pink cheeks, floats in through a wide open attic window; on the window sill a teal teacup, whose steam it sniffs at; outside a little town with coral roofs, a round green mountain and a pale morning sky; calm empty space at the upper left. Exactly one cloud with a face, no people.", transparent=False)
items[-1]["file"] = "cover.png"

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, '..', 'art-tool', 'manifests', 'small-weather.json')
json.dump({"game": "small-weather", "style": STYLE, "items": items}, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'pictures')

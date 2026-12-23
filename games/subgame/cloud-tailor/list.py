# Writes ../art-tool/manifests/cloud-tailor.json: every picture of The Cloud Tailor.
# Garments are drawn in light grey cloth on a green dummy; cut.py takes the green away, lays them all on one body and
# makes the masks the game dyes. What draw.mjs itself finishes goes into the ignored build folder.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = '../art-tool/build/cloud-tailor/fit/'
STYLE = 'Soft hand-painted storybook fashion illustration, smooth gouache shading with clear gentle folds, even soft light from the upper left, clean silhouette. No outline, no text, no letters, no logo, no border, no cast shadow on the ground. Original design.'
items = []
def add(name, prompt, size=(700, 1400), **o):
    items.append(dict(name=name, file=WORK + name + '.png', size=list(size), prompt=prompt, **o))

add('dummy', 'A full-length tailor\'s dummy of an adult person seen exactly from the front, standing upright and perfectly symmetrical: feet a little apart and pointing slightly outwards, both arms straight and held away from the body at about twenty degrees, open flat hands, slim neutral build, small plain egg-shaped head without a face, natural proportions about seven heads tall. The whole dummy, head, hands and feet included, is one flat, evenly lit, very saturated pure green (#00d040), smooth and matte with only the faintest shading. It wears nothing and has no details, no joints, no stand.')

ON = 'The same green tailor\'s dummy in exactly the same place, size and pose, now wearing only this one garment: '
CLOTH = ' The garment is made of plain, unpatterned, very light warm grey cotton (almost white, with soft grey folds and seams), no other colour on it. Wherever the garment does not cover the dummy, the dummy stays the same flat pure green, also inside the neck opening and the sleeve ends. No green light on the cloth.'
def garment(name, what): add(name, ON + what + CLOTH, ref='dummy', refUse='same')
garment('t-blouse', 'a blouse with a small round collar, buttons down the front, short puffed sleeves gathered above the elbow, ending just below the waist with a neat straight hem.')
garment('b-circle', 'a wide swinging circle skirt from the natural waist to just below the knee, with a narrow waistband and deep soft folds.')
garment('d-gown', 'an elegant floor-length evening gown with a modest boat neckline, long narrow sleeves, a fitted waist and a skirt that widens softly down to the ankles.')
garment('o-coat', 'a long tailored coat worn open at the front, wide lapels, long sleeves, reaching to mid-calf, the front of the body stays visible green between the two open sides.')

garment('t-shirt', 'a loose classic shirt with a pointed collar, a buttoned front, long sleeves with cuffs, ending at the hips with a gently curved hem.')
garment('t-sweater', 'a chunky knitted pullover with a round neck, long slightly loose sleeves and ribbed edges, ending at the hips; the knitted stitches are softly visible.')
garment('t-roll', 'a fine close-fitting pullover with a high rolled collar and long narrow sleeves, ending at the hips.')
garment('t-vest', 'a sleeveless tailored waistcoat, closed with five buttons, with a V-neck and two small pockets, ending in two soft points below the waist.')
garment('t-wrap', 'a crossed wrap top whose two front sides overlap in a V, tied with a narrow sash at the waist, with wide straight three-quarter sleeves, ending at the hips.')
garment('t-smock', 'a loose smock blouse with a small gathered round neckline, long full balloon sleeves gathered at the wrists, ending at the hips.')
garment('t-ruffle', 'an elegant blouse with a high standing collar, a soft vertical ruffle down the front, long sleeves with ruffled cuffs, ending just below the waist.')
garment('b-pleat', 'a knee-length skirt with crisp narrow knife pleats all round and a narrow waistband.')
garment('b-long', 'a long gathered skirt from the natural waist down to the ankles, soft and full, with a narrow waistband.')
garment('b-straight', 'a straight narrow skirt from the natural waist to the middle of the calves, with a narrow waistband.')
garment('b-wide', 'wide flowing trousers from the natural waist to the ankles, with a narrow waistband and one pressed fold down each leg.')
garment('b-slim', 'slim straight trousers from the natural waist to the ankles, with a narrow waistband and slanting pockets.')
garment('b-knicker', 'full knickerbocker trousers from the natural waist, gathered into bands just below the knees.')
garment('b-tier', 'a skirt of three gathered tiers, one below the other, from the natural waist to the middle of the calves, with a narrow waistband.')
garment('d-shirt', 'a shirt dress with a small pointed collar, a buttoned front, elbow-length sleeves, a belt of the same cloth at the waist and an A-line skirt to just below the knees.')
garment('d-robe', 'a long crossed robe whose two front sides overlap in a V, with wide hanging straight sleeves to the wrists and a broad sash at the waist, reaching to the ankles.')
garment('d-swing', 'a simple swinging dress falling loosely from the shoulders to the knees like a bell, with a small round neck and short straight sleeves.')
garment('d-tier', 'a romantic dress with a square neckline, short puffed sleeves, a fitted bodice and a skirt of four gathered tiers to the ankles.')
garment('d-overall', 'a one-piece overall with long wide trouser legs, a buttoned front, a small collar, long sleeves with cuffs and a belt of the same cloth at the waist.')
garment('o-jacket', 'a short fitted jacket worn open at the front, with small lapels and long sleeves, ending at the waist; the front of the body stays visible green between the two open sides.')
garment('o-cape', 'a wide travelling cape with a small collar, closed down the front with three buttons, falling from the shoulders to the knees and covering the arms down to the hands.')
garment('o-cardigan', 'a long soft knitted cardigan worn open at the front, long sleeves, two patch pockets, reaching to the knees; the front of the body stays visible green between the two open sides.')
garment('o-shawl', 'a large soft triangular shawl laid round the shoulders and upper arms, its two ends hanging down in front of the chest, with a short fringe.')
garment('s-boots', 'a pair of ankle boots with laces and a low heel. Nothing else is worn: legs and body stay green.')
garment('s-tall', 'a pair of soft tall boots reaching to just below the knees, with a low heel. Nothing else is worn: legs and body stay green.')
garment('s-strap', 'a pair of low round-toed shoes with one strap over the instep. Nothing else is worn: legs and body stay green.')
garment('s-lace', 'a pair of classic flat lace-up shoes. Nothing else is worn: legs and body stay green.')
garment('h-brim', 'a wide-brimmed sun hat with a round crown and a ribbon band, sitting on top of the head and leaving the front of the face free. Nothing else is worn.')
garment('h-beret', 'a soft round beret, sitting on top of the head slightly to one side, leaving the face free. Nothing else is worn.')
garment('h-knit', 'a knitted cap with a folded edge, sitting on the head down to the forehead, leaving the face free. Nothing else is worn.')
garment('h-felt', 'a felt hat with a dented crown, a medium brim and a ribbon band, sitting on top of the head, leaving the face free. Nothing else is worn.')
garment('n-scarf', 'a long knitted scarf wound once round the neck, both ends hanging down in front to the waist. Nothing else is worn.')
garment('n-bow', 'a large soft silk bow tied at the throat, its two loops as wide as the neck is high, two short ends hanging down. Nothing else is worn.')

WEAR = 'wearing only plain simple underclothes for a fitting at the tailor\'s: a cream sleeveless scoop-neck undershirt and loose cream shorts to the middle of the thighs. Barefoot, empty open hands.'
def person(name, who):
    add(name, 'A person drawn in exactly the same pose, place, size and proportions of the body as the green dummy in the picture, seen from the front, the arms held away from the body in the same way: ' + who + ' ' + WEAR + ' The hair is short or pinned up close to the head and does not touch the shoulders. A friendly calm face looking at the viewer, mouth closed. Natural skin and hair colours, nothing green.', ref='dummy', refUse='cast')
person('p-linnet', 'a slim woman of about twenty-five with light brown skin, freckles, dark red hair pinned up in a loose bun.')
person('p-baltasar', 'a stout round-bellied man of about sixty with broad hips and full arms, pink skin, a short grey beard and thin grey hair.')
person('p-imara', 'a tall slender woman of about seventy with deep brown skin, very short white hair, high cheekbones and an upright bearing.')

add('k-flower', 'A seamless textile pattern in flat silhouettes on a pure black ground: scattered five-petalled blossoms in several sizes in pure red (#ff0000), small leaves and thin curved stems between them in pure blue (#0000ff). Only these three flat colours, crisp edges, no shading, airy spacing, about eight blossoms across the picture.', (512, 512), wrap=True, transparent=False, plain=True)

person('p-teo', 'an athletic man of about thirty with warm brown skin, short curly black hair and a cheerful face; his left leg below the knee is a slim modern walking prosthesis with a plain foot, in exactly the place of the dummy\'s leg.')
person('p-halla', 'a large heavy woman of about fifty-five with full round arms, a broad belly and wide hips, weather-tanned fair skin, short wavy blond-grey hair, laughter lines.')
person('p-wen', 'a lean East Asian man of about forty-five who is blind: his eyes are gently closed, short black hair with grey temples, an attentive soft smile.')
person('p-oskar', 'a lanky shy young man of about twenty-two with pale skin, tousled light brown hair, big ears and a hesitant smile.')
person('p-suzu', 'a small slight Japanese woman of about eighty with fine wrinkles, white hair pinned up in a neat bun and bright eyes.')
person('p-kofi', 'a broad-shouldered West African man of about sixty with very dark skin, a shaved head, a short white beard and a calm look.')
person('p-ren', 'a slender androgynous person of about twenty-eight with light olive skin and short hair dyed copper orange, one eyebrow raised in fun.')
person('p-priya', 'a sturdy South Asian woman of about thirty-eight with brown skin, strong arms, black hair in a tight bun and a confident look.')
person('p-veshka', 'an old tailor woman of about seventy-six, thin and a little bony, with olive wrinkled skin, silver hair cropped short, a silver pin-like earring and a sharp but kind look.')

def motif(name, what):
    add(name, 'A seamless textile pattern in flat silhouettes on a pure black ground: ' + what + ' Only these three flat colours, crisp edges, no shading, airy spacing.', (512, 512), wrap=True, transparent=False, plain=True)
motif('k-leaf', 'scattered simple leaf sprigs turned in different directions, leaves in pure red (#ff0000), a few small round berries in pure blue (#0000ff), about nine sprigs across the picture.')
motif('k-bird', 'small flying swallows in several directions in pure red (#ff0000), tiny three-dot groups between them in pure blue (#0000ff), about ten birds across the picture.')
motif('k-star', 'scattered hand-cut five-pointed stars of three sizes in pure red (#ff0000), tiny dots between them in pure blue (#0000ff), about twelve stars across the picture.')
motif('k-cloud', 'small rounded curling clouds in pure red (#ff0000), thin short curved wind lines between them in pure blue (#0000ff), about nine clouds across the picture.')
motif('k-fish', 'small simple fish swimming in rows in alternate directions in pure red (#ff0000), tiny bubbles in pure blue (#0000ff), about ten fish across the picture.')
motif('k-wave', 'rows of overlapping rounded fish-scale waves drawn as concentric arcs in pure red (#ff0000) lines, one small dot in the middle of each scale in pure blue (#0000ff), eight scales across the picture.')

SCENE = 'Hand-painted storybook gouache scenery in light airy colours, soft visible brushwork, slightly hazy and quiet in the middle where a person will stand later. Seen straight from the front at eye level, with empty even ground in the lowest quarter. Nobody there, no figures, no animals near, no text, no letters. '
def scene(name, what): add(name, SCENE + what, (760, 1400), transparent=False)
scene('title', 'High above a sea of clouds at early morning: a small crooked wooden tailor\'s shop with a round window and a big blue door stands on a soft white cloud, coloured lengths of cloth hang on a long washing line from its roof far into the sky, a rope lift with a basket at its side. The shop is in the lower half; the upper third is empty pale sky.')
scene('bg-shop', 'The inside of a small wooden tailor\'s shop: shelves with many rolled bolts of coloured cloth left and right, a big round window in the middle with bright clouds outside, a worn wooden floor, a cutting table at the left edge, warm morning light.')
scene('bg-fit', 'A quiet fitting corner in a tailor\'s shop: a plain wall in very pale blue-grey plaster, a simple large cream curtain at the left edge, a tall narrow window at the right edge, a low round wooden platform on the floor in the middle for the person to stand on. Very plain and calm behind the middle.')
scene('at-ridge', 'A lonely wind-measuring station on a bare mountain ridge in cold clear morning light: a small stone hut and a slim mast with turning cups far at the right, a sea of clouds below, first snow on the grass.')
scene('at-orchard', 'A wedding in a blossoming apple orchard: long tables with white cloths and glasses far at the sides, paper garlands between the trees, a flower arch in the middle distance, late afternoon sun.')
scene('at-concert', 'The empty stage of an old concert hall: rows of music stands and chairs in a half circle behind, warm golden lamps, dark red curtain folds at both edges, a low conductor\'s step.')
scene('at-hill', 'A round grassy hilltop at a harvest dance in golden evening light: straw bales and lanterns on poles at the sides, a trodden round dance floor of short grass, wide fields and mountains behind.')
scene('at-beach', 'A wide pale sandy beach at noon with a calm turquoise sea, a small wooden bathing hut and a striped parasol far at the left, a few white clouds.')
scene('at-glasshouse', 'The inside of an old tall glasshouse full of large leaves and white and yellow flowers at both sides, a path of old tiles in the middle, soft green filtered light.')
scene('at-market', 'A night market in a narrow old street: stalls with coloured awnings at both sides, strings of warm lamps above, a tiny empty wooden stage in the middle, deep blue evening sky.')
scene('at-tram', 'A quiet old tram stop by a small school in spring: a wooden shelter at the left, rails in the paving, cherry trees in blossom, a school gate far behind.')
scene('at-moon', 'The open terrace of a small mountain observatory at night: a white dome with a big telescope at the right, a very large pale full moon and stars, dark fir tops with a few owls as tiny shapes far away.')
scene('at-kites', 'A windy green meadow under a wide blue sky with many colourful paper kites of all shapes high up, their long tails waving, a few small tents far away.')
scene('at-airship', 'A wooden airship landing stage on a high tower: the round bow of a big cream and copper airship at the right, ropes and brass engine parts, morning clouds behind.')

ITEM = 'Hand-painted gouache storybook style, soft light from the upper left. Only this object, seen straight from the front, no people, no scenery, no text. '
add('btn-blue', ITEM + 'A wide rounded rectangular plate like a padded cloth label, dusty blue woven cotton with a neat cream running stitch along the edge and a slightly darker lower edge, about three times as wide as high, completely blank.', (270, 92), skin=[40, 38, 40, 38])
add('btn-coral', ITEM + 'The same padded cloth label in warm coral red cotton, cream running stitch unchanged, completely blank.', (270, 92), ref='btn-blue', refUse='same', skin=[40, 38, 40, 38])
add('btn-cream', ITEM + 'The same padded cloth label in cream linen, with a dusty blue running stitch, completely blank.', (270, 92), ref='btn-blue', refUse='same', skin=[40, 38, 40, 38])
add('paper', ITEM + 'A square sheet of fine cream pattern paper with very faint lighter dashes near the edges, softly rounded corners, completely blank, even colour in the middle.', (360, 360), skin=[50, 50, 50, 50])
add('knob', ITEM + 'One big round shiny golden coat button with four holes and a raised rim.', (90, 90))
add('knob-off', ITEM + 'The same round button, unfinished in plain pale grey wood without any shine.', (90, 90), ref='knob', refUse='same')
add('i-dice', ITEM + 'A small loose heap of three little cloth swatches in different colours held by one pin.', (110, 110))
add('i-camera', ITEM + 'An old friendly wooden box camera with a brass lens.', (110, 110))
add('i-tuck', ITEM + 'A pale shirt hem half tucked into the waistband of a blue skirt, as a simple round sign.', (110, 110))
add('i-none', ITEM + 'An empty wooden clothes hanger.', (110, 110))
add('basket', ITEM + 'A big woven basket of a rope lift with a rope loop on top, a small cloth-wrapped parcel lying in it.', (240, 240))
items.append(dict(name='cover', file='cover.png', size=[1280, 720], transparent=False, prompt='Key art for a cosy dressing-up game, hand-painted storybook gouache: on a wide white cloud high in a clear morning sky stands a small crooked wooden tailor\'s shop with a big blue door and a round window; a long washing line with coloured patterned cloths runs from its roof across the sky. In front, large in the picture, three very different adults stand side by side and proudly show their new clothes: a stout elderly man with a short grey beard in a plum waistcoat with a big golden bow and checked trousers, a tall elderly woman with deep brown skin and short white hair in a long lake-blue silk gown, a young man with a prosthetic lower leg in tartan knickerbockers and a fringed honey-coloured scarf. Warm, airy, joyful. No text, no letters.'))
json.dump({'style': STYLE, 'items': items}, open(os.path.join(HERE, '../art-tool/manifests/cloud-tailor.json'), 'w'), ensure_ascii=False, indent=1)
print(len(items))

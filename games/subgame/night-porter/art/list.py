# Writes the list of pictures for Codex: python3 art/list.py -> ../art-tool/manifests/night-porter.json
import json
from pathlib import Path
STYLE = ('Style: hand-painted art for a quiet 3D ghost story in an elegant 1930s mountain hotel in winter, painterly, calm, old materials, moss green, old rose, walnut, faded cream, tarnished brass, snow blue. '
         'No text, no letters, no numbers, no logo.')
ONLY = ' Only this object, no people, no scenery. '
EVEN = ' Medium brightness and low contrast, the light is even everywhere, no shadows cast from outside. '
items = []
def add(name, w, h, what, **more): items.append({'name': name, 'file': more.pop('file', f'assets/{name}.png'), 'size': [w, h], 'prompt': what + STYLE, 'plain': True, **more})
def tile(name, what): add(name, 256, 256, what + EVEN, wrap=True, transparent=False)

tile('w-lobby', 'Old wallpaper with a calm damask pattern of fir branches, moss green on slightly lighter moss green, two motifs across.')
tile('w-hall1', 'Old wallpaper with narrow upright stripes in faded old rose and cream, eight stripes across, very faint small flowers in the cream stripes.')
tile('w-hall2', 'Old wallpaper with narrow upright stripes in faded slate blue and pale grey, eight stripes across, very faint small snow crystals in the pale stripes.')
tile('w-dining', 'Old wallpaper in faded ochre with a regular pattern of small pale gentian flowers, four across.')
tile('w-room', 'Old wallpaper in warm pale grey with a fine regular pattern of thin leaves, five across, almost without colour, so that it can be tinted.')
tile('w-panel', 'Walnut wall panelling: two upright panels side by side with a simple raised frame, fine wood grain, the pattern repeats left and right and up and down.')
tile('t-parquet', 'Oak herringbone parquet floor, worn and waxed, eight blocks across, fine dark joints.')
tile('t-carpet', 'A thick hotel carpet in dark moss green with a sparse regular pattern of small faded gold diamonds, four across, soft pile.')
tile('t-red', 'A thick hotel corridor carpet in dark old rose with a sparse regular pattern of small cream diamonds, four across, soft pile.')
tile('t-tile', 'Small six-sided floor tiles in cream with single dark green ones in a regular pattern, about ten across, thin grey joints.')
tile('t-boards', 'Dark old floor boards lying from left to right, six boards from top to bottom, waxed, fine grain.')
tile('t-ceiling', 'Old white plaster ceiling with a regular pattern of shallow square coffers, two across, very soft shading, faint fine cracks.')

FRAME = ' The picture fills the whole canvas, no frame around it. '
def painting(name, what): add(name, 240, 300, 'An oil painting from about 1910, muted colours: ' + what + FRAME, transparent=False)
painting('art1', 'a small white observatory on a snowy mountain top under a sky with many stars.')
painting('art2', 'an empty opera stage with a red curtain, seen from the wings, one light on the boards.')
painting('art3', 'two pairs of skis stuck into the snow in front of a mountain hut at sunset.')
painting('art4', 'a small red and black steam train crossing a high stone viaduct in winter.')
painting('art5', 'a tall railway station clock above an empty platform in fog.')
painting('art6', 'a grand piano in an empty room with tall windows, moonlight on the floor.')
painting('art7', 'a harbour with one steamer leaving, seen from the pier, a single suitcase on the pier.')
painting('art0', 'the hotel itself: a tall wooden and stone mountain hotel with three rows of windows in deep snow at night, all windows warmly lit, a jagged mountain behind it.')
painting('art9', 'the dark back of a picture canvas on a wooden stretcher with one cross bar and four small nails, seen straight from the front.')

add('view', 300, 440, 'The view out of a tall window at night: gently falling snow, dark fir trees under heavy snow, a faint blue light on far mountains. The picture fills the whole canvas, no window frame.', transparent=False)
add('dawn', 300, 440, 'The view out of a tall window at first light: fir trees under heavy snow, mountains with pale rose tops, a clear pale sky. The picture fills the whole canvas, no window frame.', transparent=False)
add('flame', 80, 120, 'One single calm upright candle flame, white gold core, soft orange edge, a teardrop shape.' + ONLY)
add('embers', 300, 220, 'The flames of a small calm log fire seen from the front, five or six soft orange and gold tongues side by side, no logs, no fireplace.' + ONLY)
add('panel', 360, 360, 'A square plate seen straight from the front, lit evenly: dark walnut wood with fine grain, a narrow inlay line of tarnished brass near the edge, a small brass fir twig at every corner. The middle is large, plain and dark.' + ONLY, skin=[52, 52, 52, 52])
add('paper', 360, 360, 'A square sheet of old cream hotel writing paper seen straight from the front, lit evenly, one soft fold, slightly uneven darker edges, a thin moss green double line near the edge. The middle is large, plain and completely blank.' + ONLY, skin=[46, 46, 46, 46])
B = ('A wide rounded rectangular game button seen straight from the front, lit evenly, about three times as wide as high: a smooth thick enamel plate in {}, a thin tarnished brass rim with one small brass screw at the left and one at the right end, '
     'a soft light reflection along the upper edge and a thick darker lower edge that gives it depth, completely blank.' + ONLY)
add('btn-green', 270, 92, B.format('deep moss green'), skin=[46, 42, 46, 44])
add('btn-rose', 270, 92, B.format('dull dark old rose'), skin=[46, 42, 46, 44])
add('btn-cream', 270, 92, B.format('warm cream'), skin=[46, 42, 46, 44])
add('btn-menu', 76, 76, 'A square game button with rounded corners seen straight from the front, lit evenly: moss green enamel with a thin tarnished brass rim, three short thick cream bars one above the other in its middle, the menu symbol.' + ONLY)
add('btn-book', 92, 92, 'A round game button seen straight from the front, lit evenly: moss green enamel with a thin tarnished brass rim, in its middle a simple cream symbol of an open book.' + ONLY)
I = ' A small inventory picture, lit evenly, clear outline, on nothing.' + ONLY
for name, what in [('i-glasses', 'Round old spectacles with thin gold rims.'), ('i-glove', 'One long cream satin evening glove, folded once.'), ('i-photo', 'A small standing silver photo frame with two blurred people before a mountain.'), ('i-train', 'A small tin toy locomotive in red and black.'),
                   ('i-watch', 'A silver pocket watch with an open lid and a short chain, the dial without figures.'), ('i-score', 'Some sheets of music held by an old rose ribbon.'), ('i-ticket', 'A railway ticket in a brown leather wallet.'), ('i-key', 'A brass room key on a heavy pear-shaped brass tag.')]:
    add(name, 84, 84, what + I)
SCENE = ' No people unless named. '
add('bg-title', 1280, 720, 'A tall elegant mountain hotel of wood and stone in deep snow at night, seen from the drive in front of it, standing in the right half of the picture. All windows are dark but one on the top floor, which glows warm; a small figure with a hand lamp stands in the open front door. Snow falls quietly, fir trees, a jagged dark mountain behind. The left half is calm dark sky and snow with room for words. Eerie by its silence, beautiful. ', transparent=False)
add('end-out', 1280, 720, 'Early morning in front of an elegant snow-covered mountain hotel: seven people in clothes of the 1930s, seen from behind and slightly see-through like old photographs, walk side by side down the snowy drive into a pale golden sunrise, a boy with a toy train among them; an old porter in moss green uniform walks last with an unlit lamp. No footprints behind them. Peaceful, moving. ', transparent=False)
add('end-stay', 1280, 720, 'The reception desk of an old mountain hotel in soft morning light, seen from the front: a moss green porter cap lies on the walnut desk beside an open register and a burning brass hand lamp; behind it a key rack on which a few keys still hang; snow outside a tall window. Nobody is there.' + SCENE, transparent=False)
add('end-eight', 1280, 720, 'A long dim hotel corridor at night with old rose striped wallpaper and brass wall lamps, seen in its middle axis; eight closed walnut doors, four on each side; under the last door on the right a line of warm light; in front of it a pair of modern winter boots stands neatly on the carpet, still wet with snow. Nobody is there. Quiet and uncanny.' + SCENE, transparent=False)
add('end-down', 1280, 720, 'A snowy mountain road by night, seen from far down in the valley: footprints lead down the middle of the road towards the viewer, far above the dark mountain hotel with one window glowing warm on the top floor. Pale first light behind the mountain. Nobody is there.' + SCENE, transparent=False)
add('cover', 1200, 675, 'Seen through the eyes of a night porter holding a glowing brass storm lantern in a white glove at the lower right: a long elegant hotel corridor at night, faded old rose striped wallpaper, walnut doors, thick dark carpet; one door far away stands ajar with warm light behind it, and at the very end of the corridor stands a quiet old gentleman in a long grey coat, seen from behind, a little see-through. Uncanny by its silence, no blood, no violence, beautiful warm and cold light. ', file='cover.png', transparent=False)
out = Path(__file__).resolve().parents[2] / 'art-tool/manifests/night-porter.json'
out.write_text(json.dumps({'game': 'night-porter', 'style': STYLE, 'items': items}, ensure_ascii=False, indent=1))
print(len(items))

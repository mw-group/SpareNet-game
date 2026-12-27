"""The picture of the first set of the white city brought to the tone of its walls: python3 soulwork/art/high.py <picture as painted> <picture for the game>

Run once, after `node art/parts.mjs high <art-tool/models/sw-high-1/out>`, on sheets/high.jpg. The second set is painted on the result and does not need it.
Stone was lighter and colder than white.jpg beside it; wood, rope and iron had darker lines than anything in this land may have, for the hero is the darkest thing here."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); assert p.shape == (1024, 1024, 3)
STONE = [(544, 0, 1024, 336), (544, 624, 812, 692), (176, 690, 350, 888)]
light = p.mean(2, keepdims=True); soft = np.where(light < 140, 140 - (140 - light) * 0.78, light); out = p * soft / np.maximum(light, 1)
wall = p * np.array([0.93, 0.932, 0.915], np.float32); l = wall.mean(2, keepdims=True); wall *= np.where(l < 170, 170 - (170 - l) * 0.75, l) / np.maximum(l, 1)
for x0, y0, x1, y1 in STONE: out[y0:y1, x0:x1] = wall[y0:y1, x0:x1]
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=92, subsampling=0)

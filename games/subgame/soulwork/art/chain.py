"""The picture of the first set of the chain brought to the tone of its walls: python3 soulwork/art/chain.py <picture as painted> <picture for the game>

Run once, after `node art/parts.mjs chainset <art-tool/models/sw-chain-1/out>`, on sheets/chainset.jpg. The second set is painted on the result and does not need it.
The iron was much blacker than iron.jpg beside it and its rubbed edges whiter, the rust brighter than the rust of the walls, and the rags, which the engine colours, too torn to look soft."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); assert p.shape == (1024, 1024, 3)
light = p.mean(2, keepdims=True); colour = p - light
new = np.where(light < 135, 135 - (135 - light) * 0.7, np.where(light > 165, 165 + (light - 165) * 0.55, light))
strong = np.clip((np.ptp(p, 2)[..., None] - 25) / 40, 0, 1)  # rust; wood and straw stay under 25
out = new + colour * (1 - 0.35 * strong)
out[688:, 512:] = 168 + (p[688:, 512:] - 172) * 0.62
# Felt and straw lie on iron and boards that are lit: as painted they were black holes in the floor.
out[432:688, 512:880] = 124 + (out[432:688, 512:880] - 90) * 0.85
out[224:432, 512:] = 146 + (out[224:432, 512:] - 125) * 0.9
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=92, subsampling=0)

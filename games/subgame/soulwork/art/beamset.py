"""The edges of the sheets in the paper walls drawn deeper: python3 soulwork/art/beamset.py <assets/sheets/beamset.jpg>   Run once, after `node art/parts.mjs beamset <art-tool/models/sw-beam-1/out>`: from close by the walls looked like creased cloth."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32).copy(); q = p[362:790, 666:]; mid = np.median(q, (0, 1)); d = q - mid; q[:] = mid + np.where(d < 0, d * 1.6, d)
Image.fromarray(np.clip(p + 0.5, 0, 255).astype(np.uint8)).save(sys.argv[1], quality=92, subsampling=0)

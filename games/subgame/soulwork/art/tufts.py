"""The tufts of the Mud Bed as light as the meadow they grow in, green only at their tips: python3 soulwork/art/tufts.py <assets>

Run once, after `node art/parts.mjs mudset <art-tool/models/sw-mud-1/out>` and art/robes.py on the four parts tuft-*.glb (they take the light of the sky). As painted they stood on the pale ground like ink."""
import sys
import numpy as np
from PIL import Image

f = f'{sys.argv[1]}/sheets/mudset.jpg'; p = np.asarray(Image.open(f).convert('RGB')).astype(np.float32).copy(); q = p[884:, 755:917]
grey = q.mean(2, keepdims=True); rough = grey - np.array(Image.fromarray(grey[..., 0]).resize((5, 5), Image.BOX).resize((q.shape[1], q.shape[0]), Image.BICUBIC))[..., None]
up = np.clip((60 - np.arange(q.shape[0])[:, None, None]) / 60, 0, 1)  # 1 at the tips, which are at the top of the picture
q[:] = np.array([184, 174, 160], np.float32) + rough * 0.8 - 14 * (1 - up) + up * np.array([-30, -8, -44], np.float32)
Image.fromarray(np.clip(p + 0.5, 0, 255).astype(np.uint8)).save(f, quality=92, subsampling=0)

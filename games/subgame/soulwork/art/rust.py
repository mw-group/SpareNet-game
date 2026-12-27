"""The rust of the iron walls taken back towards brown: python3 soulwork/art/rust.py <assets/sheets/iron.jpg>   Run once, after art/pale.py: beside the other lands it was orange."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); light = p.mean(2, keepdims=True); rust = np.clip((np.ptp(p, 2)[..., None] - 8) / 30, 0, 1)
Image.fromarray(np.clip(light * (1 - 0.17 * rust) + (p - light) * (1 - 0.35 * rust) + 0.5, 0, 255).astype(np.uint8)).save(sys.argv[1], quality=92, subsampling=0)

"""The walls of the white city: python3 soulwork/art/limewash.py <folder with wall.png> <assets/sheets>

wall.png as painted (orders/limewash.txt) becomes white.jpg, 1024 a side, 6 x 6 metres."""
import sys
import numpy as np
from PIL import Image

p = np.asarray(Image.open(f'{sys.argv[1]}/wall.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)).astype(np.float32); light = p.mean(2, keepdims=True); mid = float(np.median(light))
# The washes a little deeper, so that they are still seen from ten metres; warm grey instead of pink; the holes lighter, or from afar they look shot into it.
new = np.where(light > mid - 40, 221 + (light - mid) * 1.45, 221 - 58 + (light - mid + 40) * 0.5)
Image.fromarray(np.clip(new + (p - light) * 0.55 + np.array([0.5, 0.5, -1.5], np.float32) + 0.5, 0, 252).astype(np.uint8)).save(f'{sys.argv[2]}/white.jpg', quality=90, subsampling=0)

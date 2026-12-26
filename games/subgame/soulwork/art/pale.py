"""The pictures of the white city and of the chain, made from those that are there: python3 soulwork/art/pale.py (in soulwork/assets/sheets, 512 a side, 4 x 4 metres)

white: walls, from plaster; whitestone: floors, from ledge, its joints darker than elsewhere, for one has to see where the ground is; iron: brushed iron with rust, reckoned here."""
import os, sys
import numpy as np
from PIL import Image
DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sheets')
SIDE = 512
def grey(name): return np.asarray(Image.open(f'{DIR}/{name}.jpg').convert('L').resize((SIDE, SIDE), Image.LANCZOS)).astype(float)
def save(name, a, dark, light):
    t = (a / 255).clip(0, 1)[..., None]; Image.fromarray((np.array(dark) + (np.array(light) - np.array(dark)) * t).clip(0, 255).astype(np.uint8)).save(f'{DIR}/{name}.jpg', quality=90); print(name, a.mean().round())
INK, PAPER = (29, 27, 25.), (240, 236, 227.)
def lift(a, mid, k, deep):
    """Its middle at `mid`; what is darker than the rest, joints and cracks, `deep` times as much so."""
    d = a - np.median(a); return mid + np.where(d < -14, -14 * k + (d + 14) * deep, d * k)
save('white', lift(grey('plaster'), 212, 1.15, 1.5), INK, PAPER)
save('whitestone', lift(grey('ledge'), 196, 1.0, 1.35), INK, PAPER)
# Dry strokes from above to below, thin and broken as from a brush with little ink; rust in soft patches that run downwards.
def strokes(across, along, seed):
    """Noise that goes on at every edge: so many pixels long each way."""
    n = np.random.default_rng(seed).normal(size=(SIDE, SIDE)); fx, fy = np.fft.fftfreq(SIDE)[None, :], np.fft.fftfreq(SIDE)[:, None]
    b = np.fft.ifft2(np.fft.fft2(n) * np.exp(-2 * np.pi ** 2 * ((fx * across) ** 2 + (fy * along) ** 2))).real; return b / b.std()
dry = strokes(1.1, 26, 1) * 0.6 + strokes(3, 60, 2) * 0.7; pits = strokes(1.6, 1.8, 3); wide = strokes(38, 90, 4)
a = 112 + dry * 15 + wide * 9 + np.where(pits > 1.7, -34, 0) + (dry > 1.5) * 26; rust = ((strokes(24, 70, 5) * 0.42 + dry * -0.1 + pits * 0.08) - 0.15).clip(0, 0.62)[..., None]
t = (a / 255).clip(0, 1)[..., None]; cold = np.array([26, 25, 25.]) + np.array([204, 200, 193.]) * t; warm = np.array([36, 24, 18.]) + np.array([200, 148, 116.]) * t
Image.fromarray((cold * (1 - rust) + warm * rust).clip(0, 255).astype(np.uint8)).save(f'{DIR}/iron.jpg', quality=90); print('iron', a.mean().round(), rust.mean().round(2))

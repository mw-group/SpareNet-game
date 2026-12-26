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
# Plates of three metres, every other row half a plate further on, brushed crosswise by turns: with one grain only it looks like boards. They lie over one another a little, and rivets hold them.
y, x = np.mgrid[:SIDE, :SIDE]; HALF = SIDE // 2; row = y // HALF; px = (x + row * HALF // 2) % SIDE; col = px // HALF; u, v = px % HALF, y % HALF; across = ((row + col) % 2 == 1)
a = np.where(across, a.T, a) + 26 + np.array([[4, -9], [-5, 8]])[row, col]; rust = np.where(across[..., None], rust.transpose(1, 0, 2), rust); edge = np.minimum(np.minimum(u, HALF - 1 - u), np.minimum(v, HALF - 1 - v))
a += np.where((u > HALF - 14) | (v > HALF - 14), -3.2 * (14 - np.minimum(HALF - 1 - u, HALF - 1 - v)).clip(0), 0) + np.where(edge < 7, 14, 0) * ((u < 7) | (v < 7)); a = np.where((u < 3) | (v < 3), 34, a); a = np.where(((u >= 3) & (u < 6)) & (v > 5) | ((v >= 3) & (v < 6)) & (u > 5), 205, a)
rust = (rust + np.where(edge < 26, (26 - edge) / 26 * 0.3, 0)[..., None] * (0.5 + 0.5 * np.tanh(wide))[..., None]).clip(0, 0.62)
STEP, IN = HALF / 6, 17
for q in range(6):
    for cu, cv in ((q * STEP + STEP / 2, IN), (q * STEP + STEP / 2, HALF - IN), (IN, q * STEP + STEP / 2), (HALF - IN, q * STEP + STEP / 2)):
        dx, dy = u - cu, v - cv; r = np.hypot(dx, dy); a = np.where(np.hypot(dx - 2, dy - 3) < 8.5, a * 0.55, a); a = np.where(r < 6.8, 150 - 11 * (dx + dy) * 0.7, a); rust = np.where(r[..., None] < 6.8, rust * 0.4, rust)
t = (a / 255).clip(0, 1)[..., None]; cold = np.array([26, 25, 25.]) + np.array([204, 200, 193.]) * t; warm = np.array([36, 24, 18.]) + np.array([200, 148, 116.]) * t
Image.fromarray((cold * (1 - rust) + warm * rust).clip(0, 255).astype(np.uint8)).save(f'{DIR}/iron.jpg', quality=90); print('iron', a.mean().round(), rust.mean().round(2))

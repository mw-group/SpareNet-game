# The locked skylight at the end of the long stairs of the street: two leaves in a deep frame, strap hinges, a bar across both, a padlock.
#   python3 art/skydoor.py [folder of the parts]     -> skydoor.glb and skydoor-far.glb, painted on the sheet of the lanes (sheets/lane.jpg)
# Three metres wide, 3.4 high, 0.9 deep; it stands before the wall of a house at z 0 and looks towards +z. No back, no underside.
import os, sys
import numpy as np
sys.argv = [sys.argv[0], *(sys.argv[1:] or [os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/parts'])]
source = open(os.path.dirname(os.path.abspath(__file__)) + '/ringtable.py').read().split('\nup = lambda')[0]; exec(source)  # only its read and write

# Pieces of the sheet, in its 1024 points: left, top, right, bottom.
BEAM, STEP, LEAF, STRAP, IRON, BOSS = (92, 425, 148, 1015), (8, 399, 256, 414), (50, 46, 215, 395), (784, 396, 1020, 430), (772, 792, 1012, 868), (906, 716, 1014, 782)
P, N, U = [], [], []
def quad(corners, places):
    a, b, c, d = (np.array(q, float) for q in corners); n = np.cross(b - a, d - a); n = n / np.linalg.norm(n)
    for t in ((0, 1, 2), (0, 2, 3)): P.append([corners[i] for i in t]); N.append([n] * 3); U.append([[places[i][0] / 1024, places[i][1] / 1024] for i in t])
def places(piece, turned=False, flip=False, part=(0, 1)):
    """The four corners of a piece, from bottom left on against the clock. `turned`: its long side, which stands upright on the sheet, lies along the face."""
    x0, y0, x1, y1 = piece
    if turned: y0, y1 = y0 + (y1 - y0) * part[0], y0 + (y1 - y0) * part[1]; q = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    else: q = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
    return [q[1], q[0], q[3], q[2]] if flip else q
def box(x0, x1, y0, y1, z0, z1, piece, turned=False, flip=False, sides='flrt', part=(0, 1), edge=None):
    """Front, left, right, top and bottom of a box; the narrow faces take `edge`, or the same piece."""
    own, e = places(piece, turned, flip, part), places(edge or piece, turned, not flip, part)
    if 'f' in sides: quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], own)
    if 'l' in sides: quad([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], e)
    if 'r' in sides: quad([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], e)
    if 't' in sides: quad([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], e)
    if 'b' in sides: quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], e)

for far in ('', '-far'):
    P.clear(); N.clear(); U.clear()
    # The frame: two posts, the beam on them, a pale worn sill.
    box(-1.5, -1.2, 0, 3.06, 0, 0.9, BEAM, sides='flr'); box(1.2, 1.5, 0, 3.06, 0, 0.9, BEAM, flip=True, sides='flr'); box(-1.5, 1.5, 3.06, 3.4, 0, 0.94, BEAM, turned=True, sides='flrtb'); box(-1.2, 1.2, 0, 0.1, 0.7, 0.88, STEP, sides='ft')
    # The leaves, 15 cm behind the front; the rings of both are in the middle.
    box(-1.2, 0, 0.1, 3.06, 0.7, 0.72, LEAF, sides='f'); box(0, 1.2, 0.1, 3.06, 0.7, 0.72, LEAF, flip=True, sides='f')
    for d in (-1, 1):
        for y in (0.5, 2.5):
            a, b = sorted((d * 1.2, d * 0.32)); box(a, b, y, y + 0.14, 0.72, 0.75, STRAP, flip=d > 0, sides='f' if far else 'flrtb')
    box(-1.2, 1.2, 1.12, 1.29, 0.76, 0.83, STRAP, sides='f' if far else 'ftb')
    if not far:
        # What the bar lies in, at either side, and the lock in the middle.
        for x in (-0.78, 0.78): box(x - 0.07, x + 0.07, 1.04, 1.37, 0.74, 0.87, IRON, sides='flrtb')
        box(-0.15, 0.15, 0.8, 1.1, 0.85, 0.97, BOSS, sides='flrtb', edge=IRON)
        for x in (-0.1, 0.1): box(x - 0.025, x + 0.025, 1.1, 1.36, 0.88, 0.93, IRON, sides='flr')
        box(-0.125, 0.125, 1.36, 1.41, 0.88, 0.93, IRON, sides='flrtb')
    write('skydoor' + far, np.array(P, float), np.array(N, float), np.array(U, float))

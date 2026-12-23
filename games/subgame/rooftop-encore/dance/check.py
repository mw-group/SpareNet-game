"""Measures every move on the real figure: python3 dance/check.py <figure.glb>
Feet that stand must not slide, nothing sinks into the floor, nothing jumps from one picture to the next, the seam is closed."""
import sys
import numpy as np
import body, moves
from bake import load, skeleton

j, _ = load(sys.argv[1]); R, T, byname, _ = skeleton(j); P = {b: T[byname[b]] for b in body.ORDER}; faults = 0
for name, m in moves.M.items():
    D, hips = body.dance(m, P); X = body.places(D, hips, P); go = lambda v: np.linalg.norm(np.roll(v, -1, 0) - v, axis=1) * body.FPS; out = []
    slide = max((go(X['toes' + s])[(X['toes' + s][:, 1] < P['toes' + s][1] + .004) & (np.roll(X['toes' + s][:, 1], -1) < P['toes' + s][1] + .004)].max(initial=0) for s in 'LR'))
    low = min(X['foot' + s][:, 1].min() - P['foot' + s][1] for s in 'LR'); hand = max(go(X['hand' + s]).max() for s in 'LR'); turn, who = 0, ''
    for b in body.ORDER:
        d = np.swapaxes(D[b], -1, -2) @ np.roll(D[b], -1, 0); a = np.degrees(np.arccos(np.clip((np.trace(d, axis1=1, axis2=2) - 1) / 2, -1, 1))); who = f'{b} at beat {a.argmax() / 15:.1f}' if a.max() > turn else who; turn = max(turn, a.max())
    legs = max(np.abs(np.linalg.norm(X['foot' + s] - X['shin' + s], axis=1) - np.linalg.norm(P['foot' + s] - P['shin' + s])).max() for s in 'LR')
    # the knees must reach the feet: where the foot is meant to be and where the leg ends
    if low < -.03: out.append('foot in the floor')
    if hand > 7.5: out.append('hand too fast')
    if turn > 48: out.append(who + ' jumps')
    if legs > .02: out.append('leg does not reach')
    faults += len(out); print(f'{name:11} foot slides {slide:4.2f} m/s  hand {hand:4.1f} m/s  fastest turn {turn:4.1f} deg/picture  hips {np.ptp(hips[:, 0]) * 100:3.0f} cm wide {np.ptp(hips[:, 1]) * 100:3.0f} cm high ', '; '.join(out))
print(faults, 'faults')

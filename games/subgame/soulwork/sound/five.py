"""Lighter Than the Dead / the great sword and the axe. Python and NumPy only.

    python3 five.py [folder] [name ...]

The great sword is air: one hears it come round, long before it is there. The axe is wood and weight: hardly any air, a
short dead stop, and a creak when it is pulled out. Both bite what all other weapons bite (body and ring of tools.py)."""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
for up in [HERE, *HERE.parents]:
    for d in (up, up/'soulwork/sound'):
        if (d/'chain.py').exists(): sys.path.insert(0, str(d)); break
    else: continue
    break
sys.dont_write_bytecode = True
from bear import TAU, U, clock, curve, edge, drift, noise, put, knock, strain, mass, begin, finish
from tools import body, ring
from bear import cloth as rub

def even(shape):
    # Heights at equal distances, written as the pairs that `cloth` wants.
    return tuple(x for i, v in enumerate(shape) for x in (i/(len(shape)-1), v))

def cloth(at, d, g, p=0, lo=250, hi=2200, shape=(0, .6, 1, 1, .5, 0), rough=.33):
    rub(at, d, g, p, lo, hi, even(shape), rough)

def whoosh(d, peak, lo, hi, g, turn, hum):
    # Air drawn round a flat broad thing: it rises with the speed, and the iron itself sings a little under it.
    t = clock(d); s = np.interp(t, [0, peak*.45, peak, peak+(d-peak)*.4, d], [0, .22, 1, .3, 0])**1.3; p = np.interp(t, [0, peak, d], [turn, 0, -turn])
    put(0, noise(t, lo, hi*.6, .7)*s, g, p); put(0, noise(t, hi*.5, hi, .3)*s**2.2, .5*g, p)
    put(0, np.sin(TAU*np.cumsum(hum*(.8+.35*s))/44100+1.1*np.sin(TAU*5*t))*s**1.6*edge(t, .02, .05), .22*g, p)

def make():
    for j, v in ((1, 0), (2, .05)):
        turn = .6*(-1)**j
        begin(f'great-swing{j}', .75); whoosh(.7, .26, 120, 2300*(1+v), 1.1, turn, 88*(1+v)); cloth(.02, .5, .4, 0, 260, 1500, (0, .6, 1, .5, .2, 0)); finish(-19.5, .08, .5, tail=.12)
        begin(f'hit-great{j}', .75); body(1, 1); knock(.001, 'slab', 152*(1+v), .9, 0, 1.6, .6); ring(.002, 262*(1+v), .2, .3, .1); cloth(.03, .3, .5, (0, .3*turn, 1, -.3*turn), 300, 2400, (0, 1, .5, .2, 0)); finish(-16.8, .08, .5, tail=.16)
        begin(f'axe-swing{j}', .36); whoosh(.32, .13, 190, 2900*(1+v), .8, .3*turn, 140); cloth(0, .24, .8, 0, 280, 1700, (0, 1, .8, .3, .1, 0)); finish(-21.5, .05, .3, tail=.06)
        begin(f'hit-axe{j}', .5); body(1, .8); knock(.001, 'oak', 176*(1+v), .9, 0, 1.3, .7); knock(.002, 'slab', 330*(1+v), .4, 0, .6, .8); strain(.09, .14, 150*(1+v), .16, 0, .9, 'wood', 40); finish(-17, .06, .35, tail=.08)
    begin('great-falls', 1.5); mass(.001, 1.2, 46, 1.1, 0, .6); knock(.001, 'slab', 118, 1, 0, 2, .6); ring(.002, 196, .3, .7); ring(.004, 311, .12, .5, .2)
    for i in range(14): knock(.05+.4*(i/14)**1.4+U(0, .02), 'bowl', U(500, 1300), .1*(1-i/16), U(-.4, .4), .3, .5)
    finish(-17.5, .14, .9, tail=.35)
    begin('axe-pulls', .6); strain(0, .22, 132, .8, 0, 1.4, 'wood', 34); cloth(.02, .3, .7, 0, 240, 1700, (0, .4, .8, 1, .4, 0)); knock(.225, 'oak', 210, .5, .1, .7, .5); finish(-21.5, .06, .4, tail=.12)

if __name__ == '__main__': make()

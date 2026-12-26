"""Lighter Than the Dead / what is struck: stone, wood, lead, iron, something soft. Python and NumPy only.

    python3 bite.py [folder]

The weapon has its own bite (fight.py, tools.py, five.py); this is the answer of the other side, played in the same moment,
lower for a heavy weapon, higher for a light one. Stone cracks high and dry and crumbs run after it; wood knocks hollow and
splinters; lead is dead: one low blow and nothing after it; iron rings on, out of tune; cloth and body have no clack at all."""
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
from tools import ring
from high import low_pass
from bear import cloth

def make():
    for j in (1, 2, 3):
        v = 1+(j-2)*.045; side = .3*(j-2)
        begin(f'on-stone{j}', .62); knock(.001, 'slab', 760*v, 1, 0, .55, 1); knock(.004, 'slab', 1290*v, .6, side, .4, 1); strain(.004, .06, 1900*v, .5, 0, .7, 'grit', 240)
        for i in range(5): knock(.07+.38*(i/5)**1.2+U(0, .03), 'slab', U(1700, 3200), .24*(1-i/6), U(-.5, .5), .2, .9)
        finish(-19.5, .1, .5, tail=.12)
        begin(f'on-wood{j}', .55); knock(.001, 'oak', 212*v, 1, 0, 1.9, .55); knock(.005, 'oak', 335*v, .7, side, 1.4, .5); strain(.035, .24, 640*v, .75, side, .7, 'wood', 46); knock(.15+U(0, .05), 'oak', 900*v, .4, -side, .5, .7); finish(-19.5, .07, .35, tail=.12)
        begin(f'on-lead{j}', .4); knock(.001, 'lead', 118*v, 1, 0, .8, .12); mass(.001, .9, 72*v, .5, 0, .5); knock(.001, 'lead', 262*v, .8, side, .5, .25); low_pass(1700, 60); finish(-18.5, .03, .25, tail=.08)
        begin(f'on-iron{j}', .9); knock(.001, 'link', 690*v, 1, 0, 1.4, .9); ring(.001, 1010*v, .5, .55, side, ((1, 1), (1.47, .7), (2.09, .5), (3.33, .3))); finish(-20.5, .08, .5, tail=.2)
        begin(f'on-soft{j}', .42); cloth(.0, .3, 1, (0, 0, 1, side), 260, 1900, (0, 1, .15, .6, .5, .22, 1, 0), .5); knock(.001, 'pad', 128*v, .8, 0, .7, .15); cloth(.05, .2, .3, side, 1200, 4200, (0, .2, .3, 1, 1, 0)); finish(-20.5, .03, .25, tail=.1)

if __name__ == '__main__': make()

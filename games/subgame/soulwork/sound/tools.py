"""Lighter Than the Dead / his later weapons, the flask, the way from lamp to lamp. Python and NumPy only.

    python3 tools.py [folder] [name ...]

Every weapon bites the same thing, so all bites share one body; what the hand holds is told by what rings, scrapes or
thumps above it. Strokes are those of bear.py, high.py and chain.py, which lie beside this file."""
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
import bear as b
from bear import TAU, U, clock, curve, ramp, edge, drift, noise, unit, put, knock, cloth, strain, mass, begin, finish, hz
from high import low_pass, rope_run
from chain import grate

ONLY = set(sys.argv[2:])

def body(g, weight=.5, wet=.0):
    # What is struck: old cloth, leather, and something dense under it that gives a little.
    knock(.001, 'pad', 150-60*weight, g, 0, .7+.6*weight, .3); mass(.001, .75*g*weight, 84-22*weight, .5+.3*weight, 0, .55)
    cloth(.0, .16+.1*weight, .7*g, 0, 380, 2600, (0, 1, .5, .3, .2, 0))

def ring(at, f, g, long, p=0, parts=((1, 1), (2.32, .6), (4.1, .35), (6.3, .2))):
    t = clock(long*1.6)
    put(at, sum(a*np.sin(TAU*f*r*t+U(0, .6))*np.exp(-t*(2.4+1.4*i)/long) for i, (r, a) in enumerate(parts))*edge(t, .0009, .05), g, p)

def hiss(at, d, g):
    # Something hot on something damp: it spits first, then it only breathes out.
    t = clock(d); put(at, noise(t, 1500, 8200, .2)*curve(t, 0, 0, .012, 1, .09, .55, d*.5, .2, d, 0)*np.exp(np.clip(.5*drift(t, 90), -.9, .9)), g)

def bites():
    for j in (1, 2, 3):
        v = (j-2)*.03
        begin(f'hit-ladle{j}', .5); body(.8, .6); ring(.001, 336*(1+v), .5, .34, .1); knock(.002, 'bowl', 470*(1+v), .5, 0, .6, .6); finish(-19, .08, .4, tail=.08)
        begin(f'hit-spike{j}', .3); knock(.001, 'lead', 330*(1+v), .8, 0, .5, .8); strain(0, .07, 520, .6, 0, .7, 'grit', 210); body(.45, .1); finish(-21.5, .05, .3, tail=.05)
        begin(f'hit-pan{j}', .5); body(.45, .15); ring(.001, 1130*(1+v), .4, .4, .2, ((1, 1), (1.52, .6), (2.7, .4)))
        for i in range(3): knock(.04+.05*i+U(0, .015), 'link', 1500+200*i, .16*.7**i, .3*(-1)**i, .35, .8)   # The three chains of the pan run after it.
        finish(-21.5, .08, .5, tail=.08)
        begin(f'hit-flat{j}', .5); body(.9, .7); knock(.001, 'slab', 270*(1+v), .7, 0, .7, .7); hiss(.01, .4, .22); finish(-18.8, .06, .3, tail=.08)
        begin(f'hit-post{j}', .55); body(1, 1); knock(.001, 'oak', 128*(1+v), 1, 0, 1.7, .5); knock(.003, 'oak', 203*(1+v), .5, .1, 1.3, .4); finish(-17.2, .1, .5, tail=.1)
        begin(f'hit-board{j}', .5); knock(.0, 'oak', 176*(1+v), 1, 0, 1.2, .8); knock(.006, 'oak', 251*(1+v), .7, -.3, 1, .7); knock(.009, 'oak', 214, .6, .3, 1, .7); cloth(0, .3, .7, 0, 260, 1700); finish(-19.5, .08, .4, tail=.08)
        begin(f'hit-spool{j}', .4); body(.5, .2); knock(.001, 'oak', 310*(1+v), .5, 0, .6, .5); rope_run(.02, .26, .35); finish(-21.5, .06, .35, tail=.07)
        begin(f'hit-rust{j}', .32); grate(0, .13, .8, 0, 860*(1+v), 190, .75); body(.4, .1); cloth(.03, .2, .3, 0, 2200, 7600); finish(-22, .05, .3, tail=.06)

def deeds():
    # The spike holds in it; it springs off; so many are pulled out again.
    begin('spike-holds', .45); knock(.001, 'lead', 262, 1, 0, .7, .6); knock(.004, 'pad', 170, .8, 0, .7, .3); strain(.01, .14, 420, .4, 0, .8, 'grit', 120); finish(-22, .05, .3, tail=.08)
    begin('spike-springs', .8); ring(.001, 940, .7, .5); knock(.001, 'link', 1240, .6, 0, .5, .9)
    for i, at in enumerate([.27, .43, .53, .59]): knock(at, 'lead', 520+30*i, .4*.65**i, .3+.1*i, .5, .7)
    finish(-24, .1, .6, tail=.1)
    begin('spikes-back', .7)
    for i in range(4): strain(.02+.13*i, .07, 380+40*i, .5, .1*(-1)**i, 1.5, 'grit', 130); knock(.09+.13*i, 'lead', 430+36*i, .4, .1*(-1)**i, .4, .6)
    finish(-25, .05, .3, tail=.08)
    # The mould has taken the print of the blow: iron into soft lead, and it stays there.
    begin('mold-prints', .7); knock(.001, 'lead', 124, 1, 0, 1.3, .4); mass(.001, .6, 74, .7, 0, .7); strain(.03, .3, 200, .6, 0, .55, 'grit', 48); finish(-20.5, .07, .4, tail=.12)
    begin('pan-takes', .6); ring(.002, 1480, .35, .5, .2); knock(.12, 'link', 1900, .3, .1, .4, .8); knock(.2, 'lead', 610, .3, -.1, .4, .5); finish(-28, .08, .5, tail=.12)
    begin('post-stands', 1); mass(.001, 1.1, 60, 1, 0, .4); knock(.001, 'oak', 112, 1, 0, 1.9, .5); strain(.02, .24, 150, .6, 0, .6, 'grit', 70); knock(.3, 'oak', 170, .2, .1, 1.1, .3); finish(-17.5, .14, .7, tail=.15)
    begin('post-struck', .7); knock(.001, 'oak', 139, 1, 0, 2, .55); knock(.004, 'oak', 226, .6, 0, 1.6, .5); strain(.05, .4, 180, .25, 0, 1.2, 'wood', 40); finish(-19.5, .12, .6, tail=.12)
    begin('post-falls', 1.4); strain(0, .5, 158, .7, 0, .7, 'wood', 34); knock(.56, 'oak', 118, 1, .1, 1.9, .45); mass(.56, .6, 66, .8, .1, .5)
    for i, at in enumerate([.78, .93, 1.03]): knock(at, 'oak', 141+12*i, .4*.6**i, .2, 1.3, .35)
    finish(-21, .14, .8, tail=.2)
    begin('post-out', .8); strain(0, .36, 170, .8, 0, 1.6, 'grit', 62); knock(.37, 'oak', 156, .6, 0, 1.3, .3); cloth(.36, .3, .4); finish(-23.5, .08, .5, tail=.12)
    # A blow that sinks into feathers.
    for j in (1, 2):
        begin(f'quilt-takes{j}', .5); mass(.001, .8, 72+6*j, .6, 0, 1); cloth(.0, .36, 1, 0, 190, 900+80*j, (0, 1, .7, .4, .2, 0)); low_pass(1500, 50); finish(-23, 0, tail=.1)

def lamps():
    # She puts the flask into his hand: lead glass, a stopper, cloth. No fanfare.
    begin('flask-passes', 2.2)
    cloth(0, .6, .4, -.2, 380, 2000); ring(.52, 1046.5, .22, .9, 0, ((1, 1), (2.76, .4), (5.4, .14))); knock(.52, 'lead', 340, .5, 0, .7, .4); knock(.71, 'lead', 390, .25, .1, .5, .4); cloth(.8, .6, .3, .2, 300, 1500)
    ring(1.02, 784, .1, 1.1, .1, ((1, 1), (2.76, .3))); finish(-26, .22, 1.4, tail=.7)
    # There is room for one draught more: a drop falls, and the glass answers a little higher.
    begin('flask-holds-more', 1.8)
    for at, f, g in [(.05, 988, .3), (.42, 1174.7, .36)]:
        t = clock(.09); put(at, np.sin(TAU*np.cumsum(f*(.62+.5*ramp(t/.05)))/b.SR)*np.exp(-t*34)*edge(t, .002, .02), .6); ring(at+.03, f, g, 1, .1*(1 if at > .2 else -1), ((1, 1), (2.76, .35), (5.4, .1)))
    finish(-25, .24, 1.5, tail=.6)
    # It does him more good: something warm goes down and spreads.
    begin('flask-does-more', 2.4); t = clock(2.3)
    for f, g, at in [(146.8, .8, 0), (220, .6, .18), (293.7, .5, .36), (440, .25, .54)]:
        q = clock(2.3-at); put(at, sum(np.sin(TAU*f*m*q*(1+.0008*m)+m)/m**1.5 for m in range(1, 6))*edge(q, .28, .9)*np.exp(-q*1.1), g*.5)
    knock(.02, 'lead', 330, .3, 0, .6, .3); cloth(.1, 1.2, .16, 0, 260, 1300); finish(-24, .2, 1.6, tail=.8)
    # The flame draws in, the room with it, and it is dark; at the other lamp it opens again.
    begin('way-goes', 1.7); t = clock(1.6)
    put(0, noise(t, 260, 1900, .5)*curve(t, 0, .1, .9, .6, 1.32, 1, 1.42, .1, 1.6, 0), .8); f = 330*2**(-.9*ramp(t/1.4)); put(0, np.sin(TAU*np.cumsum(f)/b.SR)*curve(t, 0, 0, .2, .3, 1.3, .7, 1.42, 0, 1.6, 0), .35)
    cloth(.1, 1.2, .3, (0, -.8, 1, 0), 500, 2600, (0, .3, .5, .8, 1, .2)); knock(1.4, 'pad', 110, .35, 0, .8, .1); finish(-23.5, .2, 1.2, tail=.25)
    begin('way-comes', 2.2); t = clock(2.1)
    put(0, noise(t, 240, 2300, .5)*curve(t, 0, 0, .05, 1, .3, .5, 1.2, .16, 2.1, 0)*np.exp(np.clip(.4*drift(t, 9), -.8, .8)), .7); ring(.05, 392, .3, 1.6, 0, ((1, 1), (2, .4), (3, .16))); ring(.2, 587.3, .18, 1.5, .1, ((1, 1), (2, .3)))
    cloth(.3, .9, .3, 0, 300, 1700); knock(.42, 'pad', 118, .4, 0, .9, .2); finish(-24, .22, 1.5, tail=.7)

if __name__ == '__main__':
    for part in (bites, deeds, lamps):
        if not ONLY or part.__name__ in ONLY: part()

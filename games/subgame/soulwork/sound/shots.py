"""Lighter Than the Dead / the three endings, one file for each picture (docs/SHOTS.md). Python and NumPy only.

    python3 shots.py [folder] [name ...]

A file begins when its picture begins to come (it needs 1.2 s for that) and may ring on into the next one. What stands
in the page at a second stands here at that second. Nothing swells, nothing consoles; where the page says "nothing",
the file is over."""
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
from bear import TAU, U, clock, curve, ramp, edge, drift, noise, put, knock, cloth, strain, mass, begin, finish
from high import low_pass

ONLY = set(sys.argv[2:])

def glass(at, f, g, long, p=0, parts=((1, 1), (2.76, .4), (5.4, .13))):
    t = clock(long*2); put(at, sum(a*np.sin(TAU*f*r*t+U(0, .5))*np.exp(-t*(2.6+1.6*i)/long) for i, (r, a) in enumerate(parts))*edge(t, .0012, .06), g, p)

def wind(d, g, lo, hi, *shape):
    # Wide and dull; it breathes slowly and has no whistle.
    t = clock(d); put(0, noise(t, lo, hi, .75)*np.exp(np.clip(.34*drift(t, .7), -.6, .6))*curve(t, *shape), g, -.18); put(0, noise(t, lo*1.3, hi*.8, .7)*np.exp(np.clip(.34*drift(t, .6), -.6, .6))*curve(t, *shape), g*.8, .25)

def bowl(at, g, f=208, p=0):
    # Fired clay on old wood.
    knock(at, 'bowl', f*2.3, .5*g, p, .7, .4); knock(at+.004, 'oak', f*.8, .8*g, p, 1, .25); glass(at, f*5.1, .05*g, .3, p)

def given():
    # 1  Three squares of lead, one after the other; each cools with one light tick and a smaller one behind it.
    begin('end-lead', 6.2)
    for i, at in enumerate((1.7, 2.9, 4.1)):
        knock(at, 'lead', 640+70*i, .5, -.4+.4*i, .5, .8); glass(at, 1870+190*i, .06, .4, -.4+.4*i); knock(at+.21+.04*i, 'lead', 980+60*i, .12, -.3+.4*i, .3, .8)
    finish(-31, .3, 2.2, tail=1)
    # 2  The houses stand on the ground again: near, then far. Behind a window somebody weeps: only breath, no voice, less than two seconds.
    begin('end-houses', 7.2)
    knock(2.05, 'oak', 74, 1, -.35, 2.4, .2); mass(2.05, .7, 52, 1.2, -.35, .9); strain(2.12, .7, 118, .16, -.35, .7, 'wood', 17)
    knock(3.15, 'oak', 88, .34, .4, 2, .12); mass(3.15, .24, 60, 1, .4, .9)
    low_pass(900, 90)
    for at, d, g in ((4.35, .16, .5), (4.6, .13, .42), (4.82, .15, .5), (5.12, .85, .62)):
        t = clock(d); up = d < .3; q = t/d
        put(at, noise(t, 420, 1500, .3)*(np.sin(np.pi*np.clip(q, 0, 1))**(.7 if up else 1.3))*(1 if up else 1+.35*np.sin(TAU*(6.4*t-1.1*t*t))), .1*g, .3)
    finish(-27, .3, 2, tail=1)
    # 3  Steps on the ceiling. They stop. Two seconds. The floor has answered.
    begin('end-footstep', 6.4)
    for i, at in enumerate((.12, .72, 1.34, 1.95)): knock(at, 'oak', 96+7*(i % 2), .34, -.3+.18*i, 1.5, .12); cloth(at+.03, .16, .1, -.3+.18*i, 240, 900); mass(at, .12, 66, .5, -.3+.18*i, .9)
    low_pass(620, 90)
    knock(4.15, 'oak', 187, .55, .05, 1.1, .35); strain(4.17, .26, 262, .3, .05, .8, 'wood', 36); finish(-27, .2, 1.3, tail=1)
    # 4  The wind stops. The grass stands up again by itself, stalk after stalk.
    begin('end-nests', 7); wind(2.6, .5, 180, 1300, 0, 0, .8, 1, 1.5, .8, 2.5, 0)
    for i in range(64):
        at = 2.5+3.4*(i/64)**.85+U(0, .08); strain(at, U(.05, .13), U(1300, 2700), .07*np.sin(np.pi*(i+3)/70), U(-.7, .7), 1.25, 'twine', 90); cloth(at, U(.08, .22), .11*np.sin(np.pi*(i+3)/70), U(-.7, .7), 1500, 6200)
    finish(-33, .12, .8, tail=.8)
    # 5  She gathers the bowls; at seven seconds she is gone: water, and at last one bowl upside down on the wood.
    begin('end-bowls', 13)
    for at, f, p, g in ((.9, 212, -.2, .4), (1.75, 230, .1, .5), (3.3, 219, -.1, .42), (4.7, 236, .15, .5), (5.9, 208, 0, .4)): knock(at, 'bowl', f*2.4, .55*g, p, .6, .55); knock(at+.05, 'bowl', f*2.9, .3*g, p+.1, .5, .5); glass(at, f*5.3, .07*g, .5, p)
    t = clock(3.6); put(7.2, noise(t, 420, 2600, .5)*curve(t, 0, 0, .4, .7, 1, .35, 1.5, .9, 2.1, .3, 2.6, .7, 3.5, 0)*np.exp(np.clip(.7*drift(t, 5), -1, 1)), .12)
    for i in range(38):
        at = 7.3+U(0, 3.2); f = U(420, 1250); q = clock(.06); put(at, np.sin(TAU*np.cumsum(f*(1+.8*q/.06))/b.SR)*np.exp(-q*58)*edge(q, .002, .01), .1*U(.3, 1), U(-.4, .4))
    for i, at in enumerate((10.65, 10.95)): q = clock(.07); put(at, np.sin(TAU*np.cumsum((880-150*i)*(1+.9*q/.07))/b.SR)*np.exp(-q*50)*edge(q, .002, .01), .07)
    bowl(11.35, .8, 196); finish(-29, .16, 1, tail=.9)

def cut():
    # 1  The end of the last stroke of the hammer. Then nothing: it never arrives below.
    begin('end-chain', 3.4); t = clock(3.3)
    put(0, sum(a*np.sin(TAU*f*t+k)*np.exp(-t*w) for k, (f, a, w) in enumerate(((183, 1, 1.5), (471, .6, 2.2), (902, .34, 3.1), (1493, .2, 4.4), (2230, .1, 6))))*edge(t, .02, .5), .4); finish(-30, .26, 2, tail=1.2)
    # 2  Wind. A bell, far off, each stroke fainter. No shout. It goes on falling, so nothing here comes to rest.
    begin('end-away', 7.6); wind(7.5, .2, 130, 760, 0, 0, 1.2, .8, 4, 1, 5.6, .7, 7.4, 0)
    for i, at in enumerate((.9, 2.35, 3.8, 5.25)):
        t = clock(4.2); f = 466*2**(-.022*i); put(at, sum(a*np.sin(TAU*f*r*t+k)*np.exp(-t*w) for k, (r, a, w) in enumerate(((.5, .5, .9), (1, 1, 1.3), (1.19, .5/(1+i), 1.6), (2.02, .34/(1+i)**1.6, 2.4), (2.98, .16/(1+i)**2.2, 3.6))))*edge(t, .004+.012*i, .8), .6*(.56, .3, .15, .065)[i]/.56, .3)
    finish(-31, .34, 3, tail=1.6)
    # 3  One very low sound of wood that ends itself; then the one rope, a single tone that neither rises nor falls. It must not weep.
    begin('end-tilt', 7.4); strain(1.45, 1.25, 62, .8, -.2, .72, 'wood', 13); knock(2.62, 'oak', 58, .8, -.2, 2.6, .15); mass(2.62, .5, 47, 1, -.2, .9)
    t = clock(4.5); put(2.75, sum(np.sin(TAU*110*m*(1+.00012*m*m)*t+m)/m**1.25*np.exp(-.05*m*t) for m in range(1, 9))*edge(t, .5, 1.1), .34, .15); finish(-30, .26, 2.2, tail=1)
    # 4  The hands of the small scales: many, then fewer, then one, then none. The near ones stop first.
    begin('end-scales', 5.6); n = 11
    for i in range(n):
        far = 1-i/(n-1); far = 1-far; stop = 1.3+3.5*(i/(n-1))**1.1; at = .05+U(0, .3); step = .26+.031*((i*5) % n); k = 0
        while at < stop: knock(at, 'link', 2100+170*((i*3) % n), .2*(1-.72*far)*min(1, .4+at), (-1)**i*(.15+.5*(1-far)), .25, .8-.4*far); at += step*(1+.02*k); k += 1
    finish(-33, .2, 1.4, tail=.8)
    # 5  A bowl is set down. Nobody speaks.
    begin('end-one-more', 2.4); bowl(.95, .9, 204); finish(-28, .16, 1, tail=.8)

def stood():
    # 1  The wind on the beam; it stops before he speaks.
    begin('end-wind-stops', 2); wind(1.95, .4, 150, 1100, 0, 0, .35, 1, 1.1, .85, 1.5, .2, 1.9, 0); finish(-28, .08, .6, tail=.2)
    # 2  A hair's breadth, and it stands. The horn is a file of its own (2.7 s). Then a morning like any other: a window, water, a cough.
    begin('end-needle', 8); strain(1.5, .85, 1480, .1, 0, 1.06, 'grit', 60); knock(2.36, 'link', 1720, .4, 0, .4, .7); glass(2.36, 2310, .05, .5)
    knock(4.75, 'oak', 214, .4, -.5, 1, .4); strain(4.8, .5, 330, .2, -.5, 1.35, 'wood', 30); knock(5.32, 'oak', 176, .3, -.5, 1.1, .3)
    t = clock(1.2); put(5.75, noise(t, 480, 2300, .4)*curve(t, 0, 0, .1, .8, .7, 1, 1.15, 0)*np.exp(np.clip(.7*drift(t, 12), -1, 1)), .1, .45)
    for at, g in ((7.05, 1), (7.3, .7)): t = clock(.17); put(at, noise(t, 380, 1900, .5)*np.exp(-t*24)*edge(t, .006, .03), .3*g, .1)
    finish(-28, .24, 1.5, tail=.7)
    # 4  Wind, very far. Nothing else.
    begin('end-far-wind', 7.4); wind(7.3, .3, 120, 620, 0, 0, 1.6, 1, 4.5, .9, 7.2, 0); finish(-34, .2, 1.6, tail=.5)
    # 5  A bowl is set down; the soup is heard as long as it is warm.
    begin('end-cools', 10); bowl(.95, .9, 204); t = clock(8.8)
    put(1.05, noise(t, 900, 5200, .6)*curve(t, 0, 0, .4, 1, 5.6, .8, 7.2, .3, 8.7, 0), .026, .1)
    for i in range(46):
        at = 1.2+8.1*(i/46)**1.15+U(0, .1); q = clock(.05); put(at, np.sin(TAU*np.cumsum(U(240, 520)*(1+.7*q/.05))/b.SR)*np.exp(-q*70)*edge(q, .003, .01), .05*max(0, 1-(at/9.4)**3), .1+U(-.05, .05))
    finish(-30, .14, .9, tail=.4)

def hold():
    # Three seconds a hand is kept on it: paper takes up ink, thread by thread. It does not press him and does not promise anything; let go, it is cut off.
    begin('end-hold', 3); t = clock(2.98); put(0, noise(t, 1100, 5200, .5)*curve(t, 0, 0, .3, .4, 2.4, .9, 2.97, 0)*np.exp(np.clip(.5*drift(t, 14), -.9, .9)), .1)
    for i in range(44): strain(.05+2.8*i/44+U(0, .04), U(.03, .08), U(1500, 3200), .05*(.4+.6*i/44), U(-.3, .3), .9, 'grit', 120)
    finish(-33, .05, .4, tail=.05)

if __name__ == '__main__':
    for part in (given, cut, stood, hold):
        if not ONLY or part.__name__ in ONLY: part()

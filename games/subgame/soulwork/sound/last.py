"""Lighter Than the Dead / the Mud Bed, the rooms on top of the Pillar, the Beam and the last fight. Python and NumPy only.

    python3 last.py [folder] [name ...]

Below everything it is soft and nearly silent; on the Beam there is nothing at all. The last fight has no tune: its drum
beats the rhythm of the title tune without the notes, and in the second piece another drum does the same after it."""
import json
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
from bear import SR, TAU, U, clock, curve, ramp, edge, drift, noise, unit, put, knock, strain, mass, begin, finish, piano
from high import low_pass, sway, wind, drone
from chain import iron

from bear import cloth as rub

ONLY = set(sys.argv[2:])

# The tune of the title (sound/world.py): sixteen bars of beat, key, length, weight.
CALL = [[(0, 62, 1.33, .86), (1.5, 69, 1.36, .98), (3, 70, 2.22, .94)], [(1.5, 65, .87, .84), (2.5, 64, 1.29, .76)], [(0, 62, 2.57, .84)], []]
SONG = CALL+CALL+[[(0, 62, .88, .83), (1, 69, 1.18, .98), (2.25, 70, .61, .84), (3, 72, 1.68, .98)], [(.84, 67, .97, .91), (2, 64, 1.78, .84)],
                  [(0, 65, 1.69, .88), (1.75, 64, .67, .73), (2.5, 62, 1.93, .83)], [(.58, 58, .72, .72), (1.5, 57, 2.11, .62)]]+CALL

def even(shape):
    # Heights at equal distances, written as the pairs that `cloth` wants.
    return tuple(x for i, v in enumerate(shape) for x in (i/(len(shape)-1), v))

def cloth(at, d, g, p=0, lo=250, hi=2200, shape=(0, .6, 1, 1, .5, 0), rough=.33):
    rub(at, d, g, p, lo, hi, even(shape), rough)

def span(p, n):
    # A place that wanders: evenly from one to the next.
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(p)), p) if isinstance(p, tuple) else p

def pairs(p):
    return tuple(x for i, v in enumerate(p) for x in (i/(len(p)-1), v)) if isinstance(p, tuple) else p

def earth(at, g, p=0, d=.3, dark=1.):
    # Wet ground gives way: a dull fall and the small tearing of roots in it.
    mass(at, .7*g, 74/dark, .6, p, 1); cloth(at, d, .7*g, p, 160, 900/dark, (0, 1, .6, .4, .2, 0))
    for i in range(int(9*d/.3)): knock(at+U(.01, d), 'pad', U(230, 520)/dark, .1*g*U(.4, 1), p+U(-.2, .2), .4, .2)

def grass(at, d, g, p=0, lo=1500, hi=6400):
    cloth(at, d, g, p, lo, hi, (0, .7, 1, .6, .3, 0), .5)
    for i in range(int(d*34)): strain(at+U(0, d), U(.03, .08), U(1500, 3000), .05*g, p if not isinstance(p, tuple) else 0, 1.2, 'twine', 90)

def drop(at, f, g, p=0):
    t = clock(.12); put(at, np.sin(TAU*np.cumsum(f*(1+.9*ramp(t/.09)))/SR)*np.exp(-t*36)*edge(t, .003, .02), g, p)

def page(at, d, g, p=0, lo=900, hi=7200):
    cloth(at, d, g, p, lo, hi, (0, .5, 1, .4, .8, 0), .7); knock(at+d*.86, 'pad', 640, .12*g, p, .3, .7)

def ink(at, d, g, p=0, shape=(0, 1, .8, .7, .5, 0), lo=240, hi=2100):
    # A brush as broad as an arm, full of ink.
    t = clock(d); put(at, noise(t, lo, hi, .6)*np.interp(t/d, np.linspace(0, 1, len(shape)), shape)*(1+.35*np.sin(TAU*np.cumsum(34+20*np.sin(np.pi*t/d))/SR))*edge(t, .006, .03), g, span(p, len(t))); cloth(at, d, .4*g, pairs(p), 180, 800, shape)

def shade(at, d, g, p, up, lo=110, hi=820):
    # Nothing is there but a darkness that moves: air without an edge.
    t = clock(d); q = t/d; f = 128*(1+(.5 if up else -.4)*q)
    put(at, noise(t, lo, hi, .8)*edge(t, .02, .02), g, span(p, len(t))); put(at, np.sin(TAU*np.cumsum(f)/SR+.8*np.sin(TAU*2.6*t))*edge(t, .03, .03), .35*g, span(p, len(t)))

def places():
    begin('air-bed', 12, True); wind(.42, 90, 520, (1, .9, .3), (2, .6, 1.9), color=.9); t = clock(12)
    put(0, noise(t, 340, 1700, .9, True)*sway(t, (1, 1.6, 2.2), (3, 1, .4)), .035, .2); drone(55, .05, -.1, 1.8); finish(-36, .16, 1.4)
    begin('air-paper', 12, True); wind(.3, 120, 700, (1, .8, .3), (3, .5, 1), color=.9); finish(-39, .03, .3)
    # The Beam: no wind. What is left is the one tone of everything that hangs on it, hardly above nothing.
    begin('air-beam', 12, True); drone(73.416, .3, 0, 1.4); drone(110.125, .12, .2, 1.7); wind(.05, 100, 420, (1, .6, 0), color=.9); finish(-41, .3, 3)
    for j in range(1, 5): begin(f'step-grass{j}', .34); earth(.004, .8*U(.9, 1.1), 0, .14, 1+.06*j); grass(.0, .24, .34, 0, 1300+120*j, 5600); finish(-30, .02, .2, tail=.06)
    begin('land-grass', .8); earth(.002, 1.3, 0, .4, 1.1); grass(.02, .5, .5); finish(-24, .04, .3, tail=.1)
    for j in (1, 2, 3):
        begin(f'bed-water{j}', 3)
        for i in range(3+j % 2): drop(.1+.62*i+U(0, .3), 430+90*((i+j) % 3)+U(0, 60), .3*U(.5, 1), U(-.6, .6))
        t = clock(2.6); put(.1, noise(t, 320, 1200, .6)*curve(t, 0, 0, .8, 1, 1.6, .5, 2.5, 0)*np.exp(.6*np.clip(drift(t, 4), -1.4, 1.4)), .05); finish(-33, .24, 1.8, tail=.6)
    for j in (1, 2): begin(f'far-iron{j}', 6); iron(.05, .7, .2*(-1)**j, 92 if j == 1 else 82, .25, 3); low_pass(900, 70); finish(-36, .5, 5, tail=2)
    begin('earth-takes', 3.4); earth(.05, .6, 0, 1.1, 1.3)
    for i in range(24): knock(.3+2*(i/24)**.7, 'pad', 330-6*i, .13*(1-i/30), U(-.3, .3), .5, .15)
    t = clock(2.4); put(.2, noise(t, 110, 620, .7)*curve(t, 0, 0, .4, 1, 1.4, .5, 2.4, 0), .3); grass(2.1, .9, .24); finish(-27, .06, .5, tail=.5)
    begin('ink-slips', .8); ink(0, .42, .9, 0, (0, 1, .7, .5, .2, 0), 420, 3600); drop(.4, 520, .3); drop(.52, 690, .16); finish(-22, .08, .5, tail=.12)

def bed():
    for j in (1, 2): begin(f'rest-near{j}', 2.4); cloth(.05, 1.1, .4, 0, 220, 1100); earth(.5+.2*j, .4, .1, .8, 1); knock(1.7, 'pad', 160, .16); finish(-31, .1, .7, tail=.5)
    for j in (1, 2): begin(f'rest-walks{j}', .4); earth(.003, .6, 0, .16, 1.2); cloth(0, .3, .4, 0, 260, 1500); finish(-30, .03, .2, tail=.07)
    begin('rest-sits', 1); cloth(0, .98, .8, 0, 240, 1500, (0, .5, .3, .7, .8, 1), .4)
    for i in range(20): knock(.02+.9*i/20+U(0, .03), 'pad', U(260, 620), .2*U(.4, 1), U(-.4, .4), .4, .5)
    strain(.4, .58, 168, .4, 0, 1.3, 'grit', 40); b.warn([0, -1, .08, 1.5, .2, -6, .4, 0, .52, -4, .7, 1, .8, -3, .98, 8.5])
    begin('rest-holds', 1.6); knock(.002, 'pad', 96, 1, 0, 1.6, .15); mass(.002, .9, 58, 1.4, 0, .9); cloth(0, 1.2, .8, 0, 200, 1000); earth(.1, .5, 0, .9, 1.2); finish(-21.5, .06, .4, tail=.3)
    begin('rest-settles', 3.4); cloth(0, 1.2, .6, 0, 220, 1200); knock(1.55, 'pad', 88, .8, 0, 1.6, .1); earth(1.55, .9, 0, 1.4, 1.35); grass(2.5, .7, .2); finish(-25, .06, .5, tail=.6)
    begin('rest-lies', 2.4); cloth(0, .8, .7, 0, 240, 1300); knock(.5, 'pad', 104, .8, 0, 1.4, .15); earth(.5, .8, 0, .7, 1.1); finish(-24, .06, .5, tail=.5)
    begin('rest-rises', 1.8); earth(.1, .5, 0, 1.1, .9); cloth(.4, 1, .6, 0, 260, 1500); finish(-28, .06, .5, tail=.4)

    for j in (1, 2): begin(f'plant-near{j}', 3); strain(.1, 1.3, 88+6*j, .4, -.1, .8, 'wood', 13); grass(.9, .9, .3); knock(1.9, 'slab', 190, .14, .1, 1, .2); finish(-29, .14, 1, tail=.6)
    begin('plant-reaches', 1.35); strain(0, 1.33, 96, .7, -.2, 1.5, 'wood', 17); grass(.35, .98, .5); knock(.62, 'pad', 118, .6, .3, 1.4, .2)
    b.warn([0, -2, .12, 1, .34, -5, .6, -3, .64, 2, .78, -6, 1.0, 0, 1.12, -3, 1.33, 8.5])
    begin('plant-mows', 1.1); t = clock(.8); put(0, noise(t, 700, 5600, .4)*curve(t, 0, .2, .06, 1, .5, .8, .78, 0), .7, span((-.5, 0, .5), len(t))); cloth(0, .7, .9, 0, 160, 900, (0, 1, .9, .8, .4, 0)); strain(.02, .6, 130, .3, 0, .8, 'wood', 40); finish(-20, .06, .4, tail=.2)
    begin('plant-lifts', 1); strain(0, .98, 118, .9, 0, 1.6, 'wood', 22); cloth(0, .98, .5, 0, 220, 1300, (0, .3, .4, .6, .8, 1), .4)
    b.warn([0, 0, .1, 2, .26, -5, .42, 1, .54, -4, .72, 1.5, .8, -3, .98, 8.5])
    begin('plant-beats', 1.1); earth(.002, 1.6, 0, .5, 1.1); knock(.002, 'oak', 82, 1, -.1, 2.2, .3); knock(.012, 'oak', 97, .8, .15, 2, .3); finish(-17.5, .08, .5, tail=.2)
    begin('plant-sinks', 4); cloth(0, 1, .5, 0, 200, 1000); knock(.9, 'slab', 128, .6, 0, 1.5, .15); strain(1.2, 1.2, 84, .4, 0, .6, 'wood', 12); earth(1.9, 1, 0, 1.7, 1.4); grass(3, .7, .22); finish(-24, .08, .6, tail=.8)
    begin('plant-falls', 2.8); strain(0, .7, 92, .8, 0, .6, 'wood', 15); knock(.75, 'oak', 74, 1, 0, 2.4, .25); knock(.8, 'slab', 143, .5, .2, 1.4, .3); knock(1.04, 'slab', 171, .3, -.2, 1.2, .3); earth(.75, .9, 0, .9, 1.2); finish(-22.5, .1, .7, tail=.7)

def paper():
    for j in (1, 2):
        begin(f'copy-near{j}', 3)
        for i in range(5): ink(.1+.36*i, .22, .2, .1, (0, 1, .5, .8, .3, 0), 1100, 4600)
        page(2.1, .45, .5, -.2); finish(-31, .06, .4, tail=.4)
    for j in (1, 2): begin(f'copy-walks{j}', .5); page(0, .28, .4, 0, 700, 4600); knock(.05, 'pad', 176+12*j, .4, 0, .8, .2); finish(-29, .05, .3, tail=.08)
    begin('copy-dips', .85); drop(.06, 390, .5, .3); drop(.17, 560, .3, .3); page(.12, .3, .5, -.2); ink(.4, .43, .6, .2, (0, .3, .5, .7, .9, 1)); cloth(.3, .53, .7, 0, 260, 1700, (0, .3, .5, .7, .9, 1), .4)
    b.warn([0, 0, .07, 2, .16, 0, .28, -6, .42, 0, .5, -4, .64, 1, .7, -2, .83, 8.5])
    begin('copy-line', 1.2); ink(0, .75, 1.1, (-.1, 0, .1)); knock(.002, 'pad', 132, .8, 0, 1.3, .3); drop(.66, 470, .22); drop(.82, 610, .16, .2); finish(-19.5, .08, .5, tail=.2)
    begin('copy-draws', .65); page(0, .24, .5, .2); cloth(.05, .59, .8, 0, 280, 1900, (0, .3, .4, .7, .8, 1), .4); strain(.2, .44, 190, .3, 0, 1.4, 'twine', 60)
    b.warn([0, 1, .08, 2, .2, -5, .34, 1, .42, -4, .64, 8.5])
    begin('copy-stroke', .7); ink(0, .4, 1.1, (-.4, 0, .4), (0, 1, .9, .5, .2, 0), 300, 2900); drop(.36, 540, .2, .4); finish(-20, .08, .5, tail=.15)
    # It blows on the page: air, a long even stream, then a second, shorter one; the sheet trembles. No voice in it.
    begin('copy-blows', 2.6); t = clock(2.5); s = curve(t, 0, 0, .18, .8, .9, 1, 1.25, .5, 1.45, 0, 1.6, .7, 2.1, .6, 2.45, 0)
    put(0, noise(t, 500, 3800, .45)*s*np.exp(.3*np.clip(drift(t, 9), -1, 1)), .5); put(0, noise(t, 2200, 8000, .2)*s*(.5+.5*np.sin(TAU*np.cumsum(23+4*np.clip(drift(t, 3), -1, 1))/SR))**3, .16, .1); finish(-24, .05, .4, tail=.3)
    begin('copy-falls', 2.8); cloth(0, .7, .6, 0, 240, 1500); knock(.42, 'pad', 112, .9, 0, 1.5, .25)
    for i in range(13): page(.45+.12*i+U(0, .05), .3, .5*.88**i, U(-.6, .6), 800+30*i, 6800)
    finish(-23, .1, .7, tail=.6)

def shadow():
    # Its blows are drawn for the shortest it takes; the game slows them where it draws longer.
    begin('shade-draws', .62); shade(0, .615, 1, (.4, 0), True); cloth(0, .61, .6, (0, .4, 1, 0), 200, 1300, (0, .3, .4, .6, .8, 1), .3); b.warn([0, -2, .08, 0, .22, -6, .36, 0, .44, -3, .61, 8.5])
    begin('shade-raises', .95); shade(0, .945, 1.1, 0, True, 80, 640); cloth(0, .94, .6, 0, 160, 1000, (0, .3, .3, .6, .8, 1), .3); mass(.03, .5, 56, 1, 0, .9); b.warn([0, 1, .1, 2, .26, -5, .44, 0, .56, -4, .74, 1.5, .8, -2, .94, 8.5])
    for j in (1, 2, 3): begin(f'shade-cuts{j}', .5); shade(0, .3, 1.2, (.5*(-1)**j, 0, -.5*(-1)**j), False, 150, 1500+120*j); cloth(0, .24, .8, 0, 260, 2100, (0, 1, .6, .3, .1, 0), .3); finish(-21, .06, .4, tail=.12)
    begin('shade-wards', .9); shade(0, .5, .7, 0, True); knock(.33, 'pad', 150, .8, 0, 1.2, .15); knock(.35, 'pad', 171, .6, .1, 1.1, .15); finish(-23, .1, .6, tail=.25)
    # Light as one hair: he bends expecting a load, and there is none.
    begin('shade-lifted', 2.8); cloth(0, 1, .6, 0, 220, 1300); cloth(1.05, 1.3, .3, 0, 260, 1500, (0, .4, .7, .5, .2, 0)); finish(-31, .16, 1.2, tail=1)
    # The empty pan rings, lightly. It is the last sound for as long as he stands still.
    begin('pan-last', 5); t = clock(4.9); put(.02, sum(np.sin(TAU*f*t+k)*np.exp(-t*w)*a for k, (f, a, w) in enumerate(((146.8, .7, .8), (293.9, .5, 1), (406, .35, 1.5), (795, .2, 2.2), (1318, .08, 3.4))))*edge(t, .006, .6), .4); finish(-30, .3, 2.6, tail=1.6)

def drum(at, g, f=58, p=0, slack=1., stick=.5):
    # A big old skin struck with something soft: the tone falls a little, the skin answers in its own uneven modes.
    d = 1.9; t = clock(d); fall = 1+.16*np.exp(-t*19)
    x = sum(a*np.sin(TAU*np.cumsum(f*r*fall)/SR+U(0, .4))*np.exp(-t*w*slack) for r, a, w in ((1, 1, 2.6), (1.59, .62, 4.6), (2.14, .44, 6.5), (2.3, .3, 7), (2.92, .28, 9), (3.6, .2, 12), (4.9, .12, 17)))
    put(at, x*edge(t, .0025, .3), .8*g, p); k = clock(.12); put(at, noise(k, 260, 2300, .6)*np.exp(-k*46)*edge(k, .001, .02), .34*g*stick, p); knock(at, 'pad', f*2.7, .5*g*stick, p, 1.7, .3)

def music():
    meta = {}
    # For once the whole tune, by one instrument, as slowly as somebody plays who has the time.
    beat = 60/50; begin('whole', 82); seconds = 82
    for i, bar in enumerate(SONG):
        for j, (at, key, hold, v) in enumerate(bar):
            b.rng = np.random.default_rng([b.seed, 701, i, j]); slow = .12*(i % 4 == 2)+.05*(j == len(bar)-1)
            piano(.4+(4*i+at)*beat+slow+U(-.015, .02), key-12 if i >= 12 else key, hold*beat*1.12, v*(.92 if i < 8 else 1.05 if i < 12 else .74), (key-62)*.02, True)
    finish(-22, .22, 2.4, tail=2); meta['whole'] = dict(bpm=50, beats_per_bar=4, bars=16, seconds=seconds, loop=False)
    for part in (1, 2):
        begin(f'shade{part}', 64, True)
        for i, bar in enumerate(SONG):
            b.rng = np.random.default_rng([b.seed, 710+part, i])
            for j, (at, key, hold, v) in enumerate(bar):
                drum(4*i+at, v*(1.1 if j == 0 else .86), 55 if key < 66 else 61, -.12); 
                # The other one: the same again, half a beat later, lighter, and in the third row so near that the two are almost one.
                if part == 2: drum(4*i+at+(.5 if i < 8 else .25 if i < 12 else .125), .6*v, 74 if key < 66 else 82, .4, 1.3, .7)
            if not bar or part == 2 and i % 2: drum(4*i+3.5, .3, 55, -.12, 1.2, .2)
            if part == 2: mass(4*i, .3, 48, 1.4, 0, .9)
        finish(-20, .26, 2.6); meta[f'shade{part}'] = dict(bpm=60, beats_per_bar=4, bars=16, seconds=64, loop=True)
    (b.DEST/'music.json').write_text(json.dumps(meta, indent=2)+'\n')

if __name__ == '__main__':
    for part in (places, bed, paper, shadow, music):
        if not ONLY or part.__name__ in ONLY: part()

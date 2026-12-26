"""Lighter Than the Dead / the High Pan: a white city that floats and is tied down. Python and NumPy only.

    python3 high.py [folder] [name ...]

The strokes, strings and rooms are those of bear.py, which has to lie beside this file (or in soulwork/sound)."""
import json
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
for up in [HERE, *HERE.parents]:
    for d in (up, up/'soulwork/sound'):
        if (d/'bear.py').exists(): sys.path.insert(0, str(d)); break
    else: continue
    break
sys.dont_write_bytecode = True
import bear as b
from bear import SR, TAU, S, U, clock, curve, ramp, edge, drift, noise, filt, unit, rms, db, put, knock, cloth, strain, scatter, mass, begin, finish, piano, bow, hz

ONLY = set(sys.argv[2:])
D2 = 73.416   # Every taut rope of the city sounds this one tone or one that rests on it; the last one is this tone.

def low_pass(top, low=40):
    for y in b.buf.T: y[:] = filt(y, lambda f: b.band(f, low, top), b.cycle)

def sway(t, *parts):
    # A slow movement that closes with the loop: (whole turns in the file, dB, phase).
    return db(sum(g*np.sin(TAU*k*t/b.dur+p) for k, g, p in parts))

def wind(g, lo, hi, *parts, color=.6, p=0.):
    t = clock(b.dur)
    for side in (-1, 1):
        put(0, noise(t, lo, hi, color, True)*sway(t, *parts), g*.7, side*.8+p*.2)

def hum(at, f, d, g, p=0, attack=.18, dark=1., bite=.0, still=False):
    # A rope as thick as an arm under a load: one tone, slow to come, with the grain of its fibres riding on the swing.
    t = clock(d)
    ph = TAU*f*t + (0 if still else .5*drift(t, 1.3))
    x = 0
    for m in range(1, 15):
        w = m*np.sqrt(1+.00022*m*m)
        x = x+np.sin(w*ph+U(0, TAU))*m**-.72*np.exp(-m*.075*dark)*(1+.16*drift(t, 2.6))*np.exp(-t/d*(1.1+.3*m*dark)*(0 if still else 1))
    grain = noise(t, 300, 1900, .5)*(.5+.5*np.sin(ph))**3
    x = unit(x)+.13*grain
    put(at, x*edge(t, attack, min(.6, d*.35)), g, p)
    if bite:
        strain(at, min(.5, d*.4), f*3.1, g*bite, p, 1.3, 'twine', 74)

def drone(f, g, p=0, dark=1., turns=(1, 2)):
    # The same tone for ever: whole numbers of swings in the file.
    t = clock(b.dur); k = round(f*b.dur); x = 0
    for m in range(1, 13):
        a = m**-.7*np.exp(-m*.085*dark)
        x = x+a*np.sin(TAU*k*m*t/b.dur+U(0, TAU))*(1+.2*np.sin(TAU*turns[m % 2]*t/b.dur+U(0, TAU)))
        x = x+.35*a*np.sin(TAU*(k*m+(1 if m % 2 else -1)*max(1, round(b.dur*.11*m**.5)))*t/b.dur+U(0, TAU))
    put(0, unit(x), g, p)

def bare(at, g, p=0, f=112):
    # A bare foot on boards, from the room below.
    knock(at, 'pad', f*U(.94, 1.06), g*.62, p, .8, .16)
    knock(at+.002, 'oak', f*3.1, g*.5, p, .6, .22)   # The boards of the ceiling, which even a phone can give.
    knock(at+U(.055, .075), 'pad', f*2.7, g*.36, p, .5, .1)
    cloth(at+.02, .16, g*.2, p, 300, 1500)

def pipe(at, notes, g, p=0, stop=None):
    # The rise and fall of a sentence in a wooden tube. No vowel, no word: the tube never changes its shape.
    d = notes[-1][0]+.34
    t = clock(d)
    key = np.interp(t, [a for a, _, _ in notes], [k for _, k, _ in notes])
    key = np.convolve(np.pad(key, S(.03), 'edge'), np.hanning(S(.06))/np.hanning(S(.06)).sum(), 'same')[S(.03):S(.03)+len(t)]
    f = hz(key+.09*drift(t, 5))
    ph = np.cumsum(TAU*f/SR)
    x = sum(np.sin(m*ph+.3*m)*a for m, a in [(1, .8), (2, .3), (3, .62), (4, .1), (5, .27), (7, .15), (9, .07)])
    a = np.zeros(len(t))
    for at0, _, v in notes:
        a = np.maximum(a, v*np.exp(-np.abs(t-at0-.075)**1.7*52))
    if stop: a *= ramp((stop-t)/.05)
    x = x*a+noise(t, 380, 1700, .4)*.09*a
    put(at, x*edge(t, .03, .06), g, p)

GREETING = [(0, 57, .66), (.21, 62, 1), (.46, 60, .8), (.66, 55, .5)]

# Places ---------------------------------------------------------------------
def airs():
    begin('air-float', 14, True)
    wind(.5, 160, 900, (1, 3, 0), (3, 2, 1.1)); wind(.13, 900, 3200, (2, 5, 2), (5, 2, .3))
    for at, f, g, p in [(1.1, D2, .5, -.6), (5.9, D2*1.5, .3, .7), (9.8, D2*1.122, .36, .1)]: hum(at, f, 3.6, g, p, .5)
    for i in range(6): bare(7.2+i*.62, .21*(1-.1*i), -.5+.2*i)
    finish(-34, .2, 1.6)

    begin('air-rooms', 14, True)
    wind(.4, 110, 480, (1, 2, 0), (2, 2, 2.2), color=.9)
    hum(2.4, D2, 4.2, .33, .3, .8, 1.4)
    for i in range(5): bare(8.1+i*.71, .33, .5-.24*i, 98)
    strain(12.1, .5, 210, .06, -.4, .8, 'twine', 38)
    low_pass(1700); finish(-36, .3, 1.3)

    begin('air-court', 14, True)
    wind(.6, 210, 1200, (1, 4, .4), (2, 2.5, 1.9)); wind(.24, 1100, 4200, (1, 5, .1), (4, 2.6, .9))
    # What the wind does on its way up along the wall: a tone that is almost one.
    t = clock(14)
    put(0, noise(t, 355, 395, 0, True)*sway(t, (1, 7, .2), (3, 3, 1)), .16, .4)
    put(0, noise(t, 530, 575, 0, True)*sway(t, (1, 8, .9), (2, 4, 2)), .1, -.5)
    finish(-33, .15, 1.8)

    begin('air-dome', 14, True)
    wind(.26, 130, 620, (1, 2, 1), (3, 1.5, 0))
    for i, k in enumerate([1, 1.5, 2, 2.245, 3, 3.37, 4]): drone(D2*k, .26/(1+.42*i), -.8+.27*i, 1.3, (1+i % 3, 2+i % 2))
    for at, p in [(3.3, .5), (8.7, -.6), (11.9, .1)]: strain(at, .42, 260, .1, p, 1.2, 'twine', 41)
    finish(-33, .34, 3.1)

    begin('air-ropes', 14, True)
    wind(.3, 90, 420, (1, 3, .3), (2, 2, 1.7), color=.8)
    for i, k in enumerate([.5, 1, 1.5, 2]): drone(D2*k, [.34, .5, .24, .15][i], [-.2, .1, .6, -.6][i], .9, (1, 1+i))
    for at, p, f in [(1.7, -.5, 140), (6.4, .4, 118), (10.8, 0, 155)]: strain(at, .8, f, .17, p, 1.1, 'twine', 27)
    finish(-32, .3, 2.4)

    # The one that is still taut, over the rim and down. Always the same tone: a strength that holds, nothing that pleads.
    begin('rope-down', 10, True)
    drone(D2, .8, 0, .4, (1, 1))
    wind(.06, 260, 1300, (1, 3, 0))
    finish(-27, .12, 1.5)

    # A mat with four cords goes up under somebody light.
    begin('mat-goes', 4, True)
    t = clock(4)
    put(0, noise(t, 340, 2600, .7, True)*sway(t, (3, 3, 0), (7, 2, 1)), .4)
    drone(D2*3, .1)
    for i in range(6): strain(i*.66+.1, .3, 320+30*(i % 3), .12, (-.7, .7)[i % 2], 1.15, 'twine', 44)
    finish(-28, .12, .8)

def signs():
    for j, (n, step) in enumerate([(5, .57), (4, .66), (6, .5), (3, .81)], 1):
        begin(f'above-walks{j}', 3.6)
        for i in range(n): bare(.1+i*step, .6*(1-.55*abs(i/(n-1)-.45)), (1 if j % 2 else -1)*(-.7+1.4*i/(n-1)), 108-4*j)
        low_pass(2100); finish(-30, .26, .9, tail=.4)
    for j, k in enumerate([1, 1.5, 1.122], 1):
        begin(f'rope-hums{j}', 3.4); hum(.02, D2*k, 3.3, .7, (-.4, .5, 0)[j-1], .34, .42, .16); finish(-28, .24, 1.9, tail=.6)
    for j, p in enumerate([-.5, .45, 0], 1):
        begin(f'morning{j}', 1.7); pipe(.03+.02*j, GREETING, .7, p)
        low_pass((1500, 1900, 2600)[j-1], 160); finish((-30, -28, -26)[j-1], .36, 1.1, tail=.3)
    begin('morning-light', 2.9)
    pipe(.04, GREETING+[(1.02, 57, .5), (1.2, 60, .66), (1.4, 62, .9), (1.66, 59, .7), (1.92, 55, .45)], .7)
    low_pass(2600, 160); finish(-26, .36, 1.1, tail=.3)
    # The same sentence, and in the middle of it nothing comes any more. It must not fall.
    begin('morning-lost', 3)
    pipe(.04, [(0, 57, .6), (.21, 62, .9), (.44, 60, .7), (.74, 62, .75), (1.0, 64, .7), (1.36, 64, .5), (1.5, 64, .35)], .7, 0, 1.72)
    low_pass(2600, 160); finish(-27, .36, 1.1, tail=.5)
    begin('robe-rises', 6)
    for i in range(7): cloth(.1+i*.62, 1.1, .5*.72**i, .16*np.sin(i), 420+110*i, 2400+260*i, (0, .5, 1, .6, .3, 0))
    t = clock(6); put(0, noise(t, 700, 3800, .5)*curve(t, 0, 0, 1, .5, 3, .24, 5.6, 0), .16)
    finish(-29, .22, 1.8, tail=1.2)
    begin('mat-stops', 1.1)
    for i, p in enumerate((-.7, .6, -.4, .8)): knock(.02+i*.043, 'pad', 150+18*i, .5, p, .9, .3); strain(.03+i*.05, .3, 300, .14, p, .8, 'twine', 60)
    cloth(.08, .6, .24); finish(-27, .2, .9, tail=.3)
    # A load he put down, on its way to the rim before a board as wide as a door.
    begin('load-swept', 2.4)
    strain(0, 2.1, 190, .3, (0, -.6, 1, .6), .9, 'grit', 63); cloth(0, 2.2, .4, (0, -.6, 1, .6), 220, 1500, (0, .7, 1, .9, .7, 0))
    scatter(.1, 1.8, 11, .24, 0, 'lead', 210); knock(2.12, 'lead', 118, .5, .6, 1.2, .3); finish(-25, .18, .9, tail=.2)

def ropes():
    # The rope of the Knotter and of the great one: it lands on him, tightens with ONE LOW TONE, lets a knife slide, breaks dully, goes slack.
    begin('noose-lands', .7)
    for i in range(4): cloth(.004+i*.055, .15, .6*.74**i, (-1)**i*.5, 320, 2600); knock(.01+i*.055, 'pad', 170-12*i, .5*.7**i, (-1)**i*.5, .7, .3)
    strain(.23, .3, 270, .3, 0, 1.5, 'twine', 88); finish(-23, .14, .6, tail=.12)
    begin('noose-tight', 1.7)
    strain(0, .2, 235, .5, 0, 1.6, 'twine', 120); hum(.03, D2, 1.6, 1.5, 0, .02, .2); knock(.02, 'pad', 140, .6, 0, 1.2, .4)
    finish(-20.5, .16, 1.2, tail=.5)
    begin('knife-slides', .55)
    cloth(0, .4, .8, (0, -.4, 1, .5), 700, 3900, (0, 1, .7, .5, .3, 0)); strain(.02, .32, 340, .24, .1, .8, 'twine', 105); knock(.35, 'pad', 180, .22)
    finish(-24, .12, .5, tail=.1)
    begin('noose-parts', 1)
    for i in range(5): strain(i*.017, .09, 210-14*i, .5, 0, .7, 'twine', 160)
    mass(.055, 1.1, 74, .9, 0, .7); knock(.05, 'pad', 128, 1.1, 0, 1.3, .32)
    for i, p in enumerate((-.7, .8)): cloth(.16+i*.09, .5, .32, (0, 0, 1, p), 260, 1700, (0, 1, .6, .4, .5, 0)); knock(.5+.13*i, 'pad', 150, .24, p, .8, .2)
    low_pass(3000); finish(-20.5, .15, .7, tail=.2)
    begin('noose-slack', .9)
    hum(0, D2*.94, .5, .4, 0, .01, 1.3); cloth(.05, .7, .5, 0, 250, 1600, (0, .8, 1, .5, .3, 0)); knock(.36, 'pad', 142, .4, -.2, .9, .2); knock(.52, 'pad', 155, .23, .2, .7, .2)
    finish(-26, .14, .6, tail=.2)

# Those who live there -------------------------------------------------------
def foes():
    for j in (1, 2, 3):
        begin(f'invert-walks{j}', .5)
        knock(.004, 'pad', 176+11*j, .7, 0, .7, .24); cloth(.03, .3, .32, .2, 600, 3100); strain(.12, .2, 380, .07, 0, 1.2, 'wood', 40)
        finish(-28, .2, .7, tail=.12)
    for j in (1, 2):
        begin(f'invert-near{j}', 1.8)
        cloth(.05, 1.3, .5, (0, -.4*(-1)**j, 1, .3*(-1)**j), 520, 2700, (0, .5, .3, 1, .4, 0))
        for i in range(3+j): knock(.3+i*.21, 'oak', 340+40*i, .16*.86**i, .2, .4, .35)   # Nails that look for the next crack.
        finish(-28, .24, 1, tail=.3)
    begin('invert-holds', 1.4)
    knock(0, 'pad', 122, 1, 0, 1.3, .3); cloth(.02, 1.1, .8, (0, -.3, 1, .3), 330, 2300, (0, 1, .8, 1, .7, 0)); strain(.1, 1, 190, .3, 0, 1.4, 'twine', 57)
    finish(-22, .14, .8, tail=.2)
    begin('invert-lies', 2.6)
    cloth(0, .7, .6, 0, 420, 2900, (0, .6, 1, .7, .3, 0)); knock(.52, 'pad', 132, .7, 0, 1.2, .2)
    for i in range(5): cloth(.8+i*.27, .5, .3*.7**i, .2*(-1)**i, 600+140*i, 3000)
    finish(-24, .26, 1.5, tail=.7)

    def bell(at, g, f=1190, p=0):
        # The only thing in its collar.
        t = clock(1.5); put(at, sum(a*np.sin(TAU*f*r*t+i)*np.exp(-t*q) for i, (r, a, q) in enumerate([(1, 1, 3.6), (1.006, .5, 3.1), (2.41, .5, 6), (3.86, .25, 11), (.5, .22, 4)]))*edge(t, .001, .3), g, p)
    for j in (1, 2, 3):
        begin(f'sweep-walks{j}', .8); knock(.002, 'pad', 118-3*j, .8, 0, 1, .3); cloth(.05, .5, .34, 0, 300, 1700)
        bell(.05+.03*j, .13+.02*j, 1190, .1*(j-2)); finish(-25, .2, .9, tail=.25)
    begin('sweep-morning', 2)
    pipe(.03, GREETING, .8); bell(.1, .06); bell(.92, .16); low_pass(4200, 160); finish(-23, .22, .9, tail=.5)
    begin('sweep-pushes', 1.3)
    t = clock(1.1); put(0, noise(t, 240, 2100, .55)*curve(t, 0, .2, .12, 1, .6, .9, 1.1, 0), .9); strain(0, 1, 160, .4, (0, -.3, 1, .4), .8, 'grit', 92)
    bell(.03, .1); finish(-21, .13, .7, tail=.2)
    begin('sweep-shoves', .8); mass(.002, 1, 66, 1, 0, .6); knock(0, 'oak', 128, 1, 0, 1.4, .36); cloth(.02, .5, .3); finish(-19, .14, .7, tail=.2)
    begin('sweep-draws', 1.9)
    strain(.03, 1.6, 150, .36, (0, .3, 1, -.2), 1.2, 'grit', 36); cloth(.02, 1.7, .3, 0, 230, 1300, (0, .5, .8, .6, .8, 0)); knock(1.66, 'oak', 170, .3); bell(1.68, .05)
    finish(-26, .16, .8, tail=.2)
    begin('sweep-falls', 3.2)
    knock(.03, 'oak', 121, .9, -.2, 1.5, .4); mass(.05, .7, 60, 1, 0, .7); knock(.4, 'oak', 143, .5, .3, 1.2, .3); cloth(.1, 1.2, .5)
    for i, at in enumerate([.62, .98, 1.22, 1.38, 1.49, 1.57]): bell(at, .3*.74**i, 1190, .2+.1*i)   # The bell rolls out and does not ring again.
    finish(-22, .22, 1.3, tail=.9)

    for j in (1, 2):
        begin(f'knot-near{j}', 2)
        for i in range(5): strain(.05+i*.36, .24, 300+34*((i*j) % 3), .4*(.8+.2*(i % 2)), .2*(-1)**i, 1.35, 'twine', 72); knock(.27+i*.36, 'pad', 210, .13)
        finish(-27, .16, .7, tail=.3)
    for j in (1, 2):
        begin(f'knot-walks{j}', .5); knock(.003, 'pad', 150-8*j, .6, 0, .8, .2); strain(.05, .24, 250, .2, 0, .9, 'twine', 55); finish(-28, .14, .6, tail=.12)
    begin('knot-throws', .8)
    t = clock(.6); put(0, noise(t, 420, 3000, .5)*curve(t, 0, .1, .07, 1, .3, .6, .6, 0), .8, .1); rope_run(.03, .55, .3); finish(-23, .12, .6, tail=.15)
    begin('knot-falls', 2.4)
    for i in range(7): cloth(.02+i*.13, .4, .5*.86**i, .3*(-1)**i, 260, 1900); knock(.05+i*.15, 'pad', 176-9*i, .5*.84**i, .3*(-1)**i, .9, .2)
    strain(0, .5, 250, .4, 0, .6, 'twine', 82); finish(-23, .2, 1, tail=.6)

def rope_run(at, d, g, p=0, f=230):
    # A rope runs through a hand: a purr of its lays.
    t = clock(d); lay = np.cumsum((70+90*np.sin(np.pi*np.minimum(1, t/d)))/SR)
    put(at, noise(t, f, f*9, .5)*(.35+.65*(.5+.5*np.sin(TAU*lay))**2)*edge(t, .02, .08), g, p)

# He who gathers the ropes ---------------------------------------------------
def winch(at, d, g, p=0, teeth=9, up=1.):
    # A wooden drum full of rope; pawl after pawl.
    strain(at, d, 104, .5*g, p, 1+.24*up, 'wood', 31); rope_run(at, d, .34*g, p, 190)
    for i in range(teeth): knock(at+d*((i+.4)/teeth)**(.86 if up > 0 else 1.1), 'oak', 168+3*i*up, .44*g*U(.8, 1.1), p, 1.1, .42)

def gatherer():
    for j in (1, 2):
        begin(f'gather-near{j}', 2.6); winch(.03, 2.1, .7, .2*(-1)**j, 4+j, .3); hum(.4, D2*.5, 2.1, .8, 0, .4, .7); finish(-25, .3, 1.8, tail=.6)
    begin('gather-throws', .9)
    t = clock(.6); put(0, noise(t, 260, 2300, .5)*curve(t, 0, .2, .08, 1, .35, .7, .6, 0), 1); rope_run(.02, .7, .6); mass(0, .5, 70, .8, 0, .7); finish(-21, .2, 1.1, tail=.2)
    begin('gather-hauls', 2, True)
    winch(0, 1.96, .8, 0, 8, 1); drone(D2, .5, 0, .8); finish(-22, .14, 1)
    begin('gather-lets', 1.2)
    for i in range(6): knock(.01+i*.045, 'pad', 160-9*i, .7*.86**i, .4*(-1)**i, 1, .25); cloth(.02+i*.05, .4, .4, .4*(-1)**i, 260, 1700)
    knock(.03, 'oak', 118, .9, 0, 1.6, .4); finish(-22, .24, 1.2, tail=.3)
    # He has dropped everything and both hands go after the one that floats away.
    begin('gather-reaches', 1.8)
    winch(0, .7, .8, 0, 3, -.6); cloth(.1, 1.4, .7, (0, -.2, 1, .2), 280, 2100, (0, .4, 1, .7, .5, 0)); hum(.5, D2*2, 1.2, .4, 0, .3, 1); strain(.6, 1, 180, .3, 0, 1.5, 'twine', 42)
    finish(-22, .26, 1.4, tail=.4)
    begin('gather-all', 5)
    winch(0, 4.2, .8, 0, 26, 1)
    for i in range(9): hum(.3+i*.4, D2*[1, 1.5, 2, 1.122, 1.68, 2.245, 3, 1.5, 1][i], 4.6-i*.38, .32+.03*i, -.8+.2*i, .2, .8, .2)
    t = clock(5); put(0, noise(t, 260, 2400, .6)*curve(t, 0, 0, 2.6, .2, 4.4, 1, 5, .3), .7)
    finish(-20.5, .3, 2.2, tail=.5)
    for j in (1, 2):
        begin(f'gather-gives{j}', .8); knock(.002, 'oak', 112+9*j, .9, 0, 1.4, .4); strain(.02, .5, 170, .5, 0, .8, 'twine', 77); rope_run(.05, .4, .3); finish(-22, .2, 1, tail=.2)
    # The last six seconds: an end through a ring, drawn tight, one after the other.
    for j in (1, 2, 3):
        begin(f'gather-ties{j}', 1.05); rope_run(.02, .36, .5, 0, 260); knock(.03, 'link', 520+30*j, .13, .1, .7, .3); strain(.4, .4, 240+16*j, .6, 0, 1.6, 'twine', 95); knock(.8, 'pad', 150, .34, 0, .9, .3)
        finish(-24, .22, 1.1, tail=.2)
    begin('gather-rests', 3.4)
    winch(0, .9, .4, 0, 2, -.6); knock(.94, 'pad', 98, .8, 0, 1.5, .2); mass(.95, .5, 58, 1.2, 0, .9); cloth(1, 1.6, .4, 0, 220, 1300)
    knock(1.62, 'oak', 109, .3, .1, 1.4, .2); finish(-24, .3, 2, tail=1)
    # And then all of them go slack, from the middle to the rim, and down below one does not.
    begin('ropes-slacken', 6)
    for i in range(13):
        at = .05+i*.24+.008*i*i; p = np.clip((-1)**i*(.1+.07*i), -.9, .9)
        hum(at, D2*[2, 1.5, 3, 1.122, 2.245][i % 5]*.97, .7, .3*.93**i, p, .01, 1.2); cloth(at+.05, .8, .4*.93**i, p, 240, 1500, (0, .8, 1, .5, .3, 0)); knock(at+.42, 'pad', 150-3*i, .34*.93**i, p, 1, .2)
    hum(3.2, D2, 2.8, .5, 0, 1.2, .7, still=True); finish(-22, .3, 2.4, tail=.9)

# Before the blow -------------------------------------------------------------
# Each file ends in the moment of the blow, loudest there; each kind moves in its own way, so that closed eyes know it.
def warnings():
    # Both its hands let go: four nails, one after the other, then its cloth falls past his ears.
    begin('invert-drops', .95)
    for i, at in enumerate([0, .13, .24, .33]): knock(at, 'oak', 420+70*i, .8, .3*(-1)**i, .5, .7); strain(at, .1, 390+40*i, .4, 0, 1.3, 'wood', 90)
    b.rush(.42, 480, 3300, (0, 0, 1, 0), .53); cloth(.4, .55, .5, 0, 420, 2600, (0, .3, .6, .9, 1, 1))
    b.warn([0, 1, .05, -4, .13, 1.4, .18, -4, .24, 1.8, .29, -4, .33, 2, .41, -6, .7, 0, .94, 8.5])
    # It pushes itself off the edge: a long scrape, then air from one side to the middle.
    begin('invert-leaps', .9)
    strain(0, .5, 300, .8, -.5, 1.9, 'wood', 66); cloth(0, .8, .3, -.4, 500, 2800); b.rush(.5, 520, 3600, (0, -.8, 1, 0), .4)
    b.warn([0, 0, .1, -3, .3, 1, .46, 3, .53, -6, .7, 1, .89, 8.5])
    begin('invert-clings', 1); knock(.002, 'pad', 150, .8, 0, 1, .3); knock(.07, 'oak', 230, .6, .2, 1.1, .4); strain(.1, .7, 260, .5, 0, 1.4, 'wood', 34); cloth(.04, .8, .4); finish(-24, .2, .9, tail=.2)
    begin('invert-climbs', 1.3)
    for i in range(6): knock(.02+.17*i, 'pad', 160+22*i, .5*.9**i, .3*(-1)**i, .7, .3); cloth(.04+.17*i, .16, .35*.9**i, .3*(-1)**i, 500+90*i, 2700)
    finish(-26, .2, .9, tail=.3)
    # A board as wide as a door is set down, shoulders come over it, it begins to grate on the floor.
    begin('sweep-sets', 1.05)
    knock(0, 'oak', 138, 1, -.1, 1.3, .5); knock(.05, 'oak', 176, .6, .3, 1, .5); strain(.24, .5, 170, .6, 0, 1.4, 'wood', 30); strain(.62, .43, 220, .8, 0, 1.5, 'grit', 74); cloth(.3, .7, .3, 0, 260, 1500)
    b.warn([0, 4, .08, 2, .2, -7, .42, 0, .58, 1, .66, -5, .82, 1, 1.04, 8.5])
    # The handle, short: the wood turns in its hands.
    begin('sweep-handle', .7); strain(0, .3, 330, .8, .2, 1.4, 'wood', 58); knock(.27, 'oak', 290, .7, .2, .7, .6); b.rush(.36, 420, 2500, (0, .6, 1, 0), .34)
    b.warn([0, 0, .12, 1, .24, -3, .28, 2.5, .37, -6, .5, 0, .69, 8.5])
    # The hand goes round twice, then once more and quicker.
    begin('knot-winds', 1); t = clock(1)
    for at, w, p in [(.28, .1, -.4), (.6, .085, .4), (.95, .07, 0)]: put(0, noise(t, 430, 2700, .5)*np.exp(-((t-at)/w)**2), .8, p)
    strain(0, .95, 290, .16, 0, 1.6, 'twine', 48)
    b.warn([0, -6, .16, -3, .28, 2, .4, -7, .5, -2, .6, 3.4, .7, -6, .84, 1, .99, 8.5])
    begin('knot-reaches', .6); cloth(0, .5, .6, 0, 400, 2400)
    for i in range(4): strain(i*.07, .08, 340+60*i, .7, 0, 1.2, 'twine', 120)
    b.rush(.3, 500, 2600, (0, -.4, 1, 0), .3); b.warn([0, 1, .05, -3, .09, 1.6, .13, -3, .2, 2, .3, -5, .45, 1, .59, 8.5])

    # The great one. His arm is a drum: it winds up behind him and the loop goes round in the air.
    begin('gather-winds', 1.25)
    for i in range(5): knock(.02+.1*i, 'oak', 170+14*i, .8, -.3, 1, .5)
    strain(0, .6, 128, .5, -.3, 1.3, 'wood', 33); t = clock(1.25)
    for at, w in [(.72, .1), (1.0, .08), (1.23, .06)]: put(0, noise(t, 300, 2100, .5)*np.exp(-((t-at)/w)**2), .9)
    b.warn([0, 1, .06, -3, .12, 1, .17, -3, .22, 1, .27, -3, .32, 1, .37, -3, .42, 1.5, .52, -6, .72, 2, .85, -5, 1, 4, 1.1, -2, 1.24, 9])
    # A bundle of rope as high as a house bends over him. No teeth, only a long groan that sinks.
    begin('gather-bends', .95); strain(0, .92, 190, .8, 0, .62, 'twine', 40); strain(0, .92, 122, .7, 0, .7, 'wood', 24); hum(0, D2*2, .95, .4, 0, .05, .5); b.rush(.62, 210, 1300, 0, .33)
    b.warn([0, 0, .2, -4, .42, 0, .6, -4, .8, 2, .94, 8.5])
    # The drum runs up, pawl after pawl, faster and higher.
    begin('gather-reels', 1.15)
    for i in range(13): knock(1.08*(i/13)**.68, 'oak', 210+20*i, .8, -.7+.1*i, .8, .6)
    strain(0, 1.1, 150, .3, 0, 1.7, 'wood', 60); b.warn([0, 0, .2, -2, .5, 0, .8, 1, 1.14, 9])
    # One rope is drawn so tight that it sings, higher and higher; then the end comes straight down.
    begin('gather-draws', 1.2); t = clock(1.2); f = 210*2**(1.1*(t/1.2)**1.6); ph = np.cumsum(TAU*f)/SR
    put(0, unit(sum(np.sin(m*ph)/m**.8 for m in range(1, 8)))*edge(t, .03, .004), .7); strain(0, 1.18, 260, .4, 0, 2, 'twine', 88); b.warn([0, -3, .3, -2, .6, 0, .9, 2, 1.19, 9])
    # Everything wound round him comes loose at once: a hundred slack turns, from all sides.
    begin('gather-loosens', 1.25)
    for i in range(15): at = 1.12*(i/15)**.8; cloth(at, .22, .7, .7*(-1)**i, 300+20*i, 2100+90*i); knock(at+.03, 'pad', 170+7*i, .5, .7*(-1)**i, .7, .3)
    b.warn([0, 1, .15, -5, .3, 0, .45, -5, .62, 1, .78, -4, .92, 2, 1.04, -1, 1.24, 9])
    # And what lands.
    begin('gather-presses', 1); mass(.002, 1.1, 58, 1.1, 0, .7); knock(.002, 'pad', 105, 1, 0, 1.5, .3); strain(.03, .5, 170, .5, 0, .7, 'twine', 70); finish(-18.5, .2, 1, tail=.2)
    begin('gather-spools', .9); t = clock(.5); put(0, noise(t, 240, 2000, .5)*curve(t, 0, .5, .1, 1, .3, .7, .5, 0), 1); knock(.05, 'oak', 128, .8, 0, 1.3, .4); mass(.03, .5, 66, .9, 0, .7); finish(-19.5, .2, 1, tail=.2)
    begin('gather-lashes', .9); knock(.002, 'pad', 140, 1, 0, 1.1, .5); strain(0, .1, 260, 1, 0, .6, 'twine', 190); mass(.002, .7, 70, .7, 0, .5); cloth(.03, .5, .4); finish(-18.5, .22, 1.1, tail=.2)
    begin('gather-unwinds', 1.3); t = clock(.8); put(0, noise(t, 220, 2100, .5)*curve(t, 0, .6, .08, 1, .4, .8, .8, 0), 1); mass(.002, .8, 60, 1, 0, .7)
    for i in range(6): knock(.02+.08*i, 'oak', 150+10*i, .5*.85**i, .6*(-1)**i, 1, .4)
    finish(-19, .22, 1.2, tail=.3)

# Score ----------------------------------------------------------------------
# 80 to the minute, three in a bar, 20 bars. One hauls: the pull on one, held over two, and on three it gives again.
# The tune climbs a step in every bar and is drawn back by one. In the second half the ropes of the whole city sound.
BEAT, BARS = .75, 20
line = [  # (bar, beat, key, beats held, weight)
 (0, 0, 62, 1.8, .9), (0, 2, 64, .8, .7), (1, 0, 65, 2.4, 1), (2, 0, 64, 1.7, .9), (2, 2, 60, .9, .7), (3, 0, 62, 2.6, .9),
 (4, 0, 65, 1.8, .95), (4, 2, 67, .8, .75), (5, 0, 69, 2.4, 1.05), (6, 0, 67, 1.7, .95), (6, 2, 64, .9, .7), (7, 0, 65, 2.6, .9),
 (8, 0, 69, 1.8, 1), (8, 2, 72, .8, .8), (9, 0, 74, 2.6, 1.1), (10, 0, 72, 1.2, .95), (10, 1.5, 70, 1.2, .8), (11, 0, 69, 2.6, 1),
 (12, 0, 67, 1.8, .9), (12, 2, 65, .8, .7), (13, 0, 64, 2.5, .95), (14, 0, 65, 1.7, .9), (14, 2, 62, .9, .7), (15, 0, 61, 2.6, 1),
 (16, 0, 62, 2.7, .95), (17, 0, 57, 2.5, .8), (18, 0, 60, 1.7, .8), (18, 2, 58, .8, .66), (19, 0, 57, 1.9, .8)]
harmony = [(38, 53, 57), (38, 50, 57), (36, 52, 55), (38, 50, 57), (34, 50, 58), (41, 53, 60), (36, 52, 60), (38, 53, 57), (34, 50, 58), (38, 53, 57),
           (31, 50, 58), (33, 52, 57), (34, 53, 58), (36, 52, 55), (31, 50, 58), (33, 49, 57), (38, 53, 57), (34, 50, 58), (36, 52, 55), (33, 52, 57)]

def haul(at, note, v, p=0, long=1.9):
    # A rope as thick as an arm is struck by the pull: fibre first, then its tone.
    hum(at, hz(note), long, v, p, .025, .6); strain(at-.06, .2, hz(note)*3.2, v*.3, p, 1.5, 'twine', 100); knock(at, 'pad', hz(note)*1.9, v*.5, p, 1.2, .3)

def score(part):
    begin(f'gather{part}', BARS*3*BEAT, True)
    for i, (root, inner, top) in enumerate(harmony):
        t0 = i*3*BEAT
        b.rng = np.random.default_rng([b.seed, 501, i])
        a = [1, .86, .93, .84][i % 4]
        haul(t0, root, 1.15*a, -.1); haul(t0+2*BEAT, root+(7 if i % 2 else 12), .42*a, .25, .9)
        bow(t0-.09, inner, 3*BEAT*.92, .3*a, -.45, .4, .5, -16, .8); bow(t0+.05, top, 3*BEAT*.92, .27*a, .45, .5, .6, 12, .8)
        b.rng = np.random.default_rng([b.seed, 502, part, i])
        knock(t0+BEAT, 'oak', 190, .1, .4, .8, .3)
        if part == 1:
            if i % 4 == 3: bow(t0+.2, top+12, 2.6, .1, .3, .9, .9, 9, .7)
        else:
            # The interval shortens: the pull comes twice in a bar and the pawl does not rest.
            haul(t0+1.5*BEAT, root, .62*a, .15, 1); mass(t0, .5, 60, 1.1, 0, .8)
            for k in range(6): knock(t0+k*BEAT/2, 'oak', 172+4*k, .17*(1.25 if k % 3 == 0 else .8), -.35, .8, .38)
            for k, (n, p) in enumerate([(root+24, -.8), (inner+12, .8), (top+12, 0)]): hum(t0+k*BEAT*.5, hz(n), 2.2, .17, p, .16, 1.1)
            strain(t0+2.3*BEAT, .42, 160, .09, .5, 1.3, 'wood', 40)
    for j, (bar, beat, key, hold, v) in enumerate(line):
        b.rng = np.random.default_rng([b.seed, 503, part, j]); at = (bar*3+beat)*BEAT
        piano(at+.012, key, hold*BEAT, v*(1.75 if part == 1 else 1.6), .1)
        if part == 2: bow(at-.05, key+12 if key < 66 else key, hold*BEAT*.95, .44*v, .3, .13, .3, -30, 1)
        elif bar in (5, 9, 13): bow(at-.05, key, hold*BEAT, .2*v, .3, .5, .5, -20, .9)
    if part == 2:
        t = clock(b.dur); put(0, noise(t, 300, 2300, .6, True)*sway(t, (2, 4, 0), (5, 3, 1)), .12)
    finish(-18, .24, 2.1)

def ending():
    # One pull after the other lets go; what is left is one tone that goes down over the rim.
    begin('gather-end', 18)
    for at, key, hold, v, p in [(0, 69, 1.5, .8, .3), (1.6, 67, 1.5, .72, .2), (3.3, 65, 1.7, .7, .1), (5.2, 64, 1.9, .62, 0), (7.4, 60, 2.2, .56, -.1), (10.1, 62, 4.5, .6, 0)]:
        piano(at+.02, key, hold, v, p, True)
    for at, key in [(.02, 50), (3.3, 46), (7.4, 48)]: hum(at, hz(key), 2.6, .3, -.2, .2, .9)
    hum(10.1, D2, 7.8, .55, 0, .8, .7, still=True)
    finish(-20, .24, 2.6, tail=1.6)

def music():
    score(1); score(2); ending()
    (b.DEST/'music.json').write_text(json.dumps({
        **{f'gather{p}': dict(bpm=80, beats_per_bar=3, bars=BARS, seconds=BARS*3*BEAT, loop=True) for p in (1, 2)},
        'gather-end': dict(bpm=80, beats_per_bar=3, bars=8, seconds=18, loop=False)}, indent=2)+'\n')

if __name__ == '__main__':
    for part in (airs, signs, ropes, foes, gatherer, warnings, music):
        if not ONLY or part.__name__ in ONLY: part()
